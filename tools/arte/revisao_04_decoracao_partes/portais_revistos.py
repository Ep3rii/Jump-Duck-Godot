"""portal_escadaria e portal_topo de portais.py revistos: a chama da tocha sem repetir (e uma
fagulha subindo), raios e brilhinhos num ciclo de 16 e a laje da soleira com contorno 181425."""
from portais_partes.cores import CONT
from portais_partes.chama import desenha_chama
from portais_partes.detalhes import chao_pedra
from portais_partes.escadaria import portal_escadaria as escadaria_original
from portais_partes.medidas import H as ALTURA_PORTAL
from portais_partes.medidas import W as LARGURA_PORTAL
from portais_partes.medidas import onda as onda_portal
from portais_partes.quadro import put, vazio
from portais_partes.topo import arco_dourado, escada_de_luz, luz_dourada, raios_de_luz
from revisao_04_decoracao_partes.cores import C_PEDRA, V4, c
from revisao_04_decoracao_partes.grade import anel_para, de_hex
from revisao_04_decoracao_partes.movimento import N

BRILHINHOS = ((7, 20), (56, 18), (4, 40), (59, 42), (14, 4), (49, 5))


def _fagulha(q, cx, topo, t):
    """Sempre uma subindo da ponta da chama (duas que se revezam a cada 8 quadros, cada uma
    num desvio para o lado), com 1 px de contorno escuro."""
    f = round(t * N)
    k = f % 8
    lado = 1 if f < 8 else -1
    fx = cx + lado * (1 + k // 3)
    fy = topo - 2 - k
    if k >= 7:
        return
    cor = "fee761" if k < 3 else ("feae34" if k < 5 else "f77622")
    for ox, oy in V4:
        dentro = 0 <= fy + oy < ALTURA_PORTAL and 0 <= fx + ox < LARGURA_PORTAL
        if dentro and q[fy + oy][fx + ox] is None:
            put(q, fx + ox, fy + oy, CONT)
    put(q, fx, fy, cor)


def chama_viva(q, cx, by, t, fase=0.0, alto=6):
    """A chama de portais.py com um 3o ritmo (1 volta) que impede o quadro q de repetir o 8-q."""
    h = alto + round(1.2 * onda_portal(t, fase, 2) + 0.6 * onda_portal(t, fase * 1.7 + 0.3, 3)
                     + 0.7 * onda_portal(t, fase + 0.1, 1))
    sway = round(0.9 * onda_portal(t, fase + 0.25, 1) + 0.45 * onda_portal(t, fase, 3))
    topo = desenha_chama(q, cx, by, h, sway)
    _fagulha(q, cx, topo, t)


def _soleira(g):
    """A laje de pedra da soleira encosta no fim do quadro sem contorno: a linha de baixo e a
    beirada de pedra viram 181425 (familia da pedra)."""
    pedra = {c(h) for h in ("c0cbdc", "8b9bb4", "5a6988", "3a4466")}
    return anel_para(g, C_PEDRA, so=pedra)


def portal_escadaria():
    qs = [de_hex(escadaria_original(f, chama_da_tocha=chama_viva)) for f in range(N)]
    return [_soleira(g) for g in qs]


def _brilhinho16(q, x, y, k):
    """Ciclo de 16 quadros: acende 5 (ponto, cruz, cruz grande, cruz, ponto)."""
    if k >= 5:
        return
    put(q, x, y, "ffffff")
    if k in (1, 2, 3):
        for ox, oy in V4:
            put(q, x + ox, y + oy, "fee761")
    if k == 2:
        for ox, oy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            put(q, x + ox, y + oy, "feae34")


def _portal_topo(f):
    """portal_topo de portais.py com os raios e os brilhinhos num ciclo de 16 (antes o ciclo
    dos brilhinhos era de 8 e o quadro 8 repetia o 0)."""
    t = f / N
    q = vazio()
    pulso = onda_portal(t) + 0.35 * onda_portal(t, 0.2, 2)
    raios_de_luz(q, t, desvio_de_fase=0.03)
    vao = arco_dourado(q)
    luz_dourada(q, vao, pulso)
    escada_de_luz(q, vao)
    for i, (x, y) in enumerate(BRILHINHOS):        # cada brilhinho acende num tempo
        _brilhinho16(q, x, y, (f + i * 5 + (i // 3) * 2) % N)
    chao_pedra(q, 5, 58)
    return q


def portal_topo():
    return [_soleira(de_hex(_portal_topo(f))) for f in range(N)]
