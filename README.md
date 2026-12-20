# E.L.E. Data Pipeline (Extract, Clean, Structure)

Hybrid Python + prompt-contract pipeline designed to turn messy B2B inputs (invoices, logs, tickets, CSVs) into auditable JSON and CSV outputs.

## Repository Layout
- `src/etl_pipeline.py` — Extraction, cleaning, structuring, and export logic.
- `src/validator.py` — Quality checks and review queue routing.
- `prompts/` — Versioned prompts for Extraction, Cleaning, and Structuring.
- `examples/` — Sample raw input and reference outputs.

## Quick Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 src/etl_pipeline.py
python3 src/validator.py
```

## Outputs & Validation
- Produces structured JSON/CSV artifacts alongside validation checks and review-queue routing (`src/validator.py`).
- Keeps build artifacts out of version control via `.gitignore` (`__pycache__/`, `*.pyc`).
