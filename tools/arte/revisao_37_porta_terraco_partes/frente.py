"""Camada da FRENTE da porta (scripts/objetos/portao_topo/frente_portao_topo.gd), com a mesma regra
do lote 35: cada pixel e copia exata do fundo no mesmo lugar (sem o pato nada muda na tela). Cobre
a ombreira e a folha do lado por onde o pato passa e, com a porta aberta, um pontilhado Bayer do
terraco na metade de dentro do vao (o pato some aos poucos na luz do poente). O muro de pedra
continua a ombreira ate a borda da sala (16x64, repete na horizontal)."""
from itertools import product

from PIL import Image

from revisao_30_portao_partes.corredor import abre
from revisao_30_portao_partes.cores import ESC, P_BRILHO, P_LUZ, P_SOMBRA, PEDRA, REJ
from revisao_30_portao_partes.medidas import CHAO, H, SEAM, VAO, W
from revisao_37_porta_terraco_partes.terraco import BAYER, TERRACO

OMBREIRA = 7          # colunas da ombreira copiadas na frente (6 de pedra + o contorno de dentro)
SOMBRA = 12           # colunas de pontilhado a partir da ombreira, para dentro do vao
MURO_W = 16


def _densidade(u):
    """Fracao de pixels do pontilhado a u colunas da beira de dentro da ombreira (0 = encostado)."""
    if u < 0 or u >= SOMBRA:
        return 0.0
    return max(0.0, 0.95 - u * 0.075)


def _cobre_o_pato(x, y, p, direita, aberto):
    """O pixel p (opaco) do fundo em (x, y) entra na camada da frente?"""
    u = (W - 1 - x) if direita else x            # colunas a partir da beira de fora
    if u < OMBREIRA:
        return True                               # ombreira (e o arco acima dela)
    if (x, y) not in VAO:
        return False
    na_metade = (x >= SEAM) if direita else (x < SEAM)
    if na_metade and (not aberto or TERRACO.get((x, y)) != p[:4]):
        return True                               # a folha do lado da frente
    return aberto and BAYER[y % 4][x % 4] < _densidade(u - OMBREIRA) * 16


def frente(fundo, f, direita=True):
    """Quadro f da camada da frente, recortado do quadro 'fundo' (PIL RGBA 48x64)."""
    aberto = abre(f) > 0.0
    src = fundo.load()
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pixels = im.load()
    for y, x in product(range(H), range(W)):
        p = src[x, y]
        if p[3] and _cobre_o_pato(x, y, p, direita, aberto):
            pixels[x, y] = p
    return im


def confere_copia(frentes, fundos):
    """Toda a frente tem de ser identica ao fundo (sem o pato, a tela nao muda)."""
    for q, fundo in zip(frentes, fundos):
        a, b = q.load(), fundo.load()
        if any(a[x, y][3] and a[x, y] != b[x, y] for y, x in product(range(H), range(W))):
            return False
    return True


def _luz_do_muro(px):
    """Claro embaixo/direita do rejunte, escuro acima/esquerda dele (repete de 16 em 16)."""
    for (x, y), cor in list(px.items()):
        if cor != PEDRA:
            continue
        cima, esq = px.get((x, y - 1)), px.get(((x - 1) % MURO_W, y))
        baixo, dir_ = px.get((x, y + 1)), px.get(((x + 1) % MURO_W, y))
        if REJ in (cima, esq):
            px[(x, y)] = P_LUZ
        elif REJ in (baixo, dir_):
            px[(x, y)] = P_SOMBRA


def muro():
    """Muro que continua a ombreira: fiadas de 7 px como a moldura, contorno em cima e embaixo."""
    px = {}
    for y, x in product(range(H), range(MURO_W)):
        junta = 3 if (y // 7) % 2 else 11
        px[(x, y)] = REJ if (y % 7 == 0 or x == junta) else PEDRA
    _luz_do_muro(px)
    # musgo e lascas para o muro nao ficar chapado (sem quebrar a repeticao de 16 px)
    for q in ((6, 20), (7, 20), (13, 41), (1, 55)):
        px[q] = P_SOMBRA
    for q in ((8, 33), (5, 47)):
        px[q] = P_BRILHO
    for x in range(MURO_W):
        px[(x, 0)] = ESC
        px[(x, CHAO)] = ESC
    im = Image.new("RGBA", (MURO_W, H), (0, 0, 0, 0))
    for q, cor in px.items():
        im.putpixel(q, cor)
    return im
