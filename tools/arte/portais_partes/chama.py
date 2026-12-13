"""Chama de tocha dos portais e a tocha presa na parede."""
from portais_partes.camada import Cam
from portais_partes.cores import CONT, FERRO, MAD, PRETO
from portais_partes.mascaras import retangulo
from portais_partes.medidas import onda
from portais_partes.quadro import put


def _linha_da_chama(formas, cx, y, dx, meia, frac):
    m, miolo, nucleo = formas
    for x in range(cx - 3, cx + 4):
        d = abs(x + 0.5 - (cx + 0.5 + dx))
        if d > meia:
            continue
        m.add((x, y))
        if d <= meia - 1.0 and frac < 0.65:
            miolo.add((x, y))
        if d <= 0.5 and frac < 0.35:
            nucleo.add((x, y))


def desenha_chama(q, cx, by, h, sway):
    """Chama de altura h com a ponta desviada 'sway' px; devolve a linha do topo."""
    m, nucleo, miolo = set(), set(), set()
    for i in range(h):
        frac = i / max(1, h - 1)
        meia = 1.6 * (1 - frac) ** 0.7 + 0.2
        _linha_da_chama((m, miolo, nucleo), cx, by - i, sway * frac, meia, frac)
    Cam(CONT).add(m, "f77622").pinta(q)
    topo = min(yy for _, yy in m)
    for (x, y) in m:
        if y == topo:
            put(q, x, y, "be4a2f")
    for (x, y) in miolo:
        put(q, x, y, "feae34")
    for (x, y) in nucleo:
        put(q, x, y, "fee761")
    return topo


def chama(q, cx, by, t, fase=0.0, alto=6):
    """Chama de tocha tremulando: base em (cx, by), sobe uns 'alto' px."""
    h = alto + round(1.2 * onda(t, fase, 2) + 0.6 * onda(t, fase * 1.7 + 0.3, 3))
    sway = round(0.9 * onda(t, fase + 0.25, 1))
    desenha_chama(q, cx, by, h, sway)


def tocha_parede(q, cx, y_suporte, t, fase=0.0, chama_da_tocha=chama):
    """Tocha presa na parede: suporte de ferro, cabo de madeira e chama em cima
    (chama_da_tocha: o revisao_04 passa a chama com um ritmo a mais)."""
    Cam(PRETO).add(retangulo(cx - 2, y_suporte, cx + 2, y_suporte + 1), FERRO) \
        .add(retangulo(cx - 1, y_suporte + 2, cx + 1, y_suporte + 2), FERRO).pinta(q)
    Cam(CONT).add(retangulo(cx - 1, y_suporte - 6, cx, y_suporte - 1), MAD).pinta(q)
    Cam(CONT).add(retangulo(cx - 2, y_suporte - 8, cx + 1, y_suporte - 6), ("5a6988", "3a4466", "262b44")).pinta(q)
    chama_da_tocha(q, cx, y_suporte - 9, t, fase)
