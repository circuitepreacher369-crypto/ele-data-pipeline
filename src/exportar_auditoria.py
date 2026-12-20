from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def _leer_json(ruta: Path) -> list[dict[str, Any]]:
    if not ruta.exists():
        return []
    return json.loads(ruta.read_text(encoding="utf-8"))


def exportar_resumen(salida_dir: Path, destino_csv: Path) -> int:
    conciliados = _leer_json(salida_dir / "conciliados.json")
    discrepancias = _leer_json(salida_dir / "discrepancias.json")

    filas: list[dict[str, Any]] = []

    for item in conciliados:
        filas.append(
            {
                "estado": "conciliado",
                "motivo": "ok",
                "folio": item.get("folio", ""),
                "total_factura": item.get("total_factura", ""),
                "monto_pago": item.get("monto_pago", ""),
                "diferencia": item.get("diferencia", ""),
            }
        )

    for item in discrepancias:
        total_fac = item.get("total_factura")
        monto_pago = item.get("monto_pago")
        dif = ""
        if isinstance(total_fac, (int, float)) and isinstance(monto_pago, (int, float)):
            dif = round(monto_pago - total_fac, 2)

        filas.append(
            {
                "estado": "discrepancia",
                "motivo": item.get("motivo", ""),
                "folio": item.get("folio", ""),
                "total_factura": "" if total_fac is None else total_fac,
                "monto_pago": "" if monto_pago is None else monto_pago,
                "diferencia": dif,
            }
        )

    destino_csv.parent.mkdir(parents=True, exist_ok=True)
    campos = ["estado", "motivo", "folio", "total_factura", "monto_pago", "diferencia"]
    with destino_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        writer.writerows(filas)

    return len(filas)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    total = exportar_resumen(
        base / "salida_conciliacion",
        base / "salida_conciliacion/resumen_auditoria.csv",
    )
    print(f"Exportadas {total} filas a salida_conciliacion/resumen_auditoria.csv")
