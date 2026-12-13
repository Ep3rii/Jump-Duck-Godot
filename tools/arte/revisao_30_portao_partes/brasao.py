"""Escudo de ferro das folhas e o brasao dourado do Rei Gaviao, lido do estandarte
(cenario/estandarte.png, quadro 0) para ser o mesmo desenho."""
import os
from itertools import product

from PIL import Image

from revisao_30_portao_partes.cores import BRANCO, OURO

# tools/arte/revisao_30_portao_partes -> raiz do projeto
PARTES = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(PARTES)))
ESTANDARTE = os.path.join(RAIZ, "assets", "sprites", "arte", "cenario", "estandarte.png")

ESCUDO_X0, ESCUDO_X1, ESCUDO_Y0, ESCUDO_Y1 = 16, 31, 17, 33


def carrega_brasao():
    """Brasao dourado do estandarte: {(dx, dy): cor}."""
    im = Image.open(ESTANDARTE).convert("RGBA")
    ouro = set(OURO[:3])
    pts = {}
    for y, x in product(range(13, 29), range(1, 15)):
        p = im.getpixel((x, y))
        if p[3] and p in ouro:
            pts[(x, y)] = p
    x0 = min(x for x, _ in pts)
    y0 = min(y for _, y in pts)
    return {(x - x0, y - y0): cor for (x, y), cor in pts.items()}


BRASAO = carrega_brasao()
BR_W = max(x for x, _ in BRASAO) + 1
BR_H = max(y for _, y in BRASAO) + 1
BR_X = (ESCUDO_X0 + ESCUDO_X1 + 1 - BR_W) // 2
BR_Y = ESCUDO_Y0 + 2
BR_PTS = sorted((BR_X + dx, BR_Y + dy) for (dx, dy) in BRASAO)


def no_escudo(x, y):
    if not (ESCUDO_X0 <= x <= ESCUDO_X1 and ESCUDO_Y0 <= y <= ESCUDO_Y1):
        return False
    fundo = ESCUDO_Y1 - 6
    if y <= fundo:
        return True
    # ponta de baixo do escudo
    meia = (ESCUDO_X1 - ESCUDO_X0 + 1) / 2.0 * (1.0 - (y - fundo) / 7.0)
    return abs(x + 0.5 - (ESCUDO_X0 + ESCUDO_X1 + 1) / 2.0) <= meia


def brasao_reflexo(px, centro, largura=1.5, forte=False):
    """Reflexo diagonal correndo pelo brasao (x + y perto de 'centro')."""
    for (x, y) in BR_PTS:
        d = abs((x - BR_X) + (y - BR_Y) - centro)
        if d <= largura:
            px[(x, y)] = BRANCO if (forte or d < 0.6) else OURO[0]
