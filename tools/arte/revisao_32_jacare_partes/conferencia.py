"""Conferencia das regras da tira: 16 quadros distintos por estado, so Endesga 32, nenhum
pixel solto, nada encostado na borda, barriga parada e dorso do desmaiado plano."""
from itertools import product

from pixelkit.paleta import ENDESGA32
from revisao_32_jacare_partes.cores import AMARELO, AZUL_ESC, BRANCO, CIANO, PRETO
from revisao_32_jacare_partes.medidas import B, BLOCOS, H, PLAT_X0, PLAT_X1, PLAT_Y, PX, W

PAL = {tuple(c) for c in ENDESGA32}
# nado, mordida, preso e desmaiado: o corpo nao sobe nem desce
QUADROS_BARRIGA_PARADA = list(range(0, 16)) + list(range(32, 64)) + list(range(96, 112))
QUADROS_DESMAIADO = range(96, 112)
CORES_DE_EFEITO = (AMARELO, BRANCO, PRETO, AZUL_ESC, CIANO)


def confere(linhas):
    probs = []
    for d, linha in enumerate(linhas):
        probs += _quadros_repetidos(d, linha)
        for q, cv in enumerate(linha):
            probs += _problemas_do_quadro(d, q, cv)
    probs += _barriga_fora_do_lugar(linhas)
    probs += _dorso_do_desmaiado_torto(linhas)
    return probs


def _quadros_repetidos(d, linha):
    probs = []
    for b in range(len(BLOCOS)):
        bloco = linha[b * 16:(b + 1) * 16]
        assin = {tuple(tuple(r) for r in q.px) for q in bloco}
        if len(assin) < 16:
            probs.append("linha %d %s: %d distintos" % (d, BLOCOS[b], len(assin)))
    return probs


def _tem_vizinho(cv, x, y):
    return any(0 <= x + ex < W and 0 <= y + ey < H and cv.px[y + ey][x + ex] is not None
               for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)))


def _problemas_do_quadro(d, q, cv):
    probs = []
    for y, x in product(range(H), range(W)):
        c = cv.px[y][x]
        if c is None:
            continue
        if tuple(c[:3]) not in PAL:
            probs.append("linha %d q%d: cor fora %s" % (d, q, c))
        if not _tem_vizinho(cv, x, y):
            probs.append("linha %d q%d: pixel solto em %d,%d" % (d, q, x, y))
    # nada encostado na borda do quadro (cortado)
    x_borda = next((x for x in range(W) if cv.px[0][x] is not None or cv.px[H - 1][x] is not None), None)
    if x_borda is not None:
        probs.append("linha %d q%d: encosta em cima/embaixo (x=%d)" % (d, q, x_borda))
    y_borda = next((y for y in range(H) if cv.px[y][0] is not None or cv.px[y][W - 1] is not None), None)
    if y_borda is not None:
        probs.append("linha %d q%d: encosta nos lados (y=%d)" % (d, q, y_borda))
    return probs


def _barriga_fora_do_lugar(linhas):
    """Barriga parada: o contorno de baixo do corpo em B - 1 (linha 0)."""
    probs = []
    for q in QUADROS_BARRIGA_PARADA:
        cv = linhas[0][q]
        x = PX
        fundo = max(y for y in range(H) if cv.px[y][x] is not None and y < B + 1)
        if fundo != B - 1:
            probs.append("q%d: barriga na coluna %d em %d (esperado %d)" % (q, x, fundo, B - 1))
    return probs


def _dorso_do_desmaiado_torto(linhas):
    """Dorso do desmaiado plano e parado (e a plataforma do pato)."""
    probs = []
    for q in QUADROS_DESMAIADO:
        torto = _primeira_coluna_fora_do_dorso(linhas[0][q])
        if torto is not None:
            probs.append("q%d: dorso do desmaiado na coluna %d em %d (esperado %d)" % ((q,) + torto + (PLAT_Y,)))
    return probs


def _primeira_coluna_fora_do_dorso(cv):
    for x in range(PLAT_X0, PLAT_X1 + 1):
        t = min([y for y in range(H) if cv.px[y][x] is not None
                 and cv.px[y][x] not in CORES_DE_EFEITO] or [H])
        if t != PLAT_Y:
            return (x, t)
    return None
