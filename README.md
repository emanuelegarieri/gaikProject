# GAIK Delivery & Invoice Matcher

Upload delivery notes and invoices separately, compare product quantities and unit prices, and open the original documents from any result. GAIK VisionExtractor reads the files and GAIK SourceTracing locates evidence in PDFs with a text layer.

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

## Try the December 2026 demo

1. Select the 20 files in [Gaik/deliverynotes](Gaik/deliverynotes) under **Delivery notes**.
2. Select the 5 PDFs in [Gaik/invoices](Gaik/invoices) under **Invoices**.
3. Choose December 2026 and click **Start matching**. Click a result to inspect the linked originals.

The fictional dataset contains four deliveries and one consolidated invoice per company. The demo run shows **28 matching product rows and two discrepancies**:

- **Paper Lantern Office, OF-301** — 56 reams invoiced, 54 delivered.
- **Iron Finch Trade Supplies, HW-201** — 46 boxes on both sides. The invoice charges €7.40 per box instead of €6.90, a difference of €23 before VAT.

See the [demo screenshots](Gaik/screenshots), including the [results summary](Gaik/screenshots/Clipboard_12-03-2026_01z.png) and the [price warning with the originals](Gaik/screenshots/Clipboard_12-03-2026_01d.png).
