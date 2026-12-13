"""A fazenda do comeco: celeiro vermelho e moinho de vento."""
import math

from pixelkit.canvas import Canvas
from pixelkit.contorno import contorna
from revisao_38_mapa_aventura_partes.medidas import ALTURA_MAPA, COR, LARGURA_MAPA

CELEIRO_X0, CELEIRO_Y0, CELEIRO_LARGURA, CELEIRO_ALTURA = 14, 112, 21, 14
MOINHO_CUBO = (56, 98)
MOINHO_BASE_Y = 124


def camada_da_fazenda() -> Canvas:
    camada = Canvas(LARGURA_MAPA, ALTURA_MAPA)
    _celeiro(camada)
    _moinho(camada)
    contorna(camada, COR["tinta"])
    return camada


def _celeiro(camada: Canvas) -> None:
    """Paredes vermelhas com tabuas, telhado de duas aguas e a porta com o X branco."""
    x0, y0, w, h = CELEIRO_X0, CELEIRO_Y0, CELEIRO_LARGURA, CELEIRO_ALTURA
    meio = x0 + w // 2
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            sombra = x >= x0 + w - 4
            tabua = (x - x0) % 3 == 0
            cor = "vermelho_escuro" if sombra or tabua else "vermelho"
            camada.set(x, y, COR[cor])
    telhado = [(x0 - 2, y0), (meio, y0 - 9), (x0 + w + 1, y0)]
    camada.fill(camada.mask_poly(telhado), COR["marrom"])
    camada.line(x0 - 1, y0 - 1, meio, y0 - 9, COR["terra_escura"])
    camada.fill(camada.mask_rect(meio - 2, y0 - 6, 4, 3), COR["papel"])
    _porta_do_celeiro(camada, meio - 4, y0 + h - 8)


def _porta_do_celeiro(camada: Canvas, x0: int, y0: int) -> None:
    camada.fill(camada.mask_rect(x0, y0, 9, 8), COR["vermelho_escuro"])
    for k in range(8):
        camada.set(x0 + k, y0 + k, COR["branco"])
        camada.set(x0 + 8 - k, y0 + k, COR["branco"])
    camada.line(x0, y0, x0 + 8, y0, COR["branco"])
    camada.line(x0, y0, x0, y0 + 7, COR["branco"])
    camada.line(x0 + 8, y0, x0 + 8, y0 + 7, COR["branco"])


def _moinho(camada: Canvas) -> None:
    """Torre de madeira afinando para cima e quatro pas em X."""
    cx, cy = MOINHO_CUBO
    for y in range(cy, MOINHO_BASE_Y):
        meia = 2 + (y - cy) * 3 // (MOINHO_BASE_Y - cy)
        for x in range(cx - meia, cx + meia + 1):
            cor = "terra_escura" if x > cx else "terra"
            camada.set(x, y, COR[cor])
    camada.fill(camada.mask_rect(cx - 1, MOINHO_BASE_Y - 5, 3, 5), COR["tinta"])
    for ang in (0.6, 0.6 + math.pi / 2, 0.6 + math.pi, 0.6 + 3 * math.pi / 2):
        _pa_do_moinho(camada, cx, cy, ang)
    camada.set(cx, cy, COR["ouro"])


def _pa_do_moinho(camada: Canvas, cx: int, cy: int, ang: float) -> None:
    dx, dy = math.cos(ang), math.sin(ang)
    for passo in range(2, 11):
        x, y = cx + dx * passo, cy + dy * passo
        camada.set(round(x), round(y), COR["marrom"])
        if passo > 3:
            camada.set(round(x - dy * 1.6), round(y + dx * 1.6), COR["papel"])
            camada.set(round(x - dy * 2.4), round(y + dx * 2.4), COR["papel_mancha"])
