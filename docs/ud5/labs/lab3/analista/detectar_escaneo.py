"""Detecta escaneos de puertos: una misma IP que toca muchos puertos distintos en poco tiempo."""
import re
import sys
from collections import defaultdict
from datetime import datetime

PATRON = re.compile(r"^(\S+) src=(\S+) dport=(\d+)$")


def lee(ruta: str) -> list[tuple[datetime, str, int]]:
    eventos = []
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            m = PATRON.match(linea.strip())
            if m:
                t = datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ")
                eventos.append((t, m.group(2), int(m.group(3))))
    return eventos


def detecta(eventos: list[tuple[datetime, str, int]], umbral: int = 5,
            ventana: int = 10) -> dict[str, set[int]]:
    """IP -> puertos tocados, si ≥ umbral puertos distintos en `ventana` segundos."""
    por_ip: dict[str, list[tuple[datetime, int]]] = defaultdict(list)
    for t, ip, p in eventos:
        por_ip[ip].append((t, p))
    sospechosas: dict[str, set[int]] = {}
    for ip, lista in por_ip.items():
        lista.sort()
        for i, (t0, _) in enumerate(lista):
            puertos = {p for t, p in lista[i:] if (t - t0).total_seconds() <= ventana}
            if len(puertos) >= umbral:
                sospechosas[ip] = puertos
                break
    return sospechosas


if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else "/logs/conexiones.log"
    hallazgos = detecta(lee(ruta))
    if not hallazgos:
        print("Sin actividad sospechosa.")
    for ip, puertos in hallazgos.items():
        print(f"[ALERTA] {ip} sondeó {len(puertos)} puertos: {sorted(puertos)}")
        print("         Técnica MITRE ATT&CK: T1046 · Network Service Discovery")
