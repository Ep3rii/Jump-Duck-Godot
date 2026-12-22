"""Formas pequenas dos marcos: luz e sombra numa silhueta, desenho em letras e galhos grossos."""
import math
from itertools import product

from pixelkit.canvas import Canvas
from revisao_43_horizontes_partes.medidas import ALTURA, COR, LARGURA, ruido_fixo


def camada_vazia() -> Canvas:
    return Canvas(LARGURA, ALTURA)


def sombreia_silhueta(camada: Canvas, luz: str, sombra: str, largura_luz: int, largura_sombra: int) -> None:
    """Clareia a beirada esquerda e escurece a direita de tudo o que esta pintado na camada."""
    pintados = [(x, y) for y, x in product(range(camada.h), range(camada.w)) if camada.px[y][x]]
    claros = [(x, y) for x, y in pintados if camada.get(x - largura_luz, y) is None]
    escuros = [(x, y) for x, y in pintados if camada.get(x + largura_sombra, y) is None]
    camada.fill(escuros, COR[sombra])
    camada.fill(claros, COR[luz])


def pinta_letras(tela: Canvas, x0: int, y0: int, linhas: list[str], cores: dict[str, str]) -> None:
    """Desenho em letras: cada letra e uma cor; ponto = transparente."""
    for dy, linha in enumerate(linhas):
        pintadas = [(dx, letra) for dx, letra in enumerate(linha) if letra != "."]
        for dx, letra in pintadas:
            tela.set(x0 + dx, y0 + dy, COR[cores[letra]])


def pinta_reflexos(tela: Canvas, y0: int, passo: int, comprimento: int, cor: str, semente: int) -> None:
    """Tracos horizontais soltos na agua parada, de y0 ate a base da peca; o que passa
    da beirada continua do outro lado."""
    for y, x in product(range(y0, ALTURA), range(0, LARGURA, passo)):
        if ruido_fixo(x, y, semente) > 0.81:
            inicio = x + y % 6
            tela.fill([(px % LARGURA, y) for px in range(inicio, inicio + comprimento + (x + y) % 8)], COR[cor])


def pinta_galho(tela: Canvas, pontos: list[tuple[float, float]], raio0: float, raio1: float, cor: str) -> None:
    """Galho que afina de raio0 a raio1 ao longo dos pontos."""
    trechos = list(zip(pontos, pontos[1:]))
    for i, ((xa, ya), (xb, yb)) in enumerate(trechos):
        passos = max(1, int(math.hypot(xb - xa, yb - ya) * 2))
        for p in range(passos + 1):
            t = p / passos
            raio = raio0 + (raio1 - raio0) * (i + t) / len(trechos)
            _pinta_disco(tela, xa + (xb - xa) * t, ya + (yb - ya) * t, raio, cor)


def _pinta_disco(tela: Canvas, cx: float, cy: float, raio: float, cor: str) -> None:
    if raio < 0.8:
        tela.set(round(cx), round(cy), COR[cor])
        return
    tela.fill(tela.mask_ellipse(cx + 0.5, cy + 0.5, raio, raio), COR[cor])
