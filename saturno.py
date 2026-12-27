#!/usr/bin/env python3
"""Saturno, etapa 1 de um minerador Pearl: conexão com a pool (Stratum v1).
Ainda NÃO calcula PearlHash nem envia shares.

Uso: python saturno.py pool:porta carteira [worker]
"""
import json
import socket
import sys
import time


def run(host, port, user):
    with socket.create_connection((host, port), timeout=30) as s:
        s.settimeout(600)

        def send(i, method, params):
            msg = {"jsonrpc": "2.0", "id": i, "method": method, "params": params}
            s.sendall((json.dumps(msg) + "\n").encode())

        send(1, "mining.subscribe", ["saturno/0.1"])
        for line in s.makefile("r", encoding="utf-8"):
            m = json.loads(line)
            method, i = m.get("method"), m.get("id")
            if method == "mining.notify":
                print("Novo trabalho:", m["params"][0])
            elif method == "mining.set_difficulty":
                print("Dificuldade:", m["params"])
            elif i == 1:
                if m.get("error"):
                    raise ConnectionError(f"subscribe recusado: {m['error']}")
                print("Conectado à pool")
                send(2, "mining.authorize", [user, "x"])
            elif i == 2:
                if m.get("result") is not True:
                    raise SystemExit(f"Autorização recusada: {m.get('error')}")
                print("Autorizado:", user)
    raise ConnectionError("a pool fechou a conexão")


def main():
    print("Saturno 0.1 (somente conexão, ainda não minera)")
    if len(sys.argv) not in (3, 4):
        raise SystemExit(__doc__)
    host, sep, port = sys.argv[1].rpartition(":")
    if not sep or not host or not port.isdigit():
        raise SystemExit("Use o formato pool:porta")
    worker = sys.argv[3] if len(sys.argv) == 4 else "pc"
    user = f"{sys.argv[2]}.{worker}"
    while True:
        try:
            run(host, int(port), user)
        except (OSError, ValueError) as e:
            print(f"Erro: {e}. Tentando de novo em 10 s...")
            time.sleep(10)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
