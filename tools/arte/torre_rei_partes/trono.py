"""Trono (16 quadros 48x48): pedra e ouro, almofada vermelha, asas no espaldar; um brilho corre
no ouro e as joias pulsam."""
import math

from torre_rei_partes.cores import CLAREIA, ESC, OURO, OURO_C, PEDRA, RUBI, VERM, VERM_C
from torre_rei_partes.mascaras import N, V4, borda_fora, camada, dentro, pinta, relevo, vazio
from torre_rei_partes.trono_formas import (
    ALMOFADA, BASE, BRACO, BRACO_TAMPA, CRISTA_O, DEGRAU, ENCOSTO, JOIA1, JOIA2, PAINEL,
    PAINEL_ARO, PENAS, PENAS_MASCARA, PLACA, TW, sim)


def trono():
    return [_quadro_trono(f) for f in range(N)]


def _quadro_trono(f):
    qd = vazio(TW, TW)
    ouro = set()
    for i in (3, 2, 1, 0):
        ouro |= _pena(qd, i)
    camada(qd, ENCOSTO, PEDRA)
    aro = {p for p in ENCOSTO if any((p[0] + dx, p[1] + dy) not in ENCOSTO for dx, dy in V4)}
    relevo(qd, aro, OURO, todo=ENCOSTO)
    ouro |= aro
    _painel(qd, ouro)
    camada(qd, CRISTA_O, OURO, contorno=ESC)
    ouro |= CRISTA_O - JOIA1
    for lado in (False, True):
        _braco(qd, ouro, lado)
    _assento(qd, ouro)
    # brilho correndo no ouro (faixa diagonal), so nos pixels de ouro
    pos = f * 7 - 14
    for x, y in ouro:
        if dentro(qd, x, y) and pos <= x + y * 0.6 < pos + 3 and qd[y][x] in CLAREIA:
            qd[y][x] = CLAREIA[qd[y][x]]
    # joias pulsando
    nivel = 1 + round(1.4 * math.sin(2 * math.pi * f / N))
    for js in (JOIA1, JOIA2):
        _joia(qd, js, nivel)
    pinta(qd, borda_fora(JOIA2), OURO_C)
    return qd


def _pena(qd, i):
    """Pena i das duas asas, com a ponta de ouro (devolvida) e o canhao em sombra."""
    pm = sim(PENAS_MASCARA[i])
    camada(qd, pm, PEDRA)
    (tx, ty), (bx, by) = PENAS[i]
    pontas = {(x, y) for x, y in pm
              if math.hypot(min(x, TW - 1 - x) - tx, y - ty) < 3.2}
    relevo(qd, pontas, OURO, todo=pm)
    # canhao da pena: risco de sombra ao longo do meio
    for t in range(4, 12):
        x = round(tx + (bx - tx) * t / 16.0)
        y = round(ty + (by - ty) * t / 16.0)
        for xx in [xx for xx in (x, TW - 1 - x) if (xx, y) in pm and (xx, y) not in pontas]:
            qd[y][xx] = PEDRA[2]
    return pontas


def _painel(qd, ouro):
    relevo(qd, PAINEL_ARO, OURO, todo=PAINEL_ARO | PAINEL)
    for x, y in PAINEL_ARO:              # o aro do painel e uma moldura: luz em cima/esq.
        qd[y][x] = OURO[0] if (y == 11 or x == 18) else OURO[2]
    ouro |= PAINEL_ARO
    relevo(qd, PAINEL, VERM)
    for x, y in PAINEL:                  # capitone: botoes em losango
        if (x - 19) % 4 == 1 and (y - 12) % 4 == 1 and 13 <= y <= 27:
            qd[y][x] = VERM[2]
        if (x - 19) % 4 == 3 and (y - 12) % 4 == 3 and 13 <= y <= 27:
            qd[y][x] = VERM[2]


def _braco(qd, ouro, lado):
    b = BRACO if not lado else sim(BRACO) - BRACO
    camada(qd, b, PEDRA)
    t = BRACO_TAMPA if not lado else sim(BRACO_TAMPA) - BRACO_TAMPA
    camada(qd, t, OURO)
    ouro |= t
    # voluta na tampa
    vx = 10 if not lado else TW - 1 - 10
    qd[22][vx] = OURO_C
    qd[23][vx + (1 if not lado else -1)] = OURO_C


def _assento(qd, ouro):
    """Base com faixa e placa de ouro, almofada com borlas e o degrau com fio de ouro."""
    camada(qd, BASE, PEDRA)
    faixa = {(x, 35) for x in range(15, 33)}
    relevo(qd, faixa, (OURO[1], OURO[1], OURO[1]))
    ouro |= faixa
    camada(qd, PLACA, OURO, contorno=OURO_C)
    ouro |= PLACA
    camada(qd, ALMOFADA, VERM, contorno=VERM_C)
    for x in (15, 32):                   # borlas
        qd[33][x] = OURO[1]
        qd[34][x] = OURO[2]
        ouro |= {(x, 33), (x, 34)}
    camada(qd, DEGRAU, PEDRA, sem_baixo=False)
    for x in range(6, 42):               # fio de ouro na beira do degrau
        qd[44][x] = OURO[1]
        ouro.add((x, 44))


def _joia(qd, js, nivel):
    xm, ym = min(p[0] for p in js), min(p[1] for p in js)
    for x, y in js:
        i = 1 + nivel - 1
        if x == xm and y == ym or (x, y) == (xm + 1, ym) and js is JOIA2:
            i += 1
        if y == max(p[1] for p in js):
            i -= 1
        qd[y][x] = RUBI[max(0, min(3, i))]
