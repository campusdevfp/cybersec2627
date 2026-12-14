"""Auditor de configuración web: cabeceras, versión expuesta y listado de directorios."""
import sys
import urllib.error
import urllib.request

CABECERAS = ["X-Content-Type-Options", "X-Frame-Options", "Content-Security-Policy",
             "Referrer-Policy", "Strict-Transport-Security"]


def pide(url: str) -> tuple[int, dict[str, str], str]:
    try:
        with urllib.request.urlopen(url, timeout=3) as r:
            return r.status, dict(r.headers), r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), ""


def audita(base: str) -> int:
    """Imprime los hallazgos y devuelve la puntuación (0-100)."""
    puntos, total = 0, len(CABECERAS) + 2
    _, cab, _ = pide(base + "/")
    cab = {k.lower(): v for k, v in cab.items()}
    for nombre in CABECERAS:
        ok = nombre.lower() in cab
        puntos += ok
        print(f"  [{'OK ' if ok else 'FALTA'}] cabecera {nombre}")
    version = "/" in cab.get("server", "")
    puntos += not version
    print(f"  [{'FALTA' if version else 'OK '}] versión expuesta: Server={cab.get('server', '-')}")
    _, _, cuerpo = pide(base + "/backup/")
    listado = "config.bak" in cuerpo
    puntos += not listado
    print(f"  [{'FALTA' if listado else 'OK '}] listado de directorios en /backup/")
    return round(100 * puntos / total)


if __name__ == "__main__":
    for url in sys.argv[1:]:
        print(url)
        print(f"  Puntuación: {audita(url)}/100\n")
