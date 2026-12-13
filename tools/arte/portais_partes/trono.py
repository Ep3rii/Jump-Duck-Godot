"""5. portal_trono (fim do corredor do rei): porta dupla real entreaberta, tochas."""
from itertools import product

from portais_partes.camada import Cam
from portais_partes.chama import tocha_parede
from portais_partes.cores import CONT, PEDRA, PRETO, REJUNTE, VERM
from portais_partes.detalhes import aduelas, chao_pedra, emblema
from portais_partes.mascaras import arco, poligono, retangulo
from portais_partes.medidas import N, onda
from portais_partes.quadro import put, vazio

FOLHAS_DA_PORTA = ([(15, 32), (22, 34), (22, 63.9), (15, 63.9)],
                   [(42, 34), (49, 32), (49, 63.9), (42, 63.9)])


def _cor_ombreira(x, y):
    if x in (14, 52):
        return REJUNTE if (y - 29) % 6 == 5 else "5a6988"
    return REJUNTE if (y - 29) % 6 == 5 else ("c0cbdc" if x in (11, 49) or (y - 29) % 6 == 0 else "8b9bb4")


def _moldura_e_timpano(q, dentro):
    """Moldura de pedra em arco, ombreiras e o timpano vermelho com o gaviao e a verga de ouro."""
    fora = arco(11, 52, 8, 63, 21)
    Cam(PRETO).add(fora, PEDRA).pinta(q)
    aduelas(q, fora - dentro, 31.5, 29, n=13)
    for y, x in product(range(29, 64), list(range(11, 15)) + list(range(49, 53))):
        put(q, x, y, _cor_ombreira(x, y))          # ombreiras retas com blocos
    timpano = {(x, y) for (x, y) in dentro if y <= 29}
    Cam(PRETO).add(timpano, VERM).pinta(q)
    for (x, y) in timpano:
        if (x, y - 1) not in timpano or (x - 1, y) not in timpano or (x + 1, y) not in timpano:
            put(q, x, y, "feae34")
    emblema(q, 28, 18, "fee761", "be4a2f")
    for x, y in ((31, 15), (33, 15), (32, 16)):    # coroinha
        put(q, x, y, "fee761")
    for x in range(15, 49):
        put(q, x, 30, "fee761")
        put(q, x, 31, "f77622")


def _cor_tapete(d, meia, frac):
    if frac < 0.3:
        return "68386c" if d < meia - 1 else "be4a2f"
    return "a22633" if d < meia - 1 else "feae34"


def _fresta(q, t):
    """A fresta entre as folhas: escura, com o tapete vermelho e velas la dentro."""
    for (x, y) in retangulo(22, 32, 41, 63):
        put(q, x, y, PRETO)
    for y, x in product(range(44, 64), range(22, 42)):
        frac = (y - 44) / 19.0
        meia = 2 + frac * 6
        d = abs(x + 0.5 - 32)
        if d <= meia:
            put(q, x, y, _cor_tapete(d, meia, frac))
    brilho = "feae34" if onda(t, 0.1, 2) > 0 else "f77622"     # velas la longe
    for x in (26, 37):
        put(q, x, 40, brilho)
        put(q, x, 41, "be4a2f")


def _folha_da_porta(q, lado):
    """Folha aberta para dentro (trapezio), vermelho com moldura e cravos de ouro."""
    folha = poligono(FOLHAS_DA_PORTA[lado])
    Cam(CONT).add(folha, VERM, lado).pinta(q)
    xs = sorted(set(x for x, _ in folha))
    borda_in = xs[-1] if lado == 0 else xs[0]
    for (x, y) in folha:
        topo = min(yy for xx, yy in folha if xx == x)
        if y == topo or y == 63 or x == borda_in:
            put(q, x, y, "feae34")
        elif x == (xs[0] if lado == 0 else xs[-1]):
            put(q, x, y, "a22633")
        elif y in (topo + 9, topo + 20) and x % 2 == 0:
            put(q, x, y, "fee761")
    for (x, y) in folha:
        if y in (44, 45) and x == (19 if lado == 0 else 44):
            put(q, x, y, "fee761")            # argola


def portal_trono(f):
    t = f / N
    q = vazio()
    _moldura_e_timpano(q, arco(15, 48, 12, 63, 17))
    _fresta(q, t)
    for lado in (0, 1):
        _folha_da_porta(q, lado)
    chao_pedra(q, 6, 57)                           # soleira e tochas dos lados
    tocha_parede(q, 5, 32, t, 0.0)
    tocha_parede(q, 58, 32, t, 0.45)
    return q
