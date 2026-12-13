"""Chao do mapa: faixa de terra da fazenda ate a torre, campos plantados, estrada e riacho."""
import math
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.contorno import contorna
from revisao_38_mapa_aventura_partes.medidas import ALTURA_MAPA, CHAO_Y, COR, LARGURA_MAPA
from revisao_38_mapa_aventura_partes.papel import limiar_bayer, ruido_fixo
from revisao_38_mapa_aventura_partes.trilha import curva_da_trilha

# (x, altura do topo do chao): fazenda, caminho, brejo, lago do jacare e pe da torre
PERFIL_DO_CHAO = [(10, 112), (30, 106), (60, 112), (90, 118), (120, 114), (140, 108),
                  (170, 110), (190, 102), (220, 100), (238, 112), (250, 132), (290, 132),
                  (310, 136)]
CHAO_X0, CHAO_X1 = 10, 309
# campos plantados (x0, y0, largura, altura, cor da leira, cor do sulco)
CAMPOS = [(62, 120, 22, 9, "trigo", "trigo_sombra"), (98, 124, 18, 8, "grama_escura", "mato")]
RIACHO = [(100, 114), (108, 118), (116, 116), (124, 119), (132, 119)]


def topo_do_chao(x: float) -> float:
    """Altura do topo do chao em x (interpola o perfil e ondula 1 px)."""
    for (xa, ya), (xb, yb) in zip(PERFIL_DO_CHAO, PERFIL_DO_CHAO[1:]):
        if xa <= x <= xb:
            t = (x - xa) / (xb - xa)
            t = 0.5 - 0.5 * math.cos(math.pi * t)
            return ya + (yb - ya) * t + math.sin(x * 0.45) * 0.8
    return PERFIL_DO_CHAO[-1][1]


def camada_do_chao() -> Canvas:
    """Grama com sombra para baixo, contornada com a tinta do mapa."""
    camada = Canvas(LARGURA_MAPA, ALTURA_MAPA)
    for x in range(CHAO_X0, CHAO_X1 + 1):
        topo = int(round(topo_do_chao(x)))
        for y in range(topo, CHAO_Y):
            camada.set(x, y, _cor_da_grama(x, y, topo))
    contorna(camada, COR["tinta"])
    return camada


def _cor_da_grama(x: int, y: int, topo: int):
    profundidade = (y - topo) / 30.0
    if profundidade > 0.35 + 0.5 * limiar_bayer(x, y):
        return COR["grama_escura"]
    if ruido_fixo(x, y, 7) > 0.93:
        return COR["grama_escura"]
    return COR["grama"]


def pinta_campos(camada: Canvas) -> None:
    """Leiras listradas com cerca de tinta clara (desenho de mapa)."""
    for campo in CAMPOS:
        _pinta_campo(camada, *campo)


def _pinta_campo(camada: Canvas, x0: int, y0: int, largura: int, altura: int, leira: str, sulco: str) -> None:
    for y, x in product(range(y0, y0 + altura), range(x0, x0 + largura)):
        borda = x in (x0, x0 + largura - 1) or y in (y0, y0 + altura - 1)
        cor = COR["tinta_clara"] if borda else COR[leira if (y - y0) % 2 else sulco]
        camada.set(x + (y0 + altura - y) // 3, y, cor)


def pinta_estrada(camada: Canvas) -> None:
    """Estrada de terra da fazenda ao brejo, por baixo da trilha pontilhada."""
    trechos = curva_da_trilha()[:2]
    pontos = [p for trecho in trechos for p in trecho]
    for raio, cor in ((2.6, "terra_escura"), (1.6, "terra")):
        for px, py in pontos[::3]:
            _disco(camada, px, py + 1, raio, COR[cor])


def pinta_riacho(camada: Canvas) -> None:
    """Riacho que desce dos morros ate o brejo (so por cima da grama, nunca no papel)."""
    agua = Canvas(camada.w, camada.h)
    for (xa, ya), (xb, yb) in zip(RIACHO, RIACHO[1:]):
        agua.line(xa, ya, xb, yb, COR["agua"])
        agua.line(xa, ya + 1, xb, yb + 1, COR["agua"])
        agua.line(xa + 1, ya, xb + 1, yb, COR["agua_brilho"])
    grama = (COR["grama"], COR["grama_escura"])
    for y, x in product(range(camada.h), range(camada.w)):
        if agua.px[y][x] is not None and camada.get(x, y) in grama:
            camada.set(x, y, agua.px[y][x])


def _disco(camada: Canvas, cx: float, cy: float, raio: float, cor) -> None:
    linhas = range(int(cy - raio) - 1, int(cy + raio) + 2)
    for y, x in product(linhas, range(int(cx - raio) - 1, int(cx + raio) + 2)):
        if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= raio:
            camada.set(x, y, cor)
