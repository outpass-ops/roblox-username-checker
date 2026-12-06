import argparse
import queue
import random
import re
import sys
import threading
import time

import requests

api = "https://auth.roblox.com/v1/usernames/validate"
birthday = "2006-09-21t07:00:00.000z"
padrao = re.compile(r"(?i)(?=.{3,20}$)(?![_])[a-z0-9_]*[a-z0-9]")
headers = {
    "user-agent": "mozilla/5.0 (windows nt 10.0; win64; x64) applewebkit/537.36 "
                  "(khtml, like gecko) chrome/124.0.0.0 safari/537.36",
    "accept": "application/json",
    "referer": "https://www.roblox.com/",
}
codigos = {0: "livre", 1: "em uso", 2: "filtrado", 3: "invalido", 4: "invalido"}

saida = "livres.txt"
checados = "checados.txt"
quieto = False
pausa = 0.0
fila = queue.Queue()
trava = threading.Lock()
contagem = {"livre": 0, "em uso": 0, "filtrado": 0, "invalido": 0, "erro": 0}


def argumentos():
    p = argparse.ArgumentParser(description="verifica se usernames do roblox estao livres")
    p.add_argument("lista", help="arquivo txt com um nome por linha")
    p.add_argument("-t", "--threads", type=int, default=8, help="quantidade de threads (padrao 8)")
    p.add_argument("-o", "--saida", default="livres.txt", help="arquivo de saida")
    p.add_argument("-d", "--delay", type=float, default=0.0, help="pausa extra por request, em segundos")
    p.add_argument("-q", "--quiet", action="store_true", help="nao mostrar cada nome")
    p.add_argument("-v", "--versao", action="version", version="1.0.0")
    return p.parse_args()


def carregar(caminho):
    try:
        with open(caminho, encoding="utf-8", errors="replace") as f:
            return {l.strip().lower() for l in f if l.strip()}
    except OSError:
        return set()


def registrar(estado, nome, i, total):
    with trava:
        contagem[estado] += 1
        if not quieto:
            print(f"[{i}/{total}] {estado:<9} {nome}", flush=True)
        if estado == "livre":
            with open(saida, "a", encoding="utf-8") as f:
                f.write(nome + "\n")
        if estado != "erro":
            with open(checados, "a", encoding="utf-8") as f:
                f.write(nome + "\n")


def checar(sess, nome, i, total, tentativas=4):
    if not padrao.fullmatch(nome):
        registrar("invalido", nome, i, total)
        return
    params = {"birthday": birthday, "context": "signup", "username": nome}

    for n in range(tentativas + 1):
        if pausa:
            time.sleep(pausa + random.random() * 0.05)
        try:
            r = sess.get(api, params=params, timeout=10)
        except requests.RequestException:
            time.sleep(min(2 ** n, 8) * 0.5 + random.random())
            continue
        if r.status_code == 429:
            time.sleep(min(2 ** n, 10) + random.random())
            continue
        if r.status_code != 200:
            time.sleep(0.5 * (n + 1))
            continue
        try:
            c = r.json().get("code")
        except ValueError:
            time.sleep(0.5 * (n + 1))
            continue
        if not isinstance(c, int):
            break

        registrar(codigos.get(c, "erro"), nome, i, total)
        return

    registrar("erro", nome, i, total)


def trabalhador(tamanho):
    sess = requests.session()
    sess.headers.update(headers)
    while True:
        try:
            i, nome = fila.get_nowait()
        except queue.Empty:
            return
        checar(sess, nome, i, tamanho)


def main():
    global saida, quieto, pausa
    a = argumentos()
    saida = a.saida
    quieto = a.quiet
    pausa = a.delay

    if a.threads < 1:
        print("threads precisa ser 1 ou mais")
        return 2

    try:
        with open(a.lista, encoding="utf-8-sig", errors="replace") as f:
            brutos = [l.strip() for l in f if l.strip()]
    except OSError as e:
        print(f"nao consegui abrir {a.lista}: {e}")
        return 2

    prontos = carregar(saida) | carregar(checados)
    nomes = []
    for nome in brutos:
        if nome.lower() not in prontos:
            prontos.add(nome.lower())
            nomes.append(nome)

    if not nomes:
        print("nada a checar")
        return 0

    tamanho = len(nomes)
    for i, nome in enumerate(nomes, 1):
        fila.put((i, nome))

    ativos = [threading.Thread(target=trabalhador, args=(tamanho,), daemon=True)
              for _ in range(min(a.threads, tamanho))]
    for t in ativos:
        t.start()

    interrompido = False
    try:
        while any(t.is_alive() for t in ativos):
            time.sleep(0.2)
    except KeyboardInterrupt:
        interrompido = True
        print("\ninterrompido")
    finally:
        print(" ".join(f"{k}={v}" for k, v in contagem.items()))

    return 130 if interrompido else 0


if __name__ == "__main__":
    sys.exit(main())
