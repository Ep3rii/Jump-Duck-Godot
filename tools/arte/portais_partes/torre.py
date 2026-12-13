"""4. portal_torre (fim do pantano): base da torre do Rei Gaviao, portao aberto e estandartes."""
import math
from functools import partial
from itertools import product

from portais_partes.camada import Cam
from portais_partes.cores import CONT, FERRO, MAD, NOITE_L, PEDRA, PRETO, REJUNTE, VERM
from portais_partes.detalhes import aduelas, chao_grama, emblema, rejunte_do_anel, tijolos
from portais_partes.mascaras import arco, retangulo
from portais_partes.medidas import N, TAU, onda
from portais_partes.quadro import put, vazio

HERAS = ((5, 58), (6, 57), (7, 58), (56, 57), (57, 58), (58, 56))


def _dx_estandarte(y, y0, h, t, fase):
    """Quanto a linha y do pano se desloca (ondas descendo pelo pano)."""
    r = y - y0
    return round(1.3 * (r / h) ** 1.2 * onda(t, fase - r * 0.05))


def _pano(x0, y0, w, h, dx_linha):
    m = set()
    for r, i in product(range(h), range(w)):
        corte = r - (h - 4)                        # rabo de andorinha
        if corte > 0 and abs(i + 0.5 - w / 2) < corte * 0.9:
            continue
        m.add((x0 + i + dx_linha(y0 + r), y0 + r))
    return m


def _dobras(q, m, x0, y0, t, fase, dx_linha):
    """Dobras correndo pelo pano."""
    for (x, y) in m:
        r = y - y0
        dobra = math.sin((x - dx_linha(y) - x0) * 1.3 + TAU * t * 1 + fase * 6 + r * 0.25)
        if dobra > 0.75 and q[y][x] == "e43b44":
            put(q, x, y, "f6757a")
        elif dobra < -0.8 and q[y][x] == "e43b44":
            put(q, x, y, "a22633")


def estandarte(q, x0, y0, w, h, t, fase):
    """Estandarte vermelho com o gaviao dourado, tremulando (ondas descendo pelo pano)."""
    dx_linha = partial(_dx_estandarte, y0=y0, h=h, t=t, fase=fase)
    m = _pano(x0, y0, w, h, dx_linha)
    Cam(CONT).add(m, VERM).pinta(q)
    _dobras(q, m, x0, y0, t, fase, dx_linha)
    for r in range(h - 5):                         # barra dourada na beira
        dx = dx_linha(y0 + r)
        put(q, x0 + dx, y0 + r, "feae34")
        put(q, x0 + w - 1 + dx, y0 + r, "f77622")
    emblema(q, x0 + (w - 7) // 2, y0 + 5, "fee761", "be4a2f", dx_linha=dx_linha)
    Cam(CONT).add(retangulo(x0 - 2, y0 - 2, x0 + w + 1, y0 - 1), MAD).pinta(q)
    put(q, x0 - 2, y0 - 2, "feae34")
    put(q, x0 + w + 1, y0 - 2, "feae34")


def _paredao(q, vao):
    """Paredao da base da torre com ameias em cima e a seteira acima do arco."""
    muro = retangulo(4, 8, 59, 63)
    for i in range(6):
        muro |= retangulo(4 + i * 10, 3, 4 + i * 10 + 5, 7)
    Cam(PRETO).add(muro, PEDRA).pinta(q)
    tijolos(q, muro - vao, ox=4, oy=3, sombra_x=52)
    for x in [x for i in range(6) for x in range(4 + i * 10, 4 + i * 10 + 6)]:
        put(q, x, 3, "c0cbdc")                     # topo das ameias claro
    for x in range(4, 60):
        put(q, x, 8, "c0cbdc" if q[7][x] is None or q[7][x] == PRETO else q[8][x])
    Cam(PRETO).add(retangulo(31, 11, 32, 17), PRETO).pinta(q)


def _dente_da_grade(q, vao, x):
    for y in range(23, 27 + (x % 2)):
        if (x, y) in vao:
            put(q, x, y, NOITE_L)
    if (x, 27) in vao:
        put(q, x, 27 + (x % 2), "5a6988")


def _folha_do_portao(q, vao, xa, xb):
    folha = {(x, y) for (x, y) in retangulo(xa, 30, xb, 63) if (x, y) in vao}
    Cam(None).add(folha, MAD).pinta(q)
    for (x, y) in folha:
        if x in (xa + 2,):
            put(q, x, y, "733e39")
        if y in (36, 37, 54, 55):
            put(q, x, y, FERRO[1] if y % 2 else FERRO[0])
    for y in range(30, 64):
        put(q, xb + 1 if xa < 30 else xa - 1, y, CONT)


def _vao_do_portao(q, vao):
    """O vao: escuro, grade levantada em cima e as duas folhas do portao abertas para dentro."""
    Cam(None).add(vao, PRETO).pinta(q)
    for (x, y) in vao:
        put(q, x, y, PRETO)
    for x in range(20, 44, 3):                     # dentes da grade levadica
        _dente_da_grade(q, vao, x)
    for (xa, xb) in ((18, 21), (42, 45)):
        _folha_do_portao(q, vao, xa, xb)


def portal_torre(f):
    t = f / N
    q = vazio()
    vao = arco(18, 45, 22, 63, 13)
    _paredao(q, vao)
    anel = arco(16, 47, 20, 63, 15) - vao          # aduelas do arco
    anel = {(x, y) for (x, y) in anel if y < 40}
    aduelas(q, anel, 31.5, 36.5, n=9)
    rejunte_do_anel(q, anel, vao, 40)
    _vao_do_portao(q, vao)
    for x in range(18, 46):                        # degrau de pedra e grama no pe do muro
        put(q, x, 63, "5a6988" if x % 6 else REJUNTE)
    chao_grama(q, 0, 17, terra=False)
    chao_grama(q, 46, 63, terra=False)
    for (x, y) in HERAS:                           # heras no pe
        put(q, x, y, "3e8948")
    estandarte(q, 7, 13, 7, 23, t, 0.0)
    estandarte(q, 50, 13, 7, 23, t, 0.5)
    return q
