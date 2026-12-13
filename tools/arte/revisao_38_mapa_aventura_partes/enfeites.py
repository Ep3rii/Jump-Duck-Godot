"""Enfeites do mapa: poente atras do topo da torre, nuvens, morros, arvores e a rosa dos ventos."""
import math
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.contorno import contorna
from revisao_38_mapa_aventura_partes.medidas import ALTURA_MAPA, COR, LARGURA_MAPA
from revisao_38_mapa_aventura_partes.papel import limiar_bayer

# o topo da torre e o fim da aventura ao por do sol (decisao do dono): o ceu ali fica quente
SOL_CENTRO, SOL_RAIO = (303, 40), 8
FAIXAS_DO_POENTE = [(14, "amarelo"), (21, "ouro"), (29, "laranja"), (37, "rosa"), (45, "rosa_claro")]
MARGEM_DA_BEIRADA = 5
NUVENS = [(232, 18, 9, 3), (300, 66, 7, 2), (166, 26, 10, 3), (150, 62, 8, 2)]
MORROS = [(26, 70, 18), (54, 60, 22), (84, 74, 16), (112, 66, 20), (232, 78, 14)]
ARVORES = [(14, 104), (70, 112), (84, 114), (118, 110), (176, 106), (184, 103), (238, 104),
           (191, 100), (126, 108)]
MORRO_X_MIN = 12  # os morros nao passam da ponta esquerda do chao
ROSA_CENTRO, ROSA_RAIO = (196, 46), 11


def pinta_poente(folha: Canvas) -> None:
    """Faixas quentes em volta do sol (pontilhado entre faixas), so no papel."""
    cx, cy = SOL_CENTRO
    alcance = FAIXAS_DO_POENTE[-1][0]
    linhas = range(max(MARGEM_DA_BEIRADA, cy - alcance), cy + alcance)
    for y, x in product(linhas, range(cx - alcance, LARGURA_MAPA - MARGEM_DA_BEIRADA)):
        cor = _cor_do_poente(x, y, math.hypot(x + 0.5 - cx, (y + 0.5 - cy) * 1.15))
        if cor is not None:
            folha.set(x, y, cor)
    sol = folha.mask_ellipse(cx, cy, SOL_RAIO, SOL_RAIO)
    folha.fill([(x, y) for x, y in sol if x < LARGURA_MAPA - MARGEM_DA_BEIRADA], COR["branco"])


def _cor_do_poente(x: int, y: int, distancia: float):
    for raio, nome in FAIXAS_DO_POENTE:
        if distancia < raio - 2.5 * limiar_bayer(x, y):
            return COR[nome]
    return None


def camada_do_ceu() -> Canvas:
    """Nuvens e morros ao fundo, contornados com a tinta clara (ficam atras do chao)."""
    camada = Canvas(LARGURA_MAPA, ALTURA_MAPA)
    for cx, cy, rx, ry in NUVENS:
        camada.fill(camada.mask_ellipse(cx, cy, rx, ry), COR["rosa_claro"])
        camada.fill(camada.mask_ellipse(cx - 2, cy - 1, rx * 0.6, ry * 0.8), COR["branco"])
    contorna(camada, COR["papel_borda"])
    morros = Canvas(LARGURA_MAPA, ALTURA_MAPA)
    for cx, topo, meia in MORROS:
        _morro(morros, cx, topo, meia)
    contorna(morros, COR["tinta"])
    camada.blit(morros, 0, 0)
    return camada


def _morro(camada: Canvas, cx: int, topo: int, meia: int) -> None:
    """Montanha de pedra com a encosta da direita na sombra e neve no pico."""
    base = 118
    for y in range(topo, base):
        largura = (y - topo) * meia / (base - topo) * 1.6
        for x in range(max(MORRO_X_MIN, int(cx - largura)), int(cx + largura) + 1):
            neve = y < topo + 4 and abs(x - cx) <= (y - topo)
            sombra = x > cx + (y - topo) * 0.15
            cor = "branco" if neve else "pedra_media" if sombra else "pedra"
            camada.set(x, y, COR[cor])


def camada_das_arvores() -> Canvas:
    camada = Canvas(LARGURA_MAPA, ALTURA_MAPA)
    for x, y in ARVORES:
        camada.fill(camada.mask_rect(x, y - 3, 1, 4), COR["marrom"])
        copa = camada.mask_ellipse(x + 0.5, y - 6, 3.6, 3.6)
        camada.fill(copa, COR["grama_escura"])
        camada.fill(camada.mask_ellipse(x - 0.5, y - 7, 1.8, 1.6), COR["grama"])
    contorna(camada, COR["mato_fundo"])
    return camada


def camada_da_rosa_dos_ventos() -> Canvas:
    """Rosa dos ventos de mapa antigo: estrela de 4 pontas meio clara, meio escura."""
    camada = Canvas(LARGURA_MAPA, ALTURA_MAPA)
    cx, cy = ROSA_CENTRO
    for k in range(4):
        _ponta_da_rosa(camada, cx, cy, k * math.pi / 2, ROSA_RAIO, 3)
        _ponta_da_rosa(camada, cx, cy, k * math.pi / 2 + math.pi / 4, ROSA_RAIO * 0.55, 2)
    camada.fill(camada.mask_ellipse(cx + 0.5, cy + 0.5, 1.6, 1.6), COR["vermelho_escuro"])
    contorna(camada, COR["tinta"])
    return camada


def _ponta_da_rosa(camada: Canvas, cx: int, cy: int, ang: float, raio: float, meia: float) -> None:
    dx, dy = math.cos(ang), math.sin(ang)
    centro = (cx + 0.5, cy + 0.5)
    ponta = (centro[0] + dx * raio, centro[1] + dy * raio)
    lado_a = (centro[0] - dy * meia, centro[1] + dx * meia)
    lado_b = (centro[0] + dy * meia, centro[1] - dx * meia)
    clara = "papel" if raio > ROSA_RAIO * 0.7 else "papel_mancha"
    camada.fill(camada.mask_poly([centro, ponta, lado_a]), COR[clara])
    camada.fill(camada.mask_poly([centro, ponta, lado_b]), COR["tinta_clara"])
