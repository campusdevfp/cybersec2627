"""Aplica un plazo de conservación: separa los registros caducados."""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path


def caducado(alta: date, hoy: date, plazo_dias: int) -> bool:
    return (hoy - alta) > timedelta(days=plazo_dias)


def main(ruta: Path, plazo_dias: int, hoy: date) -> None:
    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    vigentes = [r for r in filas if not caducado(date.fromisoformat(r["alta"]), hoy, plazo_dias)]
    print(f"{len(filas)} registros · {len(filas) - len(vigentes)} superan el plazo de {plazo_dias} días · {len(vigentes)} se conservan")
    with open(ruta.with_name("clientes_vigentes.csv"), "w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(vigentes)


if __name__ == "__main__":
    plazo = int(sys.argv[2]) if len(sys.argv) > 2 else 1825
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "salida/clientes_seudonimizado.csv"), plazo, date(2026, 12, 1))
