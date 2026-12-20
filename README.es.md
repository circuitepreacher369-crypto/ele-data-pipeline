# E.L.E. Data Pipeline (Extraer, Limpiar, Estructurar)

Pipeline híbrido en Python + contratos de prompts diseñado para convertir entradas B2B desordenadas (facturas, logs, tickets y CSVs) en salidas JSON y CSV auditables.

## Estructura del repositorio
- `src/etl_pipeline.py` — Lógica de extracción, limpieza, estructuración y exportación.
- `src/validator.py` — Controles de calidad y cola de revisión (inglés).
- `src/validator_es.py` — Limpieza determinística, deduplicación y cola de revisión (español).
- `prompts/` — Prompts versionados para Extracción, Limpieza y Estructuración.
- `examples/` — Entradas de muestra y salidas de referencia.

## Ejecución rápida
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 src/etl_pipeline.py
python3 src/validator_es.py
README.es.md
