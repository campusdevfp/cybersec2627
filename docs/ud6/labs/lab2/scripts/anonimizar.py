"""Seudonimiza identificadores, enmascara contactos y redacta el texto libre."""
import csv
import hashlib
import hmac
import os
import re
import sys
from pathlib import Path

SAL = os.environ.get("SAL_SEUDONIMOS", "").encode()


def seudonimo(valor: str) -> str:
    """HMAC-SHA256 con sal secreta: mismo DNI -> mismo seudónimo, no reversible sin la sal."""
    if not SAL:
        raise SystemExit("Falta SAL_SEUDONIMOS: sin sal, el hash de un DNI se rompe por fuerza bruta.")
    return hmac.new(SAL, valor.encode(), hashlib.sha256).hexdigest()[:16]


def enmascara_email(email: str) -> str:
    usuario, dominio = email.split("@", 1)
    return f"{usuario[0]}***@{dominio}"


REDACCION = [
    (re.compile(r"\b\d{8}[A-Z]\b"), "[DNI]"),
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "[EMAIL]"),
    (re.compile(r"\bES\d{22}\b"), "[IBAN]"),
    (re.compile(r"\b[6-9]\d{8}\b"), "[TELEFONO]"),
]


def redacta(texto: str) -> str:
    for patron, etiqueta in REDACCION:
        texto = patron.sub(etiqueta, texto)
    return texto


def main(origen: Path, destino: Path) -> None:
    destino.mkdir(exist_ok=True)
    with open(origen / "clientes.csv", encoding="utf-8") as f, \
            open(destino / "clientes_seudonimizado.csv", "w", newline="", encoding="utf-8") as g:
        lector = csv.DictReader(f)
        w = csv.writer(g)
        w.writerow(["id", "dni_seudonimo", "email", "alta"])   # minimización: se descartan nombre, teléfono e IBAN
        for fila in lector:
            w.writerow([fila["id"], seudonimo(fila["dni"]), enmascara_email(fila["email"]), fila["alta"]])
    texto = (origen / "notas_soporte.txt").read_text(encoding="utf-8")
    (destino / "notas_soporte_redactado.txt").write_text(redacta(texto), encoding="utf-8")
    print("Generado en", destino)


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"), Path(sys.argv[2] if len(sys.argv) > 2 else "salida"))
