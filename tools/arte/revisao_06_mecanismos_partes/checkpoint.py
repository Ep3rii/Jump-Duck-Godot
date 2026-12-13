"""checkpoint.png: 0 apagado, 1-16 bandeira subindo o mastro (vermelha vira verde), 17-32
tremulando no alto."""
import math

from revisao_06_mecanismos_partes.brilho import estrela
from revisao_06_mecanismos_partes.cores import (BRANCO, CONT, MAD, MAD_L, MAD_S, N, OURO, OURO_L,
                                                OURO_S, VERDE, VERDE_L, VERM, VERM_L, VERM_S)
from revisao_06_mecanismos_partes.grade import camada, copia, lerp, put, rect, vazio

CK_EMENDA = 12   # quadro do laco (17 + 12 = 29) igual ao fim da subida
CK_ALTURAS = [13, 13, 12, 11, 10, 9, 8, 7, 6, 5, 5, 4, 4, 4, 4, 4]   # topo do pano na subida


def _mastro(g):
    """Mastro de 4 px (contorno 3e2731, luz, corpo, contorno), base de madeira e ponteira."""
    for y in range(3, 25):
        put(g, 2, y, CONT)
        put(g, 3, y, VERDE_L)
        put(g, 4, y, VERDE)
        put(g, 5, y, CONT)
    base = {}
    for y in range(25, 28):
        for x in range(1, 7):
            base[(x, y)] = MAD
    for x in range(1, 7):
        base[(x, 25)] = MAD_L
        base[(x, 27)] = MAD_S
    camada(g, base, CONT, sem_baixo=False)
    rect(g, 1, 24, 6, 1, CONT)
    put(g, 2, 24, CONT)
    # ponteira dourada
    pont = {(3, 1): OURO_L, (4, 1): OURO, (3, 2): OURO, (4, 2): OURO_S}
    camada(g, pont, CONT)


def _bandeira(g, y0, larg, alt, q_onda, cor_l, cor, cor_s, amp=1.0, murcha=0.0, ponta=False):
    """Bandeira presa no mastro (x=6) com o topo em y0. Colunas de 1 px numa onda; murcha 0..1
    faz o pano cair (as colunas de fora encurtam e descem)."""
    # dobras escuras que correm com a onda (3 px de periodo)
    dobra = int(q_onda * 0.75) if not ponta else int(q_onda * 0.75) + int(q_onda) % 2
    cheio = {}
    for col in range(larg):
        hcol = max(2, alt - (col * (alt - 2)) // max(1, larg))      # afina para a ponta
        caida = int(round(murcha * col * 1.3))
        onda = math.sin(q_onda * 2 * math.pi / N + col * 0.75) + 0.4 * math.sin(q_onda * 4 * math.pi / N + col * 1.3)
        dy = int(round(amp * onda * min(1.0, col / 3.0)))
        if ponta and col >= larg - 3:
            # a ponta estala por conta propria (3 batidas por laco), defasada da onda
            dy += int(round(0.9 * math.sin(q_onda * 6 * math.pi / N + col * 1.1 + 0.6)))
        ytop = y0 + (alt - hcol) // 2 + dy + caida
        cor_coluna = cor if (col + dobra) % 3 != 2 else cor_s
        for y in range(ytop, ytop + hcol):
            cheio[(6 + col, y)] = cor_l if (y == ytop and col < larg - 1) else cor_coluna
    camada(g, cheio, CONT)


def checkpoint():
    qs = [_apagado()]
    qs += [_subindo(i) for i in range(N)]
    qs += [_tremulando(i) for i in range(N)]
    # o fim da subida (16) e igual ao quadro 29 do tremular: checkpoint.gd emenda o laco ali
    qs[16] = copia(qs[17 + CK_EMENDA])
    return qs


def _apagado():
    """0: apagado, bandeira vermelha murcha no pe do mastro."""
    g = vazio(14, 28)
    _mastro(g)
    cheio = {}
    for col, (y0, y1) in enumerate(((13, 22), (14, 21), (15, 20), (16, 19), (17, 18))):
        for y in range(y0, y1):
            cheio[(6 + col, y)] = VERM
    camada(g, cheio, CONT)
    for x, y in ((6, 19), (6, 20), (7, 18), (7, 19), (8, 18)):
        put(g, x, y, VERM_S)
    put(g, 6, 14, VERM_L)
    return g


def _cores_da_subida(i):
    if i < 6:
        return (VERM_L, VERM, VERM_S)
    if i == 6:
        return (BRANCO, VERM_L, VERM)    # o pano brilha ao virar
    if i == 7:
        return (BRANCO, VERDE_L, VERDE)
    return (VERDE_L, VERDE_L, VERDE)


def _subindo(i):
    """1-16: sobe do pe (y 13) ate o alto (y 4), desenrolando; vira verde no meio do caminho."""
    g = vazio(14, 28)
    _mastro(g)
    t = i / (N - 1.0)
    larg = int(round(lerp(5, 8, min(1.0, t * 1.5))))
    alt = int(round(lerp(9, 7, t)))
    murcha = max(0.0, 1.0 - t * 1.6)
    cores = _cores_da_subida(i)
    _bandeira(g, CK_ALTURAS[i], larg, alt, i * 1.0, cores[0], cores[1], cores[2],
              amp=0.4 + 0.6 * t, murcha=murcha)
    if i in (6, 7):
        estrela(g, 12, CK_ALTURAS[i] + 1, 1 + (i == 6))
    if i == 13:   # assentou no alto: tranco de 1 px no pano (quique)
        put(g, 13, 4, BRANCO)
    return g


def _tremulando(i):
    """17-32: tremulando no alto."""
    g = vazio(14, 28)
    _mastro(g)
    _bandeira(g, 4, 8, 7, i + 3.0, VERDE_L, VERDE_L, VERDE, amp=1.0, ponta=True)
    return g
