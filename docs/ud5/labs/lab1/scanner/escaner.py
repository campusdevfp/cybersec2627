"""Escáner TCP educativo con banner grabbing.

Solo para el laboratorio autorizado: se niega a sondear direcciones que no
sean privadas o de loopback.
"""
import argparse
import ipaddress
import socket
from concurrent.futures import ThreadPoolExecutor

SEVERIDAD = {21: "ALTA", 23: "ALTA", 3306: "ALTA", 5432: "ALTA",
             22: "MEDIA", 80: "MEDIA", 8080: "MEDIA", 443: "BAJA"}


def objetivo_permitido(host: str) -> bool:
    """True solo si el host resuelve a una IP privada o de loopback."""
    ip = ipaddress.ip_address(socket.gethostbyname(host))
    return ip.is_private or ip.is_loopback


def sondea(host: str, puerto: int, timeout: float = 0.5) -> tuple[int, bool, str]:
    """Devuelve (puerto, abierto, banner)."""
    try:
        with socket.create_connection((host, puerto), timeout=timeout) as s:
            s.settimeout(timeout)
            if puerto in (80, 8080):
                s.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
            try:
                banner = s.recv(200).decode(errors="replace").splitlines()[0]
            except (OSError, IndexError):
                banner = ""
            return puerto, True, banner
    except OSError:
        return puerto, False, ""


def parsea_puertos(texto: str) -> list[int]:
    """'22,80,1-100' -> [1..100, 22, 80] sin repetidos y ordenados."""
    salida: set[int] = set()
    for trozo in texto.split(","):
        if "-" in trozo:
            a, b = trozo.split("-")
            salida.update(range(int(a), int(b) + 1))
        else:
            salida.add(int(trozo))
    return sorted(p for p in salida if 1 <= p <= 65535)


def main() -> None:
    ap = argparse.ArgumentParser(description="Escáner TCP del laboratorio")
    ap.add_argument("host")
    ap.add_argument("--puertos", default="1-1024")
    ap.add_argument("--hilos", type=int, default=100)
    args = ap.parse_args()

    if not objetivo_permitido(args.host):
        raise SystemExit(f"[!] {args.host} no es una dirección del laboratorio. Me niego.")

    puertos = parsea_puertos(args.puertos)
    with ThreadPoolExecutor(max_workers=args.hilos) as pool:
        resultados = list(pool.map(lambda p: sondea(args.host, p), puertos))

    print(f"{'PUERTO':<8}{'SEVERIDAD':<11}BANNER")
    for puerto, abierto, banner in resultados:
        if abierto:
            print(f"{puerto:<8}{SEVERIDAD.get(puerto, 'INFO'):<11}{banner}")


if __name__ == "__main__":
    main()
