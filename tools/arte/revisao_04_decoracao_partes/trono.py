"""Trono de torre_rei.py: o brilho atravessa o ouro nos 16 quadros e as joias pulsam com dois
ritmos (antes os quadros 12-15 eram iguais)."""
import math

from revisao_04_decoracao_partes.cores import V4
from revisao_04_decoracao_partes.movimento import N, TAU
from torre_rei_partes import cores as tr_cores
from torre_rei_partes import mascaras as tr_mascaras
from torre_rei_partes import trono_formas as tr_trono

TW = tr_trono.TW
OURO, PEDRA, VERM = tr_cores.OURO, tr_cores.PEDRA, tr_cores.VERM
CRISTA_DESENHO = ["..OOOO..", ".OOOOOO.", "OOOJJOOO", "OOJJJJOO", ".OOJJOO.", "..OOOO.."]


def _encosto():
    encosto = set()
    for y in range(3, 35):
        meia = {3: 3, 4: 5, 5: 7, 6: 8}.get(y, 9)
        for x in range(24 - meia, 24 + meia):
            encosto.add((x, y))
    return encosto


def _formas():
    """As mascaras fixas do trono (iguais em todos os quadros)."""
    painel = {(x, y) for x in range(19, 29) for y in range(12, 29)}
    crista = tr_mascaras.mapa(CRISTA_DESENHO, 20, 0)
    return {
        "penas": [tr_trono.capsula(a, b, 1.6) for a, b in tr_trono.PENAS],
        "encosto": _encosto(),
        "painel": painel,
        "painel_aro": tr_mascaras.borda_fora(painel),
        "crista_o": set(crista),
        "joia1": {p for p, ch in crista.items() if ch == "J"},
        "braco": {(x, y) for x in range(8, 15) for y in range(25, 43)},
        "braco_tampa": {(x, y) for x in range(7, 16) for y in range(21, 25)} - {(7, 21), (15, 21)},
        "almofada": {(x, y) for x in range(15, 33) for y in range(28, 33)} - {(15, 28), (32, 28)},
        "base": {(x, y) for x in range(15, 33) for y in range(33, 43)},
        "degrau": {(x, y) for x in range(5, 43) for y in range(43, 47)},
        "placa": {(x, y) for x in range(21, 27) for y in range(36, 41)} - {(21, 36), (26, 36), (21, 40), (26, 40)},
        "joia2": {(23, 37), (24, 37), (23, 38), (24, 38), (23, 39), (24, 39)},
    }


def _penas(qd, penas):
    """Penas de pedra com a ponta de ouro e o veio escuro; devolve o ouro das pontas."""
    ouro = set()
    for i in (3, 2, 1, 0):
        pm = tr_trono.sim(penas[i])
        tr_mascaras.camada(qd, pm, PEDRA)
        (tx, ty), (bx, by) = tr_trono.PENAS[i]
        pontas = {(x, y) for x, y in pm if math.hypot(min(x, TW - 1 - x) - tx, y - ty) < 3.2}
        tr_mascaras.relevo(qd, pontas, OURO, todo=pm)
        ouro |= pontas
        _veio(qd, pm, pontas, (tx, ty), (bx, by))
    return ouro


def _veio(qd, pm, pontas, ponta, base):
    """Veio escuro ao longo da pena (dos dois lados: o trono e simetrico)."""
    (tx, ty), (bx, by) = ponta, base
    veio = [(round(tx + (bx - tx) * t / 16.0), round(ty + (by - ty) * t / 16.0)) for t in range(4, 12)]
    for xx, y in [(xx, y) for x, y in veio for xx in (x, TW - 1 - x)]:
        if (xx, y) in pm and (xx, y) not in pontas:
            qd[y][xx] = PEDRA[2]


def _encosto_e_painel(qd, fm):
    encosto, painel, painel_aro = fm["encosto"], fm["painel"], fm["painel_aro"]
    tr_mascaras.camada(qd, encosto, PEDRA)
    aro = {p for p in encosto if any((p[0] + dx, p[1] + dy) not in encosto for dx, dy in V4)}
    tr_mascaras.relevo(qd, aro, OURO, todo=encosto)
    tr_mascaras.relevo(qd, painel_aro, OURO, todo=painel_aro | painel)
    for x, y in painel_aro:
        qd[y][x] = OURO[0] if (y == 11 or x == 18) else OURO[2]
    tr_mascaras.relevo(qd, painel, VERM)
    for x, y in painel:
        if (x - 19) % 4 == 1 and (y - 12) % 4 == 1 and 13 <= y <= 27:
            qd[y][x] = VERM[2]
        if (x - 19) % 4 == 3 and (y - 12) % 4 == 3 and 13 <= y <= 27:
            qd[y][x] = VERM[2]
    tr_mascaras.camada(qd, fm["crista_o"], OURO, contorno=tr_cores.ESC)
    return aro | painel_aro | (fm["crista_o"] - fm["joia1"])


def _bracos(qd, braco, braco_tampa):
    ouro = set()
    for lado in (False, True):
        b = braco if not lado else tr_trono.sim(braco) - braco
        tr_mascaras.camada(qd, b, PEDRA)
        t = braco_tampa if not lado else tr_trono.sim(braco_tampa) - braco_tampa
        tr_mascaras.camada(qd, t, OURO)
        ouro |= t
        vx = 10 if not lado else TW - 1 - 10
        qd[22][vx] = tr_cores.OURO_C
        qd[23][vx + (1 if not lado else -1)] = tr_cores.OURO_C
    return ouro


def _assento_e_degrau(qd, fm):
    ouro = set()
    tr_mascaras.camada(qd, fm["base"], PEDRA)
    faixa = {(x, 35) for x in range(15, 33)}
    tr_mascaras.relevo(qd, faixa, (OURO[1], OURO[1], OURO[1]))
    ouro |= faixa
    tr_mascaras.camada(qd, fm["placa"], OURO, contorno=tr_cores.OURO_C)
    ouro |= fm["placa"]
    tr_mascaras.camada(qd, fm["almofada"], VERM, contorno=tr_cores.VERM_C)
    for x in (15, 32):
        qd[33][x] = OURO[1]
        qd[34][x] = OURO[2]
        ouro |= {(x, 33), (x, 34)}
    tr_mascaras.camada(qd, fm["degrau"], PEDRA, sem_baixo=False)
    for x in range(6, 42):
        qd[44][x] = OURO[1]
        ouro.add((x, 44))
    return ouro


def _brilho_no_ouro(qd, ouro, f):
    """Faixa diagonal que atravessa TODO o ouro em 16 passos (laco: sai por um lado no quadro
    15 e entra pelo outro no 0); a faixa tem um nucleo branco de 1 px."""
    lo = min(x + y * 0.6 for x, y in ouro) - 3
    hi = max(x + y * 0.6 for x, y in ouro) + 1
    pos = lo + (hi - lo) * f / N
    for x, y in ouro:
        v = x + y * 0.6
        if tr_mascaras.dentro(qd, x, y) and pos <= v < pos + 3.5 and qd[y][x] in tr_cores.CLAREIA:
            qd[y][x] = tr_cores.CLAREIA[qd[y][x]]


def _joia(qd, js, nivel, realce_duplo):
    xm, ym = min(p[0] for p in js), min(p[1] for p in js)
    ymax = max(p[1] for p in js)
    for x, y in js:
        i = nivel
        if x == xm and y == ym or (x, y) == (xm + 1, ym) and realce_duplo:
            i += 1
        if y == ymax:
            i -= 1
        qd[y][x] = tr_cores.RUBI[max(0, min(3, i))]


def _quadro(fm, f):
    qd = tr_mascaras.vazio(TW, TW)
    ouro = _penas(qd, fm["penas"])
    ouro |= _encosto_e_painel(qd, fm)
    ouro |= _bracos(qd, fm["braco"], fm["braco_tampa"])
    ouro |= _assento_e_degrau(qd, fm)
    _brilho_no_ouro(qd, ouro, f)
    # joias: pulso lento + cintilada rapida (dois ritmos: nenhum quadro igual a outro)
    nivel = 1 + round(1.2 * math.sin(TAU * f / N) + 0.6 * math.sin(TAU * 3 * f / N + 0.7))
    _joia(qd, fm["joia1"], nivel, False)
    _joia(qd, fm["joia2"], nivel, True)
    tr_mascaras.pinta(qd, tr_mascaras.borda_fora(fm["joia2"]), tr_cores.OURO_C)
    return qd


def trono():
    fm = _formas()
    return [_quadro(fm, f) for f in range(N)]
