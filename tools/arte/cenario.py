"""Itens de cenario na base de estilo (tools/arte/estilo.py), na ESCALA DO PATO: o pato e
pequeno (32 px da grade) e o cenario e grande. Gravados direto na grade (2 px = 1 px do jogo)
em assets/sprites/arte/cenario/.
Uso: python tools/arte/cenario.py [--salvar]   (previa em tools/arte/saida/cenario_escala.png)
As pecas ficam em tools/arte/cenario_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cenario_partes.catalogo import pecas  # noqa: E402
from cenario_partes.previa import previa  # noqa: E402
from estilo import conferir  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
DEST = os.path.join(ARTE, "cenario")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    # a arte deste script foi refeita por um revisao_*.py; --salvar sozinho regravaria a versao velha
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_04_decoracao.py; use --antigo para forcar")
        return
    p = pecas()
    for nome, cv in p.items():
        probs = conferir(cv)
        if probs:
            print("AVISO", nome, probs[:6])
    previa(p, ARTE, OUT)
    if "--salvar" in sys.argv:
        os.makedirs(DEST, exist_ok=True)
        for nome, cv in p.items():
            cv.save(os.path.join(DEST, nome + ".png"))
        print("salvo em assets/sprites/arte/cenario/:", ", ".join(sorted(p)))
    print("ok")


if __name__ == "__main__":
    main()
