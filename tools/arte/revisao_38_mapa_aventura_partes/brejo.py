"""O brejo (mato escuro, pocas turvas e taboas) e o lago do jacare gigante."""
import math
from itertools import product

from pixelkit.canvas import Canvas
from revisao_38_mapa_aventura_partes.medidas import COR
from revisao_38_mapa_aventura_partes.papel import limiar_bayer

BREJO_CENTRO, BREJO_RAIOS = (150, 124), (32, 17)
POCAS = [(134, 118, 8, 3), (163, 131, 9, 3), (156, 114, 5, 2), (128, 136, 6, 2)]
TABOAS = [(124, 118), (127, 116), (141, 115), (144, 117), (170, 125), (173, 123), (152, 134),
          (168, 135), (136, 132)]
LAGO_CENTRO, LAGO_RAIOS = (206, 115), (27, 11)
JACARE_OLHOS = [(217, 110), (223, 110)]


def _dentro_elipse(x: int, y: int, centro, raios) -> float:
    return ((x + 0.5 - centro[0]) / raios[0]) ** 2 + ((y + 0.5 - centro[1]) / raios[1]) ** 2


def escurece_brejo(camada: Canvas) -> None:
    """O chao do brejo fica de mato escuro, mais fechado no meio (pontilhado nas bordas)."""
    cx, cy = BREJO_CENTRO
    rx, ry = BREJO_RAIOS
    for y, x in product(range(cy - ry, cy + ry + 1), range(cx - rx, cx + rx + 1)):
        d = _dentro_elipse(x, y, BREJO_CENTRO, BREJO_RAIOS)
        if camada.get(x, y) not in (COR["grama"], COR["grama_escura"]) or d > 1.0:
            continue
        fechado = d < 0.45 + 0.4 * limiar_bayer(x, y)
        camada.set(x, y, COR["mato"] if fechado else COR["grama_escura"])


def pinta_pocas(camada: Canvas) -> None:
    """Pocas de agua turva com beira escura e um reflexo."""
    for cx, cy, rx, ry in POCAS:
        _elipse_com_beira(camada, (cx, cy), (rx, ry), 0.55, COR["mato"])
        camada.line(cx - rx // 2, cy - 1, cx, cy - 1, COR["grama_escura"])


def _elipse_com_beira(camada: Canvas, centro, raios, inicio_da_beira: float, cor_do_miolo) -> None:
    """Elipse de miolo colorido com beira de mato escuro (a partir de inicio_da_beira)."""
    cx, cy = centro
    rx, ry = raios
    for y, x in product(range(cy - ry - 1, cy + ry + 2), range(cx - rx - 1, cx + rx + 2)):
        d = _dentro_elipse(x, y, centro, raios)
        if d <= 1.0:
            camada.set(x, y, COR["mato_fundo"] if d > inicio_da_beira else cor_do_miolo)


def pinta_taboas(camada: Canvas) -> None:
    """Taboas: haste fina, espiga marrom e uma folha torta."""
    for x, y in TABOAS:
        camada.line(x, y, x, y - 6, COR["grama_escura"])
        camada.set(x, y - 7, COR["tinta_clara"])
        camada.set(x, y - 6, COR["tinta_clara"])
        camada.set(x, y - 5, COR["tinta_clara"])
        camada.set(x + 1, y - 6, COR["tinta"])
        camada.set(x, y - 8, COR["grama_escura"])
        camada.set(x - 1, y - 2, COR["grama"])
        camada.set(x - 2, y - 3, COR["grama"])


def pinta_lago(camada: Canvas) -> None:
    """Lago azul-escuro com margem de mato, ondinhas e o jacare espiando."""
    cx, cy = LAGO_CENTRO
    rx, ry = LAGO_RAIOS
    _elipse_com_beira(camada, LAGO_CENTRO, LAGO_RAIOS, 0.82, COR["agua"])
    for ox, oy, comprimento in ((-18, -4, 5), (-8, 5, 6), (6, -6, 4), (12, 6, 5), (-20, 3, 3)):
        camada.line(cx + ox, cy + oy, cx + ox + comprimento, cy + oy, COR["agua_brilho"])
    _jacare_espiando(camada)


def _jacare_espiando(camada: Canvas) -> None:
    """So o focinho comprido, as costas serrilhadas e os dois olhos amarelos fora da agua."""
    camada.fill(camada.mask_rect(212, 111, 20, 3), COR["mato_fundo"])
    camada.line(213, 111, 230, 111, COR["grama"])
    camada.line(213, 112, 230, 112, COR["grama_escura"])
    for x in range(214, 229, 3):
        camada.set(x, 110, COR["grama_escura"])
        camada.set(x, 109, COR["mato_fundo"])
    for ox, oy in JACARE_OLHOS:
        camada.fill(camada.mask_rect(ox - 1, oy - 2, 4, 3), COR["mato_fundo"])
        camada.set(ox, oy - 1, COR["amarelo"])
        camada.set(ox + 1, oy - 1, COR["tinta"])
    camada.set(232, 112, COR["mato_fundo"])
    camada.line(211, 114, 232, 114, COR["agua_brilho"])
    _ondas_em_volta(camada)


def _ondas_em_volta(camada: Canvas) -> None:
    for k in range(6):
        ang = math.pi * (0.15 + 0.14 * k)
        camada.set(int(222 + 12 * math.cos(ang)), int(113 + 3 * math.sin(ang)) + 1, COR["espuma"])
