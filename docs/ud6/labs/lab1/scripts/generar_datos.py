"""Genera datos 100 % SINTÉTICOS (personas inventadas) para practicar. Determinista."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

NOMBRES = ["Lucía", "Mateo", "Sofía", "Hugo", "Valeria", "Daniel", "Paula", "Álvaro"]
APELLIDOS = ["García", "Martín", "López", "Sánchez", "Pérez", "Gómez", "Ruiz", "Díaz"]
LETRAS = "TRWAGMYFPDXBNJZSQVHLCKE"


def dni(rng: random.Random) -> str:
    n = rng.randrange(10_000_000, 99_999_999)
    return f"{n}{LETRAS[n % 23]}"


def main(destino: Path, filas: int = 40) -> None:
    rng = random.Random(2627)
    destino.mkdir(parents=True, exist_ok=True)
    hoy = date(2026, 12, 1)
    with open(destino / "clientes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "nombre", "dni", "email", "telefono", "iban", "alta"])
        for i in range(1, filas + 1):
            nombre = f"{rng.choice(NOMBRES)} {rng.choice(APELLIDOS)}"
            user = nombre.lower().replace(" ", ".").replace("á", "a").replace("í", "i") \
                .replace("ú", "u").replace("ó", "o").replace("é", "e")
            alta = hoy - timedelta(days=rng.randrange(30, 3000))
            w.writerow([i, nombre, dni(rng), f"{user}{i}@example.com",
                        f"6{rng.randrange(10_000_000, 99_999_999)}",
                        f"ES{rng.randrange(10, 99)}{rng.randrange(10**19, 10**20 - 1)}",
                        alta.isoformat()])
    notas = [
        "El cliente Mateo Ruiz (DNI {d}) llamó para cambiar su email a mateo.nuevo@example.com.",
        "Reclamación: devolver a la cuenta ES9121000418450200051332. Contacto: 612345678.",
        "Sin incidencias. Revisión anual completada.",
    ]
    (destino / "notas_soporte.txt").write_text(
        "\n".join(n.format(d=dni(rng)) for n in notas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path("datos"))
