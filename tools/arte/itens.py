"""Flores e itens na base de estilo (tools/arte/estilo.py): flor vermelha (4 quadros balancando),
coracao (cheio e vazio), chave, caixa de madeira, fardo de feno e estrela (cheia e vazia).
Grade de 32 (o tamanho do pato), gravados 4x em 128x128 por quadro.
Uso: python tools/arte/itens.py [--salvar]   (previa em tools/arte/saida/itens.png)
As pecas ficam em tools/arte/itens_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.pecas_do_jogo import AMPLIADOS_4X  # noqa: E402
from itens_partes.catalogo import pecas  # noqa: E402
from itens_partes.previa import folha  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    # a arte deste script foi refeita por um revisao_*.py; --salvar sozinho regravaria a versao velha
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_03_itens.py; use --antigo para forcar")
        return
    p = pecas()
    folha(p, ARTE, OUT)
    if "--salvar" in sys.argv:
        _grava(p)
        print("salvo em assets/sprites/arte/:", ", ".join(sorted(p)))
    print("ok")


def _grava(p):
    for nome, cv in p.items():
        if nome == "coracao":
            continue  # o jogo usa o coracao original (spr_vidaCheia), que ja esta na grade
        if nome not in AMPLIADOS_4X:  # estrela_mini: grava a grade de 32 direto (18x9 final)
            cv.save(os.path.join(ARTE, nome + ".png"))
            continue
        big = Canvas(cv.w * 4, cv.h * 4)
        big.blit(cv, 0, 0, 4)
        big.save(os.path.join(ARTE, nome + ".png"))


if __name__ == "__main__":
    main()
