"""Busca datos personales en ficheros de texto y resume cuántos hay de cada tipo."""
import re
import sys
from collections import Counter
from pathlib import Path

PATRONES = {
    "DNI": re.compile(r"\b\d{8}[A-Z]\b"),
    "EMAIL": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"),
    "TELEFONO": re.compile(r"\b[6-9]\d{8}\b"),
    "IBAN": re.compile(r"\bES\d{22}\b"),
}


def escanea(ruta: Path) -> Counter[str]:
    total: Counter[str] = Counter()
    ficheros = [ruta] if ruta.is_file() else sorted(p for p in ruta.rglob("*") if p.is_file())
    for fichero in ficheros:
        texto = fichero.read_text(encoding="utf-8", errors="ignore")
        cuenta = Counter({tipo: len(p.findall(texto)) for tipo, p in PATRONES.items()})
        detalle = ", ".join(f"{t}={n}" for t, n in cuenta.items() if n)
        print(f"{fichero}: {detalle or 'limpio'}")
        total.update(cuenta)
    return total


if __name__ == "__main__":
    total = escanea(Path(sys.argv[1] if len(sys.argv) > 1 else "datos"))
    resumen = {t: n for t, n in total.items() if n}
    print("\nTOTAL:", resumen or "sin datos personales")
    sys.exit(1 if resumen else 0)
