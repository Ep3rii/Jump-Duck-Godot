"""placa.png: botao vermelho afundando com quique (0-7, 7 = apertada) e voltando (8-15)."""
from revisao_06_mecanismos_partes.cores import (BRANCO, CONT, P_D, P_L, P_M, P_S, VERDE, VERDE_E,
                                                VERDE_L, VERM, VERM_L, VERM_S)
from revisao_06_mecanismos_partes.grade import camada, put, vazio

# (topo do botao, largura, poeira, lampada acesa, brilho no botao)
PLACA_ROTEIRO = [
    (8, 12, 0, 0, 3), (9, 12, 0, 0, 4), (10, 12, 0, 0, 5), (11, 14, 1, 1, 6),
    (11, 14, 2, 1, 7), (10, 12, 3, 2, 8), (9, 12, 0, 2, 9), (10, 12, 0, 3, 10),
    (10, 12, 0, 2, 9), (9, 12, 0, 1, 8), (8, 12, 0, 1, 7), (7, 10, 0, 0, 6),
    (7, 12, 0, 0, 5), (8, 14, 1, 0, 4), (8, 12, 2, 0, 3), (8, 12, 0, 0, 2),
]


def placa():
    qs = []
    for (topo, larg, poeira, lamp, bri) in PLACA_ROTEIRO:
        g = vazio(16, 16)
        _base(g)
        # lampada da base: apagada -> acesa (verde) quando apertada
        put(g, 13, 14, [P_D, VERDE_E, VERDE, VERDE_L][lamp])
        put(g, 12, 14, P_S)
        camada(g, _botao(topo, larg, bri), CONT, sem_baixo=True)
        _poeira(g, larg, poeira)
        qs.append(g)
    return qs


def _base(g):
    """Base de pedra encaixada no chao (contorno 3e2731)."""
    base = {}
    for y in range(13, 15):
        for x in range(1, 15):
            base[(x, y)] = P_M
    for x in range(1, 15):
        base[(x, 13)] = P_L
    base[(1, 14)] = P_L
    base[(14, 14)] = P_S
    camada(g, base, CONT)


def _botao(topo, larg, bri):
    x0 = 8 - larg // 2
    alt = 12 - topo + 1   # linhas do botao ate encostar na base (y 12)
    bot = {}
    for y in range(topo, 13):
        for x in range(x0, x0 + larg):
            bot[(x, y)] = VERM
    for x in range(x0, x0 + larg):
        bot[(x, topo)] = VERM_L
        bot[(x, 12)] = VERM_S
    if alt >= 3:
        for x in range(x0, x0 + larg):
            bot[(x, 11)] = VERM_S if alt == 3 else VERM
    bot[(x0, topo)] = VERM
    bot[(x0 + larg - 1, topo)] = VERM_S
    if alt >= 2:
        # brilho de 2 px correndo no topo do botao
        brilho = (x0 + 1 + (bri % max(1, larg - 3)), topo)
        if brilho in bot:
            bot[brilho] = BRANCO
    return bot


def _poeira(g, larg, poeira):
    """Poeira saindo pelos lados quando o botao bate."""
    if not poeira:
        return
    for sx in (-1, 1):
        px = 8 + sx * (larg // 2 + poeira)
        put(g, px, 12 - (poeira > 1), P_L)
        if poeira >= 2:
            put(g, px + sx, 11 - (poeira > 2), P_L)
