from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any


def limpiar_texto(valor: Any) -> str:
    if valor is None:
        return ""
    texto = str(valor).replace("\u00a0", " ")
    texto = re.sub(r"[\x00-\x1f\x7f]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


def parsear_monto(valor: Any) -> float | None:
    limpio = limpiar_texto(valor)
    if not limpio:
        return None
    limpio = re.sub(r"[^\d,.-]", "", limpio)
    if "," in limpio and "." in limpio:
        if limpio.rfind(",") > limpio.rfind("."):
            limpio = limpio.replace(".", "").replace(",", ".")
        else:
            limpio = limpio.replace(",", "")
    elif "," in limpio:
        partes = limpio.split(",")
        limpio = "".join(partes[:-1]) + "." + partes[-1] if len(partes[-1]) <= 2 else limpio.replace(",", "")
    try:
        return round(float(limpio), 2)
    except ValueError:
        return None


def validar_registro(registro: dict[str, Any], vistos: set[str]) -> tuple[bool, list[str]]:
    errores: list[str] = []

    folio = limpiar_texto(registro.get("folio") or registro.get("id"))
    emisor = limpiar_texto(registro.get("emisor") or registro.get("vendor"))
    fecha = limpiar_texto(registro.get("fecha") or registro.get("date"))
    total = parsear_monto(registro.get("total"))

    if not folio:
        errores.append("falta_folio")
    if not emisor:
        errores.append("falta_emisor")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
        errores.append("fecha_invalida_esperada_YYYY-MM-DD")
    if total is None or total < 0:
        errores.append("total_invalido_o_negativo")

    clave = f"{emisor.lower()}|{folio.lower()}|{fecha}|{total}"
    if folio and clave in vistos:
        errores.append("duplicado")
    elif folio:
        vistos.add(clave)

    return (len(errores) == 0), errores


def procesar_csv(ruta_entrada: Path, carpeta_salida: Path) -> dict[str, int]:
    carpeta_salida.mkdir(parents=True, exist_ok=True)
    vistos: set[str] = set()
    validos: list[dict[str, Any]] = []
    revision: list[dict[str, Any]] = []

    with ruta_entrada.open("r", encoding="utf-8-sig", newline="") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            ok, errores = validar_registro(fila, vistos)
            normalizado = {
                "folio": limpiar_texto(fila.get("folio") or fila.get("id")),
                "emisor": limpiar_texto(fila.get("emisor") or fila.get("vendor")),
                "fecha": limpiar_texto(fila.get("fecha") or fila.get("date")),
                "total": parsear_monto(fila.get("total")),
            }
            if ok:
                validos.append(normalizado)
            else:
                revision.append({"registro": fila, "normalizado": normalizado, "motivos": errores})

    (carpeta_salida / "validos.json").write_text(
        json.dumps(validos, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (carpeta_salida / "cola_revision.json").write_text(
        json.dumps(revision, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {"validos": len(validos), "revision": len(revision)}


if __name__ == "__main__":
    resumen = procesar_csv(Path("entrada.csv"), Path("salida_ele"))
    print(resumen)
