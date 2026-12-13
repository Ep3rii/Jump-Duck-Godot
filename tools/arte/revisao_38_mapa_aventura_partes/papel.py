"""Folha de pergaminho do mapa: fundo claro com fibras, bordas tostadas e moldura de 1 px."""
import math

from pixelkit.canvas import BAYER4, Canvas
from revisao_38_mapa_aventura_partes.medidas import ALTURA_MAPA, COR, LARGURA_MAPA

LARGURA_TOSTADO = 7  # faixa da beirada que escurece como papel velho


def limiar_bayer(x: int, y: int) -> float:
    """Limiar 0..1 da matriz Bayer 4x4 (pontilhado ordenado das transicoes de cor)."""
    return (BAYER4[y % 4][x % 4] + 0.5) / 16.0


def ruido_fixo(x: int, y: int, semente: int = 0) -> float:
    """Ruido 0..1 repetivel (sem random): a previa e o PNG saem iguais toda vez."""
    v = math.sin(x * 12.9898 + y * 78.233 + semente * 37.719) * 43758.5453
    return v - math.floor(v)


def folha_de_pergaminho() -> Canvas:
    """Canvas 320x180 opaco com o papel pronto (fibras, beirada tostada e moldura)."""
    folha = Canvas(LARGURA_MAPA, ALTURA_MAPA)
    for y in range(ALTURA_MAPA):
        for x in range(LARGURA_MAPA):
            folha.set(x, y, _cor_do_papel(x, y))
    _moldura(folha)
    return folha


def _cor_do_papel(x: int, y: int):
    """Cor do papel no ponto: escurece perto da beirada (pontilhado) e tem fibras soltas."""
    dist = min(x, y, LARGURA_MAPA - 1 - x, ALTURA_MAPA - 1 - y)
    # a beirada ondula um pouco para nao parecer regua
    dist += 2.0 * ruido_fixo(x // 3, y // 3, 5) - 1.0
    tostado = max(0.0, 1.0 - dist / LARGURA_TOSTADO)
    limiar = limiar_bayer(x, y)
    if tostado > 0.72 + 0.25 * limiar:
        return COR["papel_borda"]
    if tostado > 0.25 + 0.5 * limiar:
        return COR["papel_mancha"]
    if ruido_fixo(x, y, 1) > 0.985 or _mancha_de_cha(x, y):
        return COR["papel_mancha"]
    return COR["papel"]


def _mancha_de_cha(x: int, y: int) -> bool:
    """Duas manchas velhas no papel (nos espacos vazios, longe dos marcos)."""
    for cx, cy, raio in ((178, 74, 9), (30, 58, 7)):
        d = math.hypot(x - cx, (y - cy) * 1.3)
        if raio - 1.0 <= d <= raio and ruido_fixo(x, y, 3) > 0.35:
            return True
    return False


def _moldura(folha: Canvas) -> None:
    """Moldura de 1 px na cor de contorno da UI, com um fio queimado por dentro."""
    for x in range(LARGURA_MAPA):
        folha.set(x, 0, COR["moldura"])
        folha.set(x, ALTURA_MAPA - 1, COR["moldura"])
        folha.set(x, 1, COR["papel_queimado"])
        folha.set(x, ALTURA_MAPA - 2, COR["papel_queimado"])
    for y in range(ALTURA_MAPA):
        folha.set(0, y, COR["moldura"])
        folha.set(LARGURA_MAPA - 1, y, COR["moldura"])
    for y in range(1, ALTURA_MAPA - 1):
        folha.set(1, y, COR["papel_queimado"])
        folha.set(LARGURA_MAPA - 2, y, COR["papel_queimado"])


def cola_camada(folha: Canvas, camada: Canvas) -> None:
    """Pinta por cima da folha todo pixel nao vazio da camada (mesmo tamanho)."""
    folha.blit(camada, 0, 0)
