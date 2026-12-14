"""Servicio señuelo: escucha en varios puertos y registra cada conexión."""
import socket
import threading
from datetime import datetime, timezone

PUERTOS = [21, 22, 23, 80, 443, 3306, 5432, 8080]
LOG = "/logs/conexiones.log"
lock = threading.Lock()


def registra(ip: str, puerto: int) -> None:
    ahora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with lock, open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{ahora} src={ip} dport={puerto}\n")


def escucha(puerto: int) -> None:
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", puerto))
    srv.listen(64)
    while True:
        conn, (ip, _) = srv.accept()
        registra(ip, puerto)
        conn.close()


if __name__ == "__main__":
    for p in PUERTOS:
        threading.Thread(target=escucha, args=(p,), daemon=True).start()
    print("señuelo escuchando en", PUERTOS, flush=True)
    threading.Event().wait()
