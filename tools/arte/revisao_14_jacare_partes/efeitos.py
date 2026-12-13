"""Efeitos dos blocos novos: estrelas e POW do impacto, lagrimas, respingos, galo, lingua de
fora e suor."""
import math

from chefes_partes.desenho import estrela as estrela_com_contorno, remendo
from chefes_partes.jacare_cores import BOCA, BOCA_ESC, PINGO, PINGO_LUZ
from chefes_partes.jacare_dano import suor as gotas_de_suor
from revisao_05_chefes_partes.cores import JB, JH, JV_ESC, JW
from revisao_14_jacare_partes.medidas import (AMARELO, AZUL, AZUL_ESC, BRANCO, CIANO, H, OURO, PRETO,
                                              ROSA, ROSA_ESC)

BRACOS_RETOS = ((0, -1), (1, 0), (-1, 0), (0, 1))
BRACOS_DIAGONAIS = ((1, -1), (-1, -1), (1, 1), (-1, 1))


def vazio_dentro(cv, x, y):
    """Casa vazia DENTRO do quadro (fora dele nao conta como vazio aqui)."""
    return cv.inside(x, y) and cv.px[y][x] is None


def pinta(cv, pts, contorno, por_cima=False):
    """pts = {(x, y): cor}, so dentro do quadro (deixando 1 px de folga para o contorno)."""
    pts = {(x, y): c for (x, y), c in pts.items() if 1 <= x < JW - 1 and 1 <= y < JH - 1}
    if pts:
        remendo(cv, pts, contorno, por_cima=por_cima)


def estrela(cv, x, y):
    if 1 <= x < JW - 1 and 1 <= y < JH - 1:
        estrela_com_contorno(cv, x, y, contorno=PRETO)


def orbita(cv, cx, cy, rx, ry, angs):
    for an in angs:
        estrela(cv, cx + int(round(rx * math.cos(an))), cy + int(round(ry * math.sin(an))))


def pow_(cv, cx, cy, r):
    """Estrela do impacto (o "POW" do pisao): miolo branco, pontas amarelas/ouro em 8 direcoes
    com comprimento r, contorno 181425. So em casas vazias."""
    pts = {(cx, cy): BRANCO}
    for dx, dy in BRACOS_RETOS:
        pts[(cx + dx, cy + dy)] = BRANCO if r <= 2 else AMARELO
        for t in range(2, r + 1):
            pts[(cx + dx * t, cy + dy * t)] = AMARELO if t < r else OURO
    for dx, dy in BRACOS_DIAGONAIS:
        for t in range(1, max(1, r - 1)):
            pts[(cx + dx * t, cy + dy * t)] = AMARELO if t < r - 2 else OURO
    pinta(cv, pts, PRETO)


def gota(cv, x, y, cai=False):
    """Lagrima/gota de 2x2 (ou 1x2 caindo) com brilho branco e contorno 124e89."""
    if cai:
        pts = {(x, y): BRANCO, (x, y + 1): CIANO}
    else:
        pts = {(x, y): BRANCO, (x + 1, y): CIANO, (x, y + 1): CIANO, (x + 1, y + 1): AZUL}
    pinta(cv, pts, AZUL_ESC)


def pingo(cv, x, y):
    """Respingo solto sem contorno (como os pingos do nado e do salto): branco em cima, ciano."""
    if vazio_dentro(cv, x, y) and vazio_dentro(cv, x, y + 1) and 0 <= y < JH - 1:
        cv.set(x, y, PINGO_LUZ)
        cv.set(x, y + 1, PINGO)


def _contorna_por_fora(cv, pts, cor, lados, so_no_vazio):
    """Contorno nas casas vizinhas (dos 'lados') que nao sao do desenho."""
    volta = [(px + ex, py + ey) for (px, py) in list(pts) for ex, ey in lados]
    for nx, ny in volta:
        if (nx, ny) in pts:
            continue
        if (so_no_vazio and vazio_dentro(cv, nx, ny)) or (not so_no_vazio and cv.inside(nx, ny)):
            cv.px[ny][nx] = cor


def galo(cv, x, base, alto):
    """Galo rosa crescendo no alto da cabeca (alto 1..3 linhas), com brilho e contorno a22633."""
    if alto <= 0:
        return
    pts = {}
    larg = (2, 4, 4)[min(alto, 3) - 1]
    x0 = x - larg // 2
    for k in range(alto):
        w = larg if k else max(2, larg - 2)
        for xx in range(x0 + (larg - w) // 2, x0 + (larg - w) // 2 + w):
            pts[(xx, base - alto + k)] = ROSA
    if alto >= 2:
        pts[(x0 + (larg - 2) // 2, base - alto)] = BRANCO
    for (px, py), c in pts.items():
        cv.set(px, py, c)
    _contorna_por_fora(cv, pts, ROSA_ESC, ((1, 0), (-1, 0), (0, -1)), False)


def _linha_da_boca(cv, bx):
    for y in range(JB - 12, JB):
        if cv.px[y][bx] == JV_ESC and cv.px[y + 1][bx] not in (None, JV_ESC):
            return y
    return JB - 8


def lingua_lado(cv, comp, balanco):
    """Lingua pendurada para fora do canto da boca (desmaio): sai da linha da boca na frente e
    pende 'comp' px, com a ponta indo 'balanco' px para o lado."""
    bx = JW - 7
    linha = _linha_da_boca(cv, bx)
    pts = {}
    for t in range(comp):
        dx = int(round(balanco * t / max(1, comp - 1)))
        pts[(bx + dx, linha + 1 + t)] = BOCA
        pts[(bx + 1 + dx, linha + 1 + t)] = BOCA if t < comp - 1 else BOCA_ESC
    for (x, y), c in pts.items():
        if cv.inside(x, y):
            cv.px[y][x] = c
    _contorna_por_fora(cv, pts, BOCA_ESC, ((1, 0), (-1, 0), (0, 1)), True)


def suor(cv, dano, i):
    if dano >= 4:
        gotas_de_suor(cv, H, i)
