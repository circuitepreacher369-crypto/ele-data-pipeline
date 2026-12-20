from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Any

from validator_es import limpiar_texto, parsear_monto


def cargar_csv(ruta: Path) -> list[dict[str, Any]]:
    with ruta.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def conciliar(
    facturas_path: Path,
    pagos_path: Path,
    salida_dir: Path,
    tolerancia: float = 1.0,
) -> dict[str, int]:
    salida_dir.mkdir(parents=True, exist_ok=True)
    facturas = cargar_csv(facturas_path)
    pagos = cargar_csv(pagos_path)

    indice_pagos: dict[str, list[dict[str, Any]]] = {}
    for p in pagos:
        folio = limpiar_texto(p.get("folio") or p.get("referencia")).lower()
        monto = parsear_monto(p.get("monto") or p.get("total"))
        indice_pagos.setdefault(folio, []).append({"raw": p, "monto": monto})

    conciliados = []
    discrepancias = []
    folios_vistos = set()

    for fac in facturas:
        folio = limpiar_texto(fac.get("folio") or fac.get("id")).lower()
        total = parsear_monto(fac.get("total"))

        if folio in folios_vistos:
            discrepancias.append({"motivo": "duplicado", "folio": folio, "total_factura": total})
            continue
        folios_vistos.add(folio)

        candidatos = indice_pagos.get(folio, [])
        if not candidatos:
            discrepancias.append({"motivo": "sin_pago_asociado", "folio": folio, "total_factura": total})
            continue

        pago = candidatos.pop(0)
        monto_pago = pago["monto"]
        if total is not None and monto_pago is not None and abs(total - monto_pago) <= tolerancia:
            conciliados.append(
                {
                    "folio": folio,
                    "total_factura": total,
                    "monto_pago": monto_pago,
                    "diferencia": round(monto_pago - total, 2),
                }
            )
        else:
            discrepancias.append(
                {
                    "motivo": "diferencia_monto",
                    "folio": folio,
                    "total_factura": total,
                    "monto_pago": monto_pago,
                }
            )

    for folio, sobrantes in indice_pagos.items():
        for pago in sobrantes:
            discrepancias.append(
                {
                    "motivo": "pago_sin_factura",
                    "folio": folio,
                    "monto_pago": pago["monto"],
                }
            )

    (salida_dir / "conciliados.json").write_text(
        json.dumps(conciliados, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (salida_dir / "discrepancias.json").write_text(
        json.dumps(discrepancias, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {"conciliados": len(conciliados), "discrepancias": len(discrepancias)}


if __name__ == "__main__":
    base = Path(__file__).resolve().parent.parent
    resumen = conciliar(
        base / "examples/muestra_facturas.csv",
        base / "examples/muestra_pagos.csv",
        base / "salida_conciliacion",
        tolerancia=1.0,
    )
    print(json.dumps(resumen, ensure_ascii=False))
    sys.exit(0)
