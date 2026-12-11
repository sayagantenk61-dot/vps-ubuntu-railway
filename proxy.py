#!/usr/bin/env python3
"""Entrypoint router on $PORT.

  /ttyd*  -> 127.0.0.1:8081  (ttyd web terminal, base-path /ttyd)
  /*      -> 127.0.0.1:3000  (mailflare Next.js)

Keeps the container alive: if this dies, start.sh restarts it.
"""
import select
import socket
import sys
import threading

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
TTYD = ("127.0.0.1", 8081)
APP = ("127.0.0.1", 3000)
STARTING_PAGE = (
    b"HTTP/1.1 503 Service Unavailable\r\n"
    b"Content-Type: text/html; charset=utf-8\r\n"
    b"Retry-After: 5\r\n"
    b"Connection: close\r\n\r\n"
    b"<h1>Starting...</h1><p>mailflare is booting, retry in a few seconds.</p>"
)


def relay(a, b):
    try:
        while True:
            r, _, x = select.select([a, b], [], [a, b], 600)
            if x:
                break
            if not r:
                break
            for s in r:
                d = s.recv(65536)
                if not d:
                    return
                (b if s is a else a).sendall(d)
    except Exception:
        pass
    finally:
        for s in (a, b):
            try:
                s.close()
            except Exception:
                pass


def handle(client):
    buf = b""
    client.settimeout(30)
    try:
        while b"\r\n\r\n" not in buf:
            d = client.recv(4096)
            if not d:
                client.close()
                return
            buf += d
            if len(buf) > 65536:
                break
        try:
            path = buf.split(b" ")[1].decode("latin-1")
        except Exception:
            path = "/"
        target = TTYD if path.startswith("/ttyd") else APP
        try:
            up = socket.create_connection(target, timeout=8)
        except Exception:
            client.sendall(STARTING_PAGE)
            client.close()
            return
        up.sendall(buf)
        relay(client, up)
    except Exception:
        try:
            client.close()
        except Exception:
            pass


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", PORT))
    srv.listen(256)
    print(f"[proxy] listening on :{PORT} ttyd={TTYD} app={APP}", flush=True)
    while True:
        try:
            c, _ = srv.accept()
        except Exception:
            continue
        threading.Thread(target=handle, args=(c,), daemon=True).start()


if __name__ == "__main__":
    main()
