"""2. portal_lago (fim do caminho): entrada do pier entre juncos, agua brilhando, vitorias-regias."""
from itertools import product

from portais_partes.camada import Cam
from portais_partes.cores import AGUA, CONT, FOLHA_CONT, MAD, MAD_CLARA, NOITE, NOITE_L, VERDE
from portais_partes.detalhes import chao_grama, emblema
from portais_partes.mascaras import arco, elipse, retangulo
from portais_partes.medidas import N, onda
from portais_partes.quadro import hash_pixel, put, vazio

JUNCOS = [(2, 36, 0.0), (5, 31, 0.3), (8, 38, 0.6), (55, 37, 0.5), (58, 31, 0.8), (61, 39, 0.35)]
BRILHOS_DA_AGUA = ((1, 51), (10, 53), (49, 52), (56, 50), (12, 57), (52, 57))
VITORIAS_REGIAS = ((11, 51, 0.0, True), (52, 54, 0.4, False), (5, 56, 0.7, False), (58, 55, 0.2, True))


def _junco(q, t, x0, ytop, fs):
    """Junco com taboa, balancando com a sua fase."""
    h = 60 - ytop
    hastes = set()
    for i in range(h):
        y = 60 - i
        dx = round(onda(t, fs) * 1.4 * (i / h) ** 1.5)
        hastes.add((x0 + dx, y))
        if i == h // 3:
            hastes.add((x0 + 1 + round(onda(t, fs + 0.1) * 0.6), y - 1))
            hastes.add((x0 + 1, y))
    dx = round(onda(t, fs) * 1.4)
    taboa = retangulo(x0 + dx - 1, ytop, x0 + dx, ytop + 4)
    Cam(FOLHA_CONT).add(hastes, ("63c74d", "3e8948", "3e8948")).pinta(q)
    Cam(CONT).add(taboa, ("b86f50", "733e39", "733e39")).pinta(q)
    put(q, x0 + dx, ytop - 1, "3e8948")


def _vitoria_regia(q, t, cx, cy, fs, flor):
    """Boiando: sobe e desce 1 px."""
    dy = 1 if onda(t, fs) > 0.5 else 0
    m = elipse(cx, cy + dy, 3, 1.2)
    m -= {(cx + 1, cy + dy - 1), (cx + 2, cy + dy - 1), (cx + 1, cy + dy)}
    Cam("193c3e").add(m, VERDE).pinta(q)
    if not flor:
        return
    put(q, cx - 1, cy + dy - 1, "f6757a")
    put(q, cx, cy + dy - 2, "f6757a")
    put(q, cx - 2, cy + dy - 2, "b55088")
    put(q, cx - 1, cy + dy - 2, "ffffff")


def _agua_da_frente(q, f, t):
    """Agua da lagoa de um lado a outro (atras de tudo), juncos, brilhos e vitorias-regias."""
    agua = retangulo(0, 49, 63, 60)
    Cam(NOITE).add(agua, AGUA).pinta(q)
    for (x, y) in agua:                           # faixas: clara em cima, funda embaixo
        if y == 54 and x % 2 == 0 or y > 54:
            put(q, x, y, "124e89")
    for (x0, ytop, fs) in JUNCOS:
        _junco(q, t, x0, ytop, fs)
    for i, (x0, y0) in enumerate(BRILHOS_DA_AGUA):
        k = (f + i * 5) % N                       # brilho correndo na agua
        if k < 6:
            put(q, x0 + k // 2, y0, "2ce8f5")
            put(q, x0 + k // 2 + 1, y0, "ffffff" if k == 2 else "2ce8f5")
    for (cx, cy, fs, flor) in VITORIAS_REGIAS:
        _vitoria_regia(q, t, cx, cy, fs, flor)


def _lago_a_noite(q, t):
    """Cena la dentro: lago a noite, juncos la longe e a lua com o reflexo tremendo."""
    cena = retangulo(21, 25, 42, 63)
    Cam(CONT).add(cena, NOITE).pinta(q)
    for (x, y) in cena:
        if y == 33 and x % 2 or 34 <= y < 36:
            put(q, x, y, NOITE_L)                  # nevoa no horizonte
        elif y >= 36:
            put(q, x, y, "124e89" if y > 50 or (y == 50 and x % 2) else NOITE)
    for x in [x for x in range(21, 43) if hash_pixel(x, 9) % 3 == 0]:   # juncos la longe
        for y in range(31 - hash_pixel(x, 4) % 3, 36):
            put(q, x, y, "193c3e")
    for x, y, cor in ((37, 28, "c0cbdc"), (38, 28, "c0cbdc"), (37, 29, "8b9bb4"), (38, 29, "c0cbdc")):
        put(q, x, y, cor)
    k = round(onda(t, 0, 2))
    for y, w in ((39, 2), (42, 3), (46, 2)):
        for i in range(w):
            put(q, 37 + i + (k if y != 42 else -k), y, "5a6988")


def _cor_passarela(d, meia, frac, prof):
    if d > meia - 1:
        return CONT
    if prof - int(prof) < 0.14 and frac > 0.4:
        return CONT
    if frac > 0.8:
        return "b86f50"
    return "733e39" if frac > 0.45 else CONT


def _passarela(q):
    """Passarela em perspectiva (tabuas escuras) sumindo na nevoa."""
    for y, x in product(range(36, 64), range(21, 43)):
        frac = (y - 36) / 27.0
        meia = 1.5 + frac * 8.0
        prof = (frac ** 0.55) * 8
        d = abs(x + 0.5 - 32)
        if d <= meia:
            put(q, x, y, _cor_passarela(d, meia, frac, prof))


def _estacas_e_placa(q):
    mad = Cam(CONT)
    mad.add(arco(16, 20, 22, 62, 2), MAD, 1)
    mad.add(arco(43, 47, 22, 62, 2), MAD, 2)
    mad.add(retangulo(13, 26, 50, 30), MAD_CLARA, 3)
    mad.pinta(q)
    for x in range(16, 49, 7):
        put(q, x, 28, "b86f50")
    for (cx, cy) in ((15, 28), (48, 28)):          # pregos
        put(q, cx, cy, NOITE_L)
    emblema(q, 29, 27, "0099db", mapa=[".#..#.", "#.##.#"])   # ondinha pintada na placa
    for x0, y in product((16, 43), (34, 36, 48, 50)):          # corda enrolada nas estacas
        for x in range(x0, x0 + 5):
            put(q, x, y, "e4a672" if (x + y) % 3 else "c28569")
    for x0, y in product((17, 44), range(39, 47, 3)):
        put(q, x0 + 2, y, "733e39")


def portal_lago(f):
    t = f / N
    q = vazio()
    _agua_da_frente(q, f, t)
    _lago_a_noite(q, t)
    _passarela(q)
    _estacas_e_placa(q)
    tab = Cam(CONT).add(retangulo(19, 61, 44, 63), MAD_CLARA)   # tabuas da passarela (frente)
    tab.pinta(q)
    for x in range(22, 44, 5):
        put(q, x, 62, "733e39")
        put(q, x, 63, "733e39")
    chao_grama(q, 0, 15)                          # margens de grama nas pontas
    chao_grama(q, 48, 63)
    return q
