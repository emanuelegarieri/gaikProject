"""Conservative, explainable line reconciliation. No model calls or inventory writes."""
from collections import defaultdict
from decimal import Decimal, InvalidOperation
import re


def norm(value):
    return re.sub(r"\s+", " ", str(value or "").strip()).casefold()


def quantity(value):
    try:
        number = Decimal(str(value))
        return number if number.is_finite() and number >= 0 else None
    except (InvalidOperation, ValueError):
        return None


def reconcile(documents):
    deliveries = defaultdict(list)
    invoices = []
    warnings = []
    for doc in documents:
        supplier = norm(doc.get("supplier_id"))
        reference = norm(doc.get("order_reference"))
        if not doc.get("lines"):
            warnings.append({"status": "review", "reason": "No line items extracted", "documents": [doc]})
        for line in doc.get("lines", []):
            record = {"document": doc, "line": line}
            key = (supplier, reference, norm(line.get("sku")))
            if doc.get("kind") == "delivery":
                deliveries[key].append(record)
            elif doc.get("kind") == "invoice":
                invoices.append((key, record))
    invoice_counts = defaultdict(int)
    for key, _ in invoices:
        invoice_counts[key] += 1
    used = set()
    results = []
    for key, record in invoices:
        doc, line = record["document"], record["line"]
        peers = deliveries.get(key, []) if all(key) else []
        status, reason = "unmatched", "No delivery with the same supplier ID, order reference and SKU"
        expected = quantity(line.get("quantity"))
        actuals = [quantity(peer["line"].get("quantity")) for peer in peers]
        if not all(key):
            status, reason = "review", "Missing supplier ID, order reference or SKU; no automatic match"
        elif invoice_counts[key] > 1:
            status, reason = "review", "Multiple invoice lines share this key; allocation needs review"
        elif peers:
            used.add(key)
            units = {norm(line.get("unit")), *(norm(p["line"].get("unit")) for p in peers)}
            if expected is None or any(q is None for q in actuals):
                status, reason = "review", "Missing or invalid quantity"
            elif "" in units or len(units) != 1:
                status, reason = "review", "Missing or different units; no unit conversion assumed"
            else:
                delivered = sum(actuals)
                issues = []
                if expected != delivered:
                    issues.append(f"Quantity: invoiced {expected}; delivered {delivered} {line.get('unit', '')}")
                price_records = [record, *peers]
                has_price = any(p['line'].get('unit_price') is not None for p in price_records)
                prices = [quantity(p['line'].get('unit_price')) for p in price_records]
                currencies = {norm(p['document'].get('currency')) for p in price_records}
                bases = {norm(p['document'].get('price_basis')) for p in price_records}
                price_unknown = has_price and (any(p is None for p in prices) or
                    len(currencies) != 1 or '' in currencies or len(bases) != 1 or
                    not bases.issubset({'net', 'gross'}))
                if has_price and not price_unknown:
                    invoice_price, *delivery_prices = prices
                    if any(p != invoice_price for p in delivery_prices):
                        issues.append(f"Price: invoice unit {invoice_price}; delivery units " +
                            ', '.join(str(p) for p in sorted(set(delivery_prices))) +
                            f" {doc.get('currency', '')} ({doc.get('price_basis', '')}); " +
                            f"invoice line {expected * invoice_price:.2f}; " +
                            f"delivered value {sum(q * p for q, p in zip(actuals, delivery_prices)):.2f}")
                if issues:
                    status, reason = 'discrepancy', '; '.join(issues)
                    if price_unknown:
                        reason += '; price comparison incomplete: missing/incompatible price, currency or VAT basis'
                elif price_unknown:
                    status, reason = 'review', 'Quantities agree; price comparison needs complete prices, matching currency and explicit matching VAT basis'
                elif has_price:
                    status, reason = 'matched', 'Supplier, order, SKU, units, summed delivery quantity and unit prices agree; review source extraction'
                else:
                    status, reason = 'matched', 'Supplier, order, SKU, units and summed delivery quantity agree; prices unavailable and NOT checked'
        results.append({"status": status, "reason": reason, "invoice": record, "deliveries": peers})
    for key, peers in deliveries.items():
        if key not in used:
            results.append({"status": "review" if invoice_counts[key] else "unmatched", "reason": "Delivery not uniquely reconciled to an invoice", "invoice": None, "deliveries": peers})
    results.extend(warnings)
    counts = {s: sum(r["status"] == s for r in results) for s in ("matched", "discrepancy", "review", "unmatched")}
    return {"counts": counts, "results": results, "count_unit": "reconciliation rows, not documents"}
