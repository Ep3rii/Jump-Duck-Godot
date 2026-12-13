"""Cabeca do boneco de ave: oval com a crista do grito, bico em gancho e olho."""
from revisao_02_inimigos_partes.cores import AMARELO, LARANJA, OURO, PRETO, VERMELHO
from revisao_02_inimigos_partes.geometria import oval

OLHO_EM_X = ((-1, -1), (0, 0), (1, 1), (-1, 1), (1, -1))


def cabeca(d, m, esp, pescoco, cabeca_dy, crista):
    """Cabeca (sobe/abaixa com cabeca_dy; pescoco estica para a frente) e a crista arrepiada do
    grito: 1-2 penas em cima da cabeca, para tras. Devolve o centro da cabeca."""
    hx, hy = 6.4 + pescoco, -2.6 + cabeca_dy
    d.poli(m.pontos(oval(hx, hy, 2.9, 2.7, 16)), esp["cabeca"], "cabeca")
    for i in range(crista):
        d.poli(m.pontos([(hx - 1.6 - i * 1.1, hy - 2.0), (hx - 2.6 - i * 1.3, hy - 3.8 - 0.4 * i),
                         (hx - 0.6 - i * 1.1, hy - 2.4)]), esp["cabeca"], "cabeca")
    return hx, hy


def _pixels_do_bico(abre, k):
    """(x, y, cor) do bico em gancho (amarelo, ponta laranja); abre = 0 fechado, 1..2 aberto."""
    if abre == 0:
        bpx = [(0, 0, AMARELO), (1, 0, AMARELO), (0, 1, AMARELO), (1, 1, OURO), (2, 1, LARANJA)]
        if k > 1.2:
            bpx += [(2, 0, AMARELO), (2, 2, LARANJA), (1, 2, OURO)]
        return bpx
    bpx = [(0, 0, AMARELO), (1, 0, AMARELO), (2, 0, AMARELO), (2, 1, LARANJA)]
    bpx += [(0, 1 + j, VERMELHO) for j in range(abre)]
    bpx += [(0, 1 + abre, AMARELO), (1, 1 + abre, OURO)]
    if k > 1.2:
        bpx += [(3, 1, LARANJA), (1, 1, VERMELHO) if abre >= 2 else (1, 1, AMARELO)]
    return bpx


def pinta_bico(cv, m, hx, hy, abre, k):
    """Bico encostado na frente da cabeca."""
    bx0, by0 = hx + 2.6, hy - 0.8
    for bx, by, c in _pixels_do_bico(abre, k):
        m.pinta(cv, bx0 + bx / k, by0 + by / k, c, "bico")


def pinta_olho(cv, m, esp, hx, hy, tipo):
    """Olho de 1 px quase preto com a sobrancelha brava; em X (derrota) ou fechado."""
    k = esp["k"]
    ex, ey = hx + 0.7, hy - 0.4
    if tipo == "x":
        for (a, b) in OLHO_EM_X:
            m.pinta(cv, ex + a / k, ey + b / k, PRETO, "olho")
    elif tipo == "fechado":
        for a in (-1, 0, 1):
            m.pinta(cv, ex + a / k, ey, PRETO, "olho")
    else:
        m.pinta(cv, ex - 1.0 / k, ey - 1.0 / k, esp["sobrancelha"], "olho")
        m.pinta(cv, ex, ey - 1.0 / k, esp["sobrancelha"], "olho")
        m.pinta(cv, ex, ey, PRETO, "olho")
