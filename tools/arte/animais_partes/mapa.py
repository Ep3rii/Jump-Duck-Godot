"""Desenho a partir do mapa de caracteres: render (luz automatica e contorno de 1 px em volta
da silhueta) e as edicoes do mapa (remendos, respiracao, troca de caractere)."""
from itertools import product

from pixelkit.canvas import Canvas

VIZ4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def cor_rgba(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def _cor_com_luz(cor, x, y, cheio):
    """Material com rampa (claro, medio, escuro): luz de cima/esquerda, sombra embaixo/direita."""
    if not isinstance(cor, tuple):
        return cor
    claro, medio, escuro = cor
    if not cheio(x, y - 1):
        return claro
    if not cheio(x, y + 1) or not cheio(x + 1, y):
        return escuro
    if not cheio(x - 1, y):
        return claro
    return medio


def render(grade, cores, contorno, linhas=""):
    """grade: lista de strings ('.' = vazio). cores[ch] = '#rrggbb' fixo ou (claro, medio,
    escuro) com luz automatica. Caracteres em 'linhas' sao tracos de 1 px: desenhados por cima
    do contorno e sem contorno proprio. Devolve uma Canvas."""
    h, w = len(grade), len(grade[0])
    cv = Canvas(w, h)

    def cheio(x, y):
        return 0 <= x < w and 0 <= y < h and grade[y][x] != "." and grade[y][x] not in linhas

    celulas = list(product(range(h), range(w)))
    for y, x in celulas:
        ch = grade[y][x]
        if ch == "." or ch in linhas:
            continue
        cv.px[y][x] = cor_rgba(_cor_com_luz(cores[ch], x, y, cheio).lstrip("#"))
    cont = cor_rgba(contorno.lstrip("#"))
    for y, x in celulas:
        if not cheio(x, y) and any(cheio(x + dx, y + dy) for dx, dy in VIZ4):
            cv.px[y][x] = cont
    for y, x in celulas:
        ch = grade[y][x]
        if ch != "." and ch in linhas:
            cv.px[y][x] = cor_rgba(cores[ch].lstrip("#"))
    return cv


def _remenda_linha(g, x0, y, row):
    for dx, ch in enumerate(row):
        if ch != ",":
            g[y][x0 + dx] = ch


def remenda(grade, remendos):
    """remendos: [(x, y, [linhas])]; ',' mantem, '.' apaga, o resto troca."""
    g = [list(r) for r in grade]
    for x0, y0, rows in remendos:
        for dy, row in enumerate(rows):
            _remenda_linha(g, x0, y0 + dy, row)
    return ["".join(r) for r in g]


def respira(grade, y_pernas):
    """Tudo acima da linha y_pernas desce 1 px (as pernas ficam; a de cima some sob o corpo)."""
    g = [list(r) for r in grade]
    w = len(g[0])
    novo = [["."] * w] + [list(r) for r in g[:y_pernas]]
    for x in range(w):
        if novo[y_pernas][x] == ".":
            novo[y_pernas][x] = g[y_pernas][x]
    return ["".join(r) for r in novo[:y_pernas + 1]] + ["".join(r) for r in g[y_pernas + 1:]]


def troca(grade, de, para):
    return [r.replace(de, para) for r in grade]
