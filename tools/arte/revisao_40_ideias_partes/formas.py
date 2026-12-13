"""Formas numa grade de caracteres (1 px = 1 px do jogo): elipse, traco grosso e ponto. A grade
vira desenho pelo render() de animais_partes/mapa.py (luz de cima/esquerda automatica e contorno
de 1 px da familia em volta da silhueta), como os bichos da fazenda do lote 9."""
import itertools
import math

Grade = list[list[str]]


def nova(largura: int, altura: int) -> Grade:
    return [["."] * largura for _ in range(altura)]


def dentro(g: Grade, x: int, y: int) -> bool:
    return 0 <= y < len(g) and 0 <= x < len(g[0])


def ponto(g: Grade, x: float, y: float, ch: str, so_cheio: bool = False) -> None:
    """Pinta 1 px; so_cheio: so onde ja tem desenho (detalhe que nao muda a silhueta)."""
    xi, yi = int(math.floor(x)), int(math.floor(y))
    if not dentro(g, xi, yi) or (so_cheio and g[yi][xi] == "."):
        return
    g[yi][xi] = ch


def elipse(g: Grade, cx: float, cy: float, rx: float, ry: float, ch: str,
           so_cheio: bool = False) -> None:
    """Mesma regra de Canvas.mask_ellipse: o meio do pixel dentro da elipse."""
    ys = range(int(cy - ry) - 1, int(cy + ry) + 2)
    xs = range(int(cx - rx) - 1, int(cx + rx) + 2)
    for y, x in itertools.product(ys, xs):
        if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
            ponto(g, x, y, ch, so_cheio)


def traco(g: Grade, pontos: list[tuple[float, float, float]], ch: str) -> None:
    """Corpo de bicho comprido: discos de raio r em cada (x, y, r), ligados em passos curtos."""
    for (x0, y0, r0), (x1, y1, r1) in zip(pontos, pontos[1:]):
        passos = max(1, int(math.hypot(x1 - x0, y1 - y0) * 3))
        for k in range(passos + 1):
            t = k / passos
            r = r0 + (r1 - r0) * t
            elipse(g, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, ch)


def troca_onde(g: Grade, de: str, para: str, condicao) -> None:
    """Troca o caractere 'de' por 'para' nos pixels (x, y) em que condicao(x, y) e verdade."""
    pontos = [(x, y) for y, linha in enumerate(g) for x, ch in enumerate(linha) if ch == de]
    for x, y in pontos:
        if condicao(x, y):
            g[y][x] = para


def fecha(g: Grade) -> list[str]:
    return ["".join(linha) for linha in g]
