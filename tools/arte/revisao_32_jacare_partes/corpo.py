"""Partes do jacare sem contorno nem detalhe: corpo, cauda, cristas, patas, cabeca e boca."""
from itertools import product

from pixelkit.canvas import Canvas
from revisao_32_jacare_partes.cores import BARRIGA, JV, PLACA
from revisao_32_jacare_partes.boca import MIOLO_ATE, miolo_da_boca
from revisao_32_jacare_partes.medidas import B, H, HX, PLAT_X0, PLAT_X1, PLAT_Y, PONTA, W
from revisao_32_jacare_partes.perfis import base_mandibula, perfil_corpo, topo_cabeca
from revisao_32_jacare_partes.pixels import coluna, poe

FIM_CAUDA = 29        # colunas ate aqui sao cauda (balancam); dali em diante, corpo
INICIO_CABECA = 56
# na cauda espinhos de 1 px a cada 3 colunas; no dorso calombos de 2 px a cada 4
COLUNAS_CRISTAS = list(range(5, 29, 3)) + list(range(33, 56, 4))
CRISTA_LASCADA = 36
PATAS_X0 = (31, 50)   # pata de tras e da frente


def corpo_base(p):
    """Desenha as partes (corpo, pata, cabeca, boca) sem contorno nem detalhe."""
    cv = Canvas(W, H)
    tops = _corpo_e_cauda(cv, p)
    _pescoco(cv, p, tops)
    _cristas(cv, p, tops)
    _patas(cv, p)
    for x in range(INICIO_CABECA, PONTA + 1):
        _coluna_da_cabeca(cv, p, x)
    return cv


def _corpo_e_cauda(cv, p):
    """Corpo e cauda (puxados para tras com corpo_dx); devolve o topo de cada coluna."""
    cauda = p.cauda or (lambda x: 0)
    tops = {}
    for x in range(2, 60):
        pr = perfil_corpo(x)
        if pr is None:
            continue
        t, b = pr
        dy = cauda(x) if x <= FIM_CAUDA else 0
        t += dy
        b += dy
        if x >= 30:
            t += p.corpo_dy + p.achata
        if p.dorso_plano and PLAT_X0 <= x <= PLAT_X1:
            t = PLAT_Y
        xx = x - p.corpo_dx
        coluna(cv, xx, t, b, "corpo")
        _faixa_da_barriga(cv, x, xx, b)
        tops[xx] = t
    return tops


def _faixa_da_barriga(cv, x, xx, b):
    """Faixa clara da barriga (3 linhas no corpo, 1 na cauda), antes das patas."""
    n = 3 if x >= 30 else (1 if x >= 14 else 0)
    for y in range(b - n, b):
        poe(cv, xx, y, PLACA if x % 3 == 0 and n > 1 else BARRIGA, "corpo")


def _pescoco(cv, p, tops):
    """Pescoco esticado ao puxar (preenche o vao entre o corpo recuado e a cabeca)."""
    for xx in range(INICIO_CABECA - p.corpo_dx, INICIO_CABECA):
        t = B - 12 + p.achata
        coluna(cv, xx, t, B - 1, "corpo")
        tops[xx] = t


def _cristas_quebradas(dano):
    quebradas = set()
    if dano >= 2:
        quebradas |= {40}
    if dano >= 4:
        quebradas |= {32, 48, 14}
    return quebradas


def _cristas(cv, p, tops):
    quebradas = _cristas_quebradas(p.dano)
    n = 0
    for x in COLUNAS_CRISTAS:
        xx = x - p.corpo_dx
        if xx not in tops:
            continue
        alt = 1 + (p.cristas(n) if p.cristas else 0)
        n += 1
        no_dorso = x > FIM_CAUDA
        if no_dorso and (p.cristas_deitadas or (p.dorso_plano and PLAT_X0 <= x <= PLAT_X1 + 1)):
            continue
        if x in quebradas:
            alt = 0
        larg = 2 if no_dorso else 1
        if no_dorso and p.dano >= 2 and x == CRISTA_LASCADA:
            larg = 1
        for k, a in product(range(larg), range(alt)):
            poe(cv, xx + k, tops[xx] - 1 - a, JV, "corpo")


def _patas(cv, p):
    for (x0, (dx, dy, w)) in zip(PATAS_X0, (p.pt, p.pf)):
        xx = x0 + dx - p.corpo_dx + (6 - w) // 2
        for x in range(xx, xx + w):
            coluna(cv, x, B - 3 + dy, B + 1 + dy, "pata")


def _coluna_da_cabeca(cv, p, x):
    tc = topo_cabeca(x) + p.cab_dy + p.achata - p.sobe(x)
    if x < HX:
        coluna(cv, x, tc, base_mandibula(x) + p.cab_dy, "cabeca")
        return
    fim_maxila = B - 7 + p.cab_dy - p.sobe(x)
    if x == PONTA:
        tc = min(tc, fim_maxila - 2)
    coluna(cv, x, tc, fim_maxila, "cabeca")
    ini_mand = B - 6 + p.cab_dy + p.desce(x)
    fim_mand = base_mandibula(x) + p.cab_dy + p.desce(x)
    coluna(cv, x, ini_mand, fim_mand, "cabeca")
    if x < 80:
        _barriga_da_mandibula(cv, x, ini_mand, fim_mand)
    if ini_mand - fim_maxila <= 1 or x >= PONTA:
        return
    if p.vao_desde is not None and x >= p.vao_desde:
        return  # preso: o tronco aparece no vao
    if x > MIOLO_ATE:
        coluna(cv, x, fim_maxila + 1, ini_mand - 1, "cabeca")  # frente do focinho fechada
        return
    miolo_da_boca(cv, x, fim_maxila + 1, ini_mand - 1)


def _barriga_da_mandibula(cv, x, ini_mand, fim_mand):
    for y in (fim_mand - 2, fim_mand - 1):
        if y > ini_mand:
            poe(cv, x, y, PLACA if x % 4 == 0 else BARRIGA, "cabeca")
