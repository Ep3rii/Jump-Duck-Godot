"""porta_abrir.png: porta de madeira 16x48 girando para dentro do batente (0 fechada .. 15 aberta)."""
from revisao_06_mecanismos_partes.cores import CONT, MAD, MAD_L, MAD_S, N, P_D, P_DD, P_M, P_S
from revisao_06_mecanismos_partes.grade import put, rect, vazio

PORTA_LARG = [16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 0]
PORTA_RECUO = [0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 0]   # perspectiva da borda de longe


def _porta_cheia():
    """Porta fechada de 16x48 = topo + meio + base de porta.png (tabuas de 4 px com veio claro,
    fresta escura, faixa de ferro com rebites, contorno 3e2731)."""
    g = vazio(16, 48)
    for banda, yf in ((0, 3), (1, 7), (2, 10)):
        y0 = banda * 16
        rect(g, 0, y0, 16, 16, MAD)
        for x in (1, 5, 9, 13):
            rect(g, x, y0, 1, 16, MAD_L)
        for x in (4, 8, 12):
            rect(g, x, y0, 1, 16, MAD_S)
        rect(g, 0, y0 + yf, 16, 3, P_S)
        rect(g, 0, y0 + yf, 16, 1, P_M)
        put(g, 2, y0 + yf + 1, P_DD)
        put(g, 13, y0 + yf + 1, P_DD)
    for y in range(48):
        put(g, 0, y, CONT)
        put(g, 15, y, CONT)
    rect(g, 0, 0, 16, 1, CONT)
    rect(g, 0, 47, 16, 1, CONT)
    return g


def _batente(g):
    """Verga do batente (aparece quando a porta gira): 16x4, como o quadro 'aberta' de porta.png."""
    rect(g, 0, 0, 16, 4, CONT)
    rect(g, 1, 1, 14, 2, MAD)
    rect(g, 1, 1, 14, 1, MAD_L)
    rect(g, 1, 2, 14, 1, MAD_S)
    put(g, 0, 4, CONT)          # dobradicas presas no batente
    put(g, 0, 5, P_DD)


def porta_abrir():
    cheia = _porta_cheia()
    return [_porta_quadro(cheia, q) for q in range(N)]


def _porta_quadro(cheia, q):
    g = vazio(16, 48)
    if q > 0:
        _batente(g)
    w, rec = PORTA_LARG[q], PORTA_RECUO[q]
    if w <= 0:
        return g
    escurece = _escurecimento(w)
    for i in range(w):
        _porta_coluna(g, cheia, i, w, rec, escurece)
    if 2 <= w <= 13:
        _espessura(g, w)
    return g


def _escurecimento(w):
    # mais girada = menos luz na face (a luz vem de frente/esquerda)
    escurece = {}
    if w <= 11:
        escurece[MAD_L] = MAD
    if w <= 6:
        escurece[MAD_L], escurece[MAD] = MAD, MAD_S
        escurece[P_M], escurece[P_S] = P_S, P_D
    return escurece


def _coluna_fonte(i, w):
    if i == 0:
        return 0
    if i == w - 1:
        return 15
    return 1 + ((i - 1) * 14) // max(1, w - 2)


def _porta_coluna(g, cheia, i, w, rec, escurece):
    sx = _coluna_fonte(i, w)
    r = int(round(rec * i / max(1, w - 1)))
    for y in range(r, 48 - r):
        cor = cheia[y][sx]
        if y == r or y == 47 - r:
            cor = CONT
        g[y][i] = escurece.get(cor, cor)


def _espessura(g, w):
    """Espessura da tabua na borda de longe (aparece quando gira)."""
    for y in range(48):
        if not (g[y][w - 1] == CONT and 0 < y < 47 and w - 2 > 0):
            continue
        vizinho = g[y][w - 2]
        if vizinho in (CONT, None):
            continue
        g[y][w - 2] = MAD_S if vizinho in (MAD, MAD_L) else vizinho
