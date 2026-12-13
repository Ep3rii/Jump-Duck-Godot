"""7. portal_vento (fim da escadaria): sacada em arco aberta para o ceu, cortinas ao vento."""
import math

from portais_partes.camada import Cam
from portais_partes.cores import CONT, OURO, PEDRA, PRETO, VERM
from portais_partes.detalhes import aduelas, chao_pedra, rejunte_do_anel, tijolos
from portais_partes.mascaras import arco, retangulo
from portais_partes.medidas import N, TAU, onda
from portais_partes.quadro import put, vazio

NUVENS = ((0, 24, 9, 1), (20, 42, 7, 2), (10, 50, 11, 1))
RISCOS_DE_VENTO = ((19, 5, 0.0), (33, 4, 0.4), (46, 6, 0.7))


def _arco_da_sacada(q):
    fora = arco(7, 56, 3, 63, 24)
    vao = arco(16, 47, 12, 60, 16)
    Cam(PRETO).add(fora, PEDRA).pinta(q)
    tijolos(q, fora - vao, ox=7, oy=3, sombra_x=50)
    anel = arco(13, 50, 9, 63, 19) - vao
    anel = {(x, y) for (x, y) in anel if y < 28}
    aduelas(q, anel, 31.5, 28, n=11)
    rejunte_do_anel(q, anel, vao, 28)
    return vao


def _forma_da_nuvem(wn):
    nuv = set()
    for i in range(wn):
        nuv.add((i, 1))
        if 1 < i < wn - 2:
            nuv.add((i, 0))
        if 2 < i < wn - 4:
            nuv.add((i, -1))
    return nuv


def _nuvem(q, vao, f, x0, y0, wn, vel):
    off = (x0 + f * vel * 32 // N) % 32
    for (i, j) in _forma_da_nuvem(wn):
        x = 16 + (off + i) % 32
        y = y0 + j
        if (x, y) in vao:
            put(q, x, y, "ffffff" if j < 1 else "c0cbdc")


def _risco(q, vao, x, y0, comp):
    for i in range(comp):
        if (x + i, y0) in vao:
            put(q, x + i, y0, "2ce8f5" if i < comp - 1 else "ffffff")


def _ceu(q, vao, f, t):
    """Ceu la fora (azul fundo em cima, mais claro no horizonte) com nuvens passando."""
    for (x, y) in vao:
        if y < 32 or (y == 32 and x % 2) or (y == 33 and x % 4 == 0):
            cor = "124e89"
        else:
            cor = "0099db"
        put(q, x, y, cor)
    for (x0, y0, wn, vel) in NUVENS:
        _nuvem(q, vao, f, x0, y0, wn, vel)
    for (y0, comp, fs) in RISCOS_DE_VENTO:
        _risco(q, vao, 16 + int(((t + fs) % 1.0) * 40) - 6, y0, comp)


def _forma_da_cortina(t, lado):
    cort = set()
    for y in range(14, 60):
        r = (y - 14) / 46.0
        base = 4 + r * 3
        sopro = (1.6 + 2.2 * r) * (0.55 + 0.45 * onda(t, (0.5 if lado else 0.0) - r * 0.6))
        larg = max(2, round(base + sopro - 3 * max(0, r - 0.8) * 4))
        cort.update((16 + i, y) if lado == 0 else (47 - i, y) for i in range(larg))
    return cort


def _cortina(q, t, lado):
    """Cortina soprada pelo vento, com dobras e franja dourada na barra."""
    cort = _forma_da_cortina(t, lado)
    Cam(CONT).add(cort, VERM, lado).pinta(q)
    for (x, y) in cort:
        i = (x - 16) if lado == 0 else (47 - x)
        fase = math.sin(i * 1.6 - y * 0.12 + TAU * t * (1 if lado == 0 else -1))
        if fase > 0.6 and q[y][x] == "e43b44":
            put(q, x, y, "f6757a")
        elif fase < -0.7 and q[y][x] == "e43b44":
            put(q, x, y, "a22633")
    for y in range(16, 59, 6):                     # franja dourada na barra
        xs = [x for (x, yy) in cort if yy == y]
        if xs:
            put(q, max(xs) if lado == 0 else min(xs), y, "feae34")


def portal_vento(f):
    t = f / N
    q = vazio()
    vao = _arco_da_sacada(q)
    _ceu(q, vao, f, t)
    Cam(CONT).add(retangulo(15, 13, 48, 13), OURO).pinta(q)   # varao
    put(q, 14, 13, "feae34")
    put(q, 49, 13, "feae34")
    for lado in (0, 1):
        _cortina(q, t, lado)
    chao_pedra(q, 4, 59)                           # parapeito: laje e balaustres nas pontas
    for x0 in (8, 52):
        Cam(PRETO).add(retangulo(x0, 52, x0 + 3, 60), PEDRA).pinta(q)
        put(q, x0 + 1, 55, "5a6988")
    return q
