"""Quadro como lista de linhas e formas como MASCARA (set de (x, y)) pintadas com a rampa do
material: luz na borda de cima/esquerda, sombra na de baixo/direita, contorno de 1 px por fora."""
from itertools import product

from torre_rei_partes.cores import BRANCO, ESC, OURO

N = 16  # quadros por animacao (a exigencia e 15 ou mais)
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def vazio(w, h):
    return [[None] * w for _ in range(h)]


def dentro(qd, x, y):
    return 0 <= y < len(qd) and 0 <= x < len(qd[0])


def pinta(qd, pts, cor):
    for x, y in pts:
        if dentro(qd, x, y):
            qd[y][x] = cor


def borda_fora(mask, sem_baixo=False):
    """Anel de 1 px (4-vizinhanca) em volta da mascara."""
    fundo = max(y for _, y in mask) if mask else 0
    b = set()
    for (x, y), (dx, dy) in product(mask, V4):
        p = (x + dx, y + dy)
        if p not in mask and not (sem_baixo and dy == 1 and y == fundo):
            b.add(p)
    return b


def relevo(qd, mask, rampa, todo=None):
    """Pinta a mascara com a rampa (luz, meio, sombra): luz onde o vizinho de cima/esquerda esta
    fora da mascara, sombra onde o de baixo/direita esta fora. 'todo' = mascara de referencia
    (por padrao a propria)."""
    ref = mask if todo is None else todo
    L, M, S = rampa
    for x, y in mask:
        if (x - 1, y) not in ref or (x, y - 1) not in ref:
            cor = L
        elif (x + 1, y) not in ref or (x, y + 1) not in ref:
            cor = S
        else:
            cor = M
        if dentro(qd, x, y):
            qd[y][x] = cor


def camada(qd, mask, rampa, contorno=ESC, sem_baixo=False):
    if contorno is not None:
        pinta(qd, borda_fora(mask, sem_baixo), contorno)
    relevo(qd, mask, rampa)


def mapa(linhas, x0, y0, letra=None):
    """Mapa de caracteres -> {(x, y): letra} (sem '.')."""
    return {(x0 + lx, y0 + ly): ch
            for ly, row in enumerate(linhas) for lx, ch in enumerate(row)
            if ch != "." and (letra is None or ch in letra)}


def espelha_meio(meias):
    """Linhas simetricas de largura par a partir da metade esquerda."""
    return [m + m[::-1] for m in meias]


def brilho_estrela(qd, x, y, grande=False):
    """Estrelinha de brilho (cruz de 5 px; a grande tem bracos de 2 e miolo amarelo)."""
    pts = [(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
    pinta(qd, pts, BRANCO)
    if grande:
        pinta(qd, [(x - 2, y), (x + 2, y), (x, y - 2), (x, y + 2)], OURO[0])
