# E.L.E. Data Pipeline (Extract, Clean, Structure)

Hybrid Python + prompt-contract pipeline designed to turn messy B2B inputs (invoices, logs, tickets, CSVs) into auditable JSON and CSV outputs.

## Repository Layout
- src/etl_pipeline.py — Extraction, cleaning, structuring, and export logic.
- src/validator.py — Quality checks and review queue routing.
- prompts/ — Versioned prompts for Extraction, Cleaning, and Structuring.
- examples/ — Sample raw input and reference outputs.

## Quick Run
python3 src/etl_pipeline.py
