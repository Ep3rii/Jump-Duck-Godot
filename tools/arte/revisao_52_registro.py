"""Revisao de arte, lote 52: o registro das comportas do claustro (fase 6, fase5.tscn).

  registro.png   16 quadros de 16x24: volante vermelho num cano, 0 fechado .. 15 girado (registro.gd)

Uso: python tools/arte/revisao_52_registro.py [--salvar]   (sem argumento: so a previa em saida/)"""
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import bloco, contorna, cor, folha, ponto, tira  # noqa: E402

DESTINO = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte", "registro.png")
CONTORNO, ESCURO, VERMELHO, CLARO = "3e2731", "a22633", "e43b44", "f6757a"
FERRO_ESCURO, FERRO, FERRO_CLARO = "3a4466", "5a6988", "8b9bb4"
LARGURA, ALTURA, QUADROS = 16, 24, 16
CENTRO = (7.5, 7.5)
GIRO_TOTAL = math.tau * 0.75


def _volante(img, giro):
    for x, y in itertools.product(range(LARGURA), range(16)):
        dx, dy = x - CENTRO[0], y - CENTRO[1]
        dist = math.hypot(dx, dy)
        desvio = (math.atan2(dy, dx) - giro) % (math.tau / 3)
        no_raio = min(desvio, math.tau / 3 - desvio) * dist < 1.0
        if 4.2 < dist <= 6.4:
            ponto(img, x, y, CLARO if dy < -3 else VERMELHO)
        elif dist <= 4.2 and (no_raio or dist < 1.6):
            ponto(img, x, y, ESCURO)
    # a marca clara no aro mostra o quanto ja girou
    ponto(img, round(CENTRO[0] + 5.2 * math.cos(giro)), round(CENTRO[1] + 5.2 * math.sin(giro)), "ffffff")


def _quadro(quadro):
    img = folha(LARGURA, ALTURA)
    bloco(img, 6, 12, 9, 22, FERRO)
    bloco(img, 6, 12, 6, 22, FERRO_CLARO)
    bloco(img, 3, 20, 12, 22, FERRO_ESCURO)
    _volante(img, quadro * GIRO_TOTAL / (QUADROS - 1) - math.pi / 2)
    return contorna(img, CONTORNO)


def main():
    imagem = tira([_quadro(q) for q in range(QUADROS)])
    previa = folha(imagem.width, imagem.height)
    previa.paste(cor("3a4466"), (0, 0, previa.width, previa.height))
    previa.alpha_composite(imagem)
    previa.resize((previa.width * 4, previa.height * 4), 0).save(os.path.join(HERE, "saida", "revisao_52_registro.png"))
    if "--salvar" in sys.argv:
        imagem.save(DESTINO)
        print("gravado registro")


if __name__ == "__main__":
    main()
