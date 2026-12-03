# GAIK Delivery & Invoice Matcher

Upload delivery notes and invoices separately, compare product quantities and unit prices, and open the original documents from any result. GAIK VisionExtractor reads the files and GAIK SourceTracing locates evidence in PDFs with a text layer.

## Walk through the December 2026 demo

The demo has five fictional suppliers. Each has four December delivery notes and one monthly invoice dated 31 December. Open the [team app on Azure](https://gaikhackathlon-eg-20261203.azurewebsites.net/) or run it locally using the instructions below.

### 1. Upload delivery notes and invoices

Under **Delivery notes**, select the 20 PDFs and photos in [Gaik/deliverynotes](Gaik/deliverynotes). Under **Invoices**, select the five PDFs in [Gaik/invoices](Gaik/invoices). Choose **December**, **2026**, and **All companies**, then click **Start matching**. The progress bar shows which file GAIK is reading.

![Separate upload controls with 20 delivery notes and five invoices selected, and GAIK reading document 3 of 25](Gaik/screenshots/Clipboard_12-03-2026_01.png)

### 2. Review the results

The demo run produced **28 matching product rows and two warnings**. Compare delivered and invoiced quantities and unit prices in the same row. The company selector narrows the report, and the summary lists the invoices that match and those that need review.

![Green Arch product rows with green checks, followed by three matching invoices and two invoices to review](Gaik/screenshots/Clipboard_12-03-2026_01z.png)

### 3. Open a row to check its sources

Click a product to see the invoice and a linked delivery note side by side. When several notes contributed to the delivered quantity, use the delivery-note selector to inspect each one. GAIK highlights values it locates in the PDF text. The viewer also opens photos, where exact text positions may be unavailable.

![Green Arch Garden Trade item GD-501 with its source values highlighted on the original delivery note and invoice](Gaik/screenshots/Clipboard_12-03-2026_01c.png)

## Edge cases

### Quantity differs

Paper Lantern Office invoiced **56 reams** of `OF-301` at €6.28 each. Its four delivery notes total **54 reams** at the same unit price. The screenshot shows the final delivery of 15 reams alongside the monthly invoice.

![Paper Lantern quantity warning highlighting 15 reams on the final delivery note and 56 reams on the monthly invoice](Gaik/screenshots/paper-lantern-quantity-warning.png)

### Unit price differs

Iron Finch Trade Supplies delivered and invoiced **46 boxes** of `HW-201`. The invoice lists **€7.40** per box and the delivery notes list **€6.90**, a difference of **€23 before VAT**.

![Iron Finch price warning showing the original delivery-note photo with €6.90 and the highlighted monthly invoice line with €7.40](Gaik/screenshots/Clipboard_12-03-2026_01d.png)

### Other cases the matcher handles

| Case | What the report shows |
| --- | --- |
| No corresponding delivery | Unmatched. |
| Missing supplier ID, order reference or SKU, or multiple invoice rows sharing a matching key | Review required. |
| Missing or incompatible units, or invalid quantities | Review required. |
| Incomplete unit prices, different currencies, or incompatible VAT bases | The report flags the price comparison for review. When all unit prices are absent, it reports that prices were unchecked. |

## Run locally

Use Python 3.12. From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `LLM_PROVIDER`, `MATCHER_MODEL`, and the corresponding provider settings in your local `.env`. Then run:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 18766
```

Open [the local app](http://127.0.0.1:18766/). Starting a match sends selected files to the configured AI provider. The app keeps originals and extracted records in a server-side workspace. Set `MATCHER_DATA_DIR` to choose a storage location and run one worker for the shared workspace.

## Azure deployment

Changes to application files on `main` trigger the [Azure deployment workflow](.github/workflows/azure-deploy.yml). The workflow packages only the files needed to run the app.
