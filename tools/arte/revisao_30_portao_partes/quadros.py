"""Os 16 quadros do portao (scripts/objetos/portao_topo.gd): 0-3 fechado com brilho, 4-7
destrancando, 8 fechado e destrancado, 9-15 abrindo (folhas girando para dentro do corredor)."""
import math

from PIL import Image

from revisao_30_portao_partes.brasao import BR_PTS, BR_W, brasao_reflexo
from revisao_30_portao_partes.corredor import abre, corredor
from revisao_30_portao_partes.cores import (BRANCO, ESC, ESCURECE, MAD_LUZ, MAD_SOMBRA, OURO,
                                            P_BRILHO, P_LUZ, P_SOMBRA, PEDRA, RUBI_LUZ)
from revisao_30_portao_partes.folhas import BORDA_FECH, FERRO_Y, FOLHAS, ferrolho
from revisao_30_portao_partes.medidas import CHAO, H, SEAM, V4, VAO, VAO_X0, VAO_X1, W
from revisao_30_portao_partes.moldura import MOLDURA

CENTRO_DA_INCLINACAO = 34.0   # linha em volta da qual a ponta solta da folha encolhe


def _fechado_brilhando(px, folha, f):
    ferrolho(folha, 0)
    brasao_reflexo(folha, -2 + f * 5)
    # o brilho gira no aro da fechadura (dois pontos opostos)
    n = len(BORDA_FECH)
    for k in (0, n // 2):
        folha[BORDA_FECH[(f * 4 + k) % n]] = BRANCO
    if f % 2 == 1:
        px[(23, 2)], px[(24, 3)] = BRANCO, RUBI_LUZ  # o rubi pulsa


def _chave_em_pe(folha):
    ferrolho(folha, 0)
    for q in ((23, 36), (24, 36), (22, 37), (25, 37), (22, 38), (25, 38), (23, 39), (24, 39)):
        folha[q] = P_BRILHO           # argola da chave de prata (em pe)
    folha[(23, 37)], folha[(24, 37)] = P_LUZ, ESC
    folha[(23, 38)], folha[(24, 38)] = ESC, P_LUZ
    folha[(23, 40)], folha[(24, 40)] = PEDRA, P_SOMBRA


def _chave_girada(folha):
    ferrolho(folha, 0)
    for q in ((22, 37), (23, 37), (24, 37), (25, 37), (21, 38), (26, 38), (22, 39),
              (23, 39), (24, 39), (25, 39)):
        folha[q] = P_BRILHO           # a chave girada (deitada)
    folha[(23, 38)], folha[(24, 38)] = ESC, ESC
    for q in ((20, 35), (27, 35), (19, 41), (28, 41)):
        folha[q] = BRANCO              # estalo


def _ferrolho_correndo(folha):
    ferrolho(folha, 7)
    for q in ((22, 38), (23, 38), (24, 38), (25, 38), (23, 37), (24, 39)):
        folha[q] = P_BRILHO
    folha[(23, 37)] = BRANCO
    brasao_reflexo(folha, BR_W * 0.5, largura=3.0)
    for q in ((VAO_X1 - 7, FERRO_Y - 2), (VAO_X1 - 9, FERRO_Y + 5)):
        folha[q] = BRANCO              # faisca da barra correndo


def _destrancado(folha):
    ferrolho(folha, 26)
    for (x, y) in BR_PTS:
        folha[(x, y)] = OURO[0] if (x + y) % 3 else BRANCO  # o brasao acende inteiro
    for q in ((23, 36), (23, 38), (22, 37), (24, 37), (23, 37)):
        folha[q] = BRANCO              # a chave vira brilho


def _pecas_sobre_as_folhas(px, folha, f):
    """Estado das pecas sobre as folhas; f == 8 (fechado e destrancado) e dali em diante nada
    brilha."""
    if f <= 3:
        _fechado_brilhando(px, folha, f)
    elif f == 4:
        _chave_em_pe(folha)
    elif f == 5:
        _chave_girada(folha)
    elif f == 6:
        _ferrolho_correndo(folha)
    elif f == 7:
        _destrancado(folha)


def _coluna_da_folha(px, folha, lado_esq, i, giro):
    """Coluna i (0 = dobradica) da folha girada, lida da folha fechada com a ponta solta mais
    baixa (mais longe) e escurecida 'esc' tons."""
    larg, meia, k, esc = giro
    u = (i + 0.5) * meia / larg   # 0 = dobradica
    ui = min(meia - 1, int(u))
    xs = VAO_X0 + i if lado_esq else VAO_X1 - i
    xa = VAO_X0 + ui if lado_esq else VAO_X1 - ui
    s = 1.0 - k * (u / meia)
    for y in range(H):
        ya = int(math.floor(CENTRO_DA_INCLINACAO + (y + 0.5 - CENTRO_DA_INCLINACAO) / s))
        cor = folha.get((xa, ya)) if (xs, y) in VAO else None
        if cor is None:
            continue
        if i == larg - 1 and larg < meia:
            cor = MAD_LUZ if lado_esq else MAD_SOMBRA  # a quina da folha
        for _ in range(esc):
            cor = ESCURECE.get(cor, cor)
        px[(xs, y)] = cor


def _folhas_girando(px, folha, a):
    px.update(corredor())
    th = a * math.pi / 2
    meia = SEAM - VAO_X0                  # 18 px por folha
    larg = max(2, int(round(meia * math.cos(th))))
    esc = 0 if th < math.radians(30) else (1 if th < math.radians(60) else 2)
    k = 0.2 * math.sin(th)                # a ponta solta fica mais baixa (mais longe)
    for lado_esq in (True, False):
        for i in range(larg):
            _coluna_da_folha(px, folha, lado_esq, i, (larg, meia, k, esc))


def _contornos(px):
    """Borda do retangulo e a beira de dentro do arco."""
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
    d = im.load()
    for (x, y), cor in px.items():
        if cor is not None and 0 <= x < W and 0 <= y < H:
            d[x, y] = cor
    return im


def quadro(f):
    px = dict(MOLDURA)
    folha = dict(FOLHAS)
    _pecas_sobre_as_folhas(px, folha, f)
    a = abre(f)
    if a <= 0.0:
        px.update((q, cor) for q, cor in folha.items() if cor is not None)
    else:
        _folhas_girando(px, folha, a)
    _contornos(px)
    return _imagem(px)
