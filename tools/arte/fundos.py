"""Camadas de fundo (parallax) na base de estilo (tools/arte/estilo.py). Regra da distancia:
quanto mais longe, mais claro e azulado, sem contorno e com menos detalhe. Luz de cima e da
esquerda (face direita dos morros e das torres no tom de sombra).
Gravadas direto na grade (2 px = 1 px do jogo) em assets/sprites/arte/fundo/. As tiras de
1024 px emendam nas pontas (repetem a cada 512 px do jogo).
Uso: python tools/arte/fundos.py [--salvar]   (previas em tools/arte/saida/)
As pecas ficam em tools/arte/fundos_partes/ (uma por responsabilidade); aqui so a entrada."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fundos_partes.catalogo import pecas  # noqa: E402
from fundos_partes.previa import composicao, folha  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
DEST = os.path.join(ROOT, "assets", "sprites", "arte", "fundo")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)


def main():
    # a arte deste script foi refeita por um revisao_*.py; --salvar sozinho regravaria a versao velha
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_11_fundos.py; use --antigo para forcar")
        return
    p = pecas()
    folha(p, OUT)
    composicao(p, OUT)
    if "--salvar" in sys.argv:
        os.makedirs(DEST, exist_ok=True)
        for nome, cv in p.items():
            cv.save(os.path.join(DEST, nome + ".png"))
        print("salvo em assets/sprites/arte/fundo/:", ", ".join(sorted(p)))
    print("ok")


if __name__ == "__main__":
    main()
