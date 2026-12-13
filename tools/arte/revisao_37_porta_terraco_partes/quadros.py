"""Os 16 quadros da porta do terraco, com as mesmas medidas e significados do portao antigo
(48x64, origem no meio da soleira = pixel (24, 64)): 0-8 a porta fechada (estados.py) com a
fresta de luz por baixo, 9-15 as folhas girando para fora e mostrando o terraco no poente."""
import math

from PIL import Image

from revisao_30_portao_partes.corredor import abre
from revisao_30_portao_partes.cores import ESC, ESCURECE, MAD_LUZ, MAD_SOMBRA
from revisao_30_portao_partes.medidas import CHAO, H, SEAM, V4, VAO, VAO_X0, VAO_X1, W
from revisao_30_portao_partes.moldura import MOLDURA
from revisao_37_porta_terraco_partes.cores import APAGA_LUZ, FRESTA, FRESTA_FORTE
from revisao_37_porta_terraco_partes.estados import porta_no_quadro
from revisao_37_porta_terraco_partes.terraco import TERRACO

CENTRO_DA_INCLINACAO = 34.0   # linha em volta da qual a ponta solta da folha encolhe


def _luz_por_baixo(px):
    """A linha logo acima da soleira: o ceu acende o vao debaixo da porta fechada."""
    for (x, y) in VAO:
        if y == CHAO - 1:
            px[(x, y)] = FRESTA_FORTE if (x + 2) % 5 else FRESTA


def _coluna_da_folha(px, folha, lado_esq, i, giro):
    """Coluna i (0 = dobradica) da folha girada, lida da folha fechada com a ponta solta mais
    baixa (mais longe) e escurecida 'esc' tons."""
    larg, meia, k, esc = giro
    u = (i + 0.5) * meia / larg
    ui = min(meia - 1, int(u))
    xs = VAO_X0 + i if lado_esq else VAO_X1 - i
    xa = VAO_X0 + ui if lado_esq else VAO_X1 - ui
    s = 1.0 - k * (u / meia)
    for y in range(H):
        ya = int(math.floor(CENTRO_DA_INCLINACAO + (y + 0.5 - CENTRO_DA_INCLINACAO) / s))
        cor = folha.get((xa, ya)) if (xs, y) in VAO else None
        if cor is None:
            continue
        cor = APAGA_LUZ.get(cor, cor)
        if i == larg - 1 and larg < meia:
            cor = MAD_LUZ if lado_esq else MAD_SOMBRA  # a quina da folha
        for _ in range(esc):
            cor = ESCURECE.get(cor, cor)
        px[(xs, y)] = cor


def _folhas_girando(px, folha, a):
    """Folhas abrindo (a = 0..1): estreitam, escurecem e mostram o terraco atras."""
    px.update(TERRACO)
    th = a * math.pi / 2
    meia = SEAM - VAO_X0                  # 18 px por folha
    larg = max(2, int(round(meia * math.cos(th))))
    esc = 0 if th < math.radians(30) else (1 if th < math.radians(60) else 2)
    k = 0.2 * math.sin(th)                # a ponta solta fica mais baixa (mais longe)
    for lado_esq in (True, False):
        for i in range(larg):
            _coluna_da_folha(px, folha, lado_esq, i, (larg, meia, k, esc))


def _contornos(px):
    """Borda do retangulo e a beira de dentro do arco (contorno 181425, familia da pedra)."""
    for x in range(W):
        px[(x, 0)] = ESC
        px[(x, CHAO)] = ESC
    for y in range(H):
        px[(0, y)] = ESC
        px[(W - 1, y)] = ESC
    for (x, y) in list(px):
        if (x, y) not in VAO and any((x + dx, y + dy) in VAO for dx, dy in V4):
            px[(x, y)] = ESC


def _imagem(px):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pixels = im.load()
    for (x, y), cor in px.items():
        if cor is not None and 0 <= x < W and 0 <= y < H:
            pixels[x, y] = cor
    return im


def quadro(f):
    """Quadro f (0..15) da camada de fundo (portao_topo.png)."""
    px = dict(MOLDURA)
    folha = porta_no_quadro(f)
    a = abre(f)
    if a <= 0.0:
        px.update(folha)
        _luz_por_baixo(px)
    else:
        _folhas_girando(px, folha, a)
    _contornos(px)
    return _imagem(px)
