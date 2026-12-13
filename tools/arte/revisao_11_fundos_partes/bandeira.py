"""Estandarte da parede (camada de fundo): pano ondulando com o brasao do cenario um tom abaixo."""
import math
from itertools import product

from PIL import Image
from revisao_11_fundos_partes.cores import N, TAU, c
from revisao_11_fundos_partes.grade import V4, Grade

B_LUZ, B_PANO, B_SOMBRA = c("e43b44"), c("a22633"), c("733e39")
B_OURO = {c("fee761"): c("feae34"), c("feae34"): c("f77622"), c("f77622"): c("be4a2f")}
B_LINHA = c("3e2731")
TOPO_DO_PANO, FIM_DO_PANO = 4, 40
FAIXAS_DOURADAS = ((6, c("feae34")), (7, c("f77622")), (35, c("f77622")))


def _area_do_brasao():
    return product(range(15, 27), range(2, 14))


def brasao(caminho_estandarte):
    """Brasao do cenario/estandarte.png (quadro 0, linhas 16-25): {(dx, dy): cor clara} relativo
    ao canto do pano, mais a linha escura em volta (pixels a22633 que encostam no ouro)."""
    im = Image.open(caminho_estandarte).convert("RGBA")
    ouro = {}
    for y, x in _area_do_brasao():
        p = im.getpixel((x, y))
        if p[3] and p in B_OURO:
            ouro[(x, y)] = p
    linha = set()
    for y, x in _area_do_brasao():
        p = im.getpixel((x, y))
        if p[3] and p[:3] == (0xa2, 0x26, 0x33) and any(
                (x + dx, y + dy) in ouro for dx, dy in V4):
            linha.add((x, y))
    return ouro, linha


def _barra(g):
    haste = {(x, y) for x in range(0, 20) for y in range(0, 4)}
    for x, y in haste:
        g.put(x, y, c("b86f50") if y == 1 else c("733e39"))
    g.contorno_dentro(haste, B_LINHA)
    for x in (1, 18):  # ponteiras douradas
        g.put(x, 1, c("feae34"))
        g.put(x, 2, c("f77622"))


def _fora_do_pano(u, y):
    # ponta em V: o corte sobe no meio
    corte = y - 33
    if corte > 0 and abs(u + 0.5 - 8) < corte * 8 / 7.0:
        return True
    return y > FIM_DO_PANO and abs(u + 0.5 - 8) < 8


def _pano(p):
    """{(x, y) no quadro: (u, y, rel)}: cada linha do pano anda de lado (onda que desce)."""
    pano = {}
    for y in range(TOPO_DO_PANO, FIM_DO_PANO + 2):
        rel = (y - TOPO_DO_PANO) / float(FIM_DO_PANO - TOPO_DO_PANO)
        dx = int(round(1.2 * rel ** 1.5 * math.sin(p - 2.2 * rel)))
        pano.update({(2 + u + dx, y): (u, y, rel) for u in range(16) if not _fora_do_pano(u, y)})
    return pano


def _cor_do_pano(u, yy, rel, p):
    if yy == TOPO_DO_PANO:
        return B_SOMBRA  # sombra da barra no pano
    # uma dobra larga (periodo 12 px) que atravessa o pano devagar e fica mais funda embaixo
    dobra = math.sin(TAU * (u - 1) / 12.0 - p) * (0.35 + 0.65 * rel)
    if u <= 0:
        return B_LUZ
    if u >= 15:
        return B_SOMBRA
    if dobra > 0.55:
        return B_LUZ
    if dobra < -0.6:
        return B_SOMBRA
    return B_PANO


def _faixas_e_brasao(g, pano, brasao_do_estandarte):
    """Faixas douradas (como no estandarte, um tom abaixo) e o brasao, seguindo o pano."""
    desloc = {}
    for (x, y), (u, yy, rel) in pano.items():
        desloc[(u, yy)] = x
    for (yy, cor), u in product(FAIXAS_DOURADAS, range(1, 15)):
        if (u, yy) in desloc:
            g.put(desloc[(u, yy)], yy, cor)
    ouro, linha = brasao_do_estandarte
    # estandarte: pano em x 2..13 -> aqui o brasao fica centrado (u = x - 2 + 2)
    for (ex, ey), cor in list(ouro.items()) + [(q, B_LINHA) for q in linha]:
        u, yy = ex, ey - 16 + 15
        if (u, yy) in desloc:
            g.put(desloc[(u, yy)], yy, B_OURO.get(cor, cor) if cor != B_LINHA else B_LINHA)


def bandeira(f, brasao_do_estandarte):
    """Barra de madeira fixa no alto (y 0-3) e pano de 16 px (x 2-17, y 4-39) com ponta em V.
    Cada linha do pano anda de lado (onda que desce, mais forte embaixo) e as dobras (faixas de
    luz e sombra) andam pelo pano; a luz vem da esquerda (borda esquerda clara, direita escura).
    brasao_do_estandarte: o par (ouro, linha) de brasao()."""
    g = Grade(20, 44)
    _barra(g)
    p = TAU * f / N
    pano = _pano(p)
    for (x, y), (u, yy, rel) in pano.items():
        g.put(x, y, _cor_do_pano(u, yy, rel, p))
    _faixas_e_brasao(g, pano, brasao_do_estandarte)
    g.contorno_fora(B_LINHA, set(k for k in pano))
    return g
