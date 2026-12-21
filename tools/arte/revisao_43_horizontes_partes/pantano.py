"""Horizonte do pantano (fase 4, arena do jacare): arvore oca e morta, aqueduto e penhascos."""
import math
from itertools import product

from pixelkit.canvas import Canvas
from revisao_43_horizontes_partes.formas import camada_vazia, pinta_galho, pinta_reflexos, sombreia_silhueta
from revisao_43_horizontes_partes.medidas import ALTURA, COR, LARGURA, ruido_fixo
from revisao_43_horizontes_partes.relevo import linha_de_crista, pinta_cordilheira, pinta_encosta

# penhascos de topo chato e paredes a pique (o miolo fica baixo para o marco aparecer)
PENHASCOS = [(0, 26), (34, 24), (42, 36), (70, 38), (78, 54), (96, 57), (104, 68), (150, 70), (190, 66),
             (300, 68), (338, 62), (346, 50), (384, 48), (392, 42), (436, 44), (444, 30), (480, 26)]
FENDAS = [(8, 0.05), (22, -0.04), (40, 0.12), (56, 0.0), (76, 0.15), (92, 0.1), (120, 0.3), (160, 0.2),
          (300, -0.2), (340, -0.1), (362, 0.05), (386, 0.1), (410, 0.0), (440, 0.08), (462, 0.0)]
CHAO = [(0, 80), (90, 84), (170, 79), (235, 76), (300, 80), (390, 84), (480, 80)]
# aqueduto: trechos em pe (x do primeiro pilar, vaos, px de tabuleiro sobrando em cada ponta)
PILAR_LARGURA, VAO = 7, 24
TRECHOS = [(112, 3, 6), (290, 1, 9)]
PILARES_SOLTOS = [(268, 56)]
TABULEIRO_Y, PE_DO_AQUEDUTO = 44, 88
AGUA_Y = 90
TRONCO_X = 233
# galhos e raizes: (pontos, raio na base, raio na ponta)
GALHOS = [([(228, 44), (218, 32), (204, 27), (192, 18)], 5.0, 1.0),
          ([(211, 29), (200, 34), (188, 34)], 2.2, 0.5),
          ([(236, 42), (244, 28), (242, 16), (249, 10)], 5.0, 0.8),
          ([(243, 26), (256, 22), (268, 25)], 2.8, 0.6), ([(256, 22), (264, 14)], 1.4, 0.5),
          ([(201, 25), (199, 14)], 1.4, 0.5), ([(230, 42), (229, 26), (222, 15)], 3.6, 0.6),
          ([(240, 52), (254, 44), (262, 34)], 2.6, 0.6), ([(224, 56), (211, 50), (205, 42)], 2.4, 0.6)]
RAIZES = [([(228, 74), (214, 80), (204, 90)], 5.0, 1.5), ([(238, 74), (252, 80), (264, 90)], 5.0, 1.5),
          ([(233, 74), (232, 90)], 7.0, 6.0)]
# musgo pendurado nos galhos: (x, y, comprimento)
MUSGOS = [(190, 34, 9), (194, 35, 5), (208, 28, 8), (257, 23, 10), (262, 24, 6), (247, 48, 7)]


def horizonte_do_pantano(com_marco: bool) -> Canvas:
    tela = camada_vazia()
    penhascos = linha_de_crista(PENHASCOS, 0.8, 61, suave=False)
    pinta_cordilheira(tela, penhascos, FENDAS, ("nevoa", "ardosia"), ("nevoa", "ardosia"), 0,
                      tremor=0.45)
    _pinta_estratos(tela, penhascos)
    if com_marco:
        _pinta_aqueduto(tela)
    pinta_encosta(tela, linha_de_crista(CHAO, 0.7, 9), "ardosia", "noite", "noite")
    if com_marco:
        _pinta_arvore_oca(tela)
    tela.fill(tela.mask_rect(0, AGUA_Y, LARGURA, ALTURA - AGUA_Y), COR["breu"])
    pinta_reflexos(tela, AGUA_Y, 14, 5, "noite", 6)
    return tela


def _pinta_estratos(tela: Canvas, penhascos: list[int]) -> None:
    """Camadas de rocha: degraus horizontais curtos que quebram as fendas dos penhascos."""
    for y, x in product(range(min(penhascos) + 5, CHAO[0][1], 4), range(LARGURA)):
        degrau = ruido_fixo(x // 9, y, 14) > 0.66 and x % 9 < 7
        if degrau and y > penhascos[x] + 3 and tela.get(x, y) == COR["nevoa"]:
            tela.set(x, y, COR["ardosia"])


def _pinta_aqueduto(tela: Canvas) -> None:
    camada = camada_vazia()
    for x0, vaos, sobra in TRECHOS:
        for x in range(x0 - sobra, x0 + vaos * (PILAR_LARGURA + VAO) + PILAR_LARGURA + sobra):
            _pinta_coluna_do_aqueduto(camada, x, x - x0, vaos)
    for x0, topo in PILARES_SOLTOS:
        for x in range(x0, x0 + PILAR_LARGURA):
            y0 = topo + int(ruido_fixo(x, 1, 5) * 5)
            camada.fill(camada.mask_rect(x, y0, 1, PE_DO_AQUEDUTO - y0), COR["gelo"])
    sombreia_silhueta(camada, "gelo", "nevoa", 1, 3)
    _pinta_juntas(camada)
    _pinta_hera(camada)
    tela.blit(camada, 0, 0)


def _pinta_coluna_do_aqueduto(camada: Canvas, x: int, dx: int, vaos: int) -> None:
    """Uma coluna de px do trecho (dx = distancia do primeiro pilar): tabuleiro e pilar ou arco."""
    passo = PILAR_LARGURA + VAO
    dentro = 0 <= dx < vaos * passo + PILAR_LARGURA
    fim = TABULEIRO_Y + 5 + int(ruido_fixo(x, 2) * 7)
    if dentro:
        no_arco = (dx % passo - PILAR_LARGURA - VAO / 2 + 0.5) / (VAO / 2)
        curva = 12 * (1 - math.sqrt(max(0.0, 1 - no_arco * no_arco)))
        fim = PE_DO_AQUEDUTO if dx % passo < PILAR_LARGURA else TABULEIRO_Y + 8 + round(curva)
    roido = not dentro or ruido_fixo(x // 9, 4, 7) > 0.5
    topo = TABULEIRO_Y + (int(ruido_fixo(x // 3, 3, 7) * 3.4) if roido else 0)
    camada.fill(camada.mask_rect(x, topo, 1, fim - topo), COR["gelo"])


def _pinta_juntas(camada: Canvas) -> None:
    """Cornija e fiadas de pedra."""
    for y, x in product(range(TABULEIRO_Y, PE_DO_AQUEDUTO), range(LARGURA)):
        junta = y == TABULEIRO_Y + 4 or (y % 5 == 0 and (x + y) % 7 < 3)
        if junta and camada.get(x, y) is not None:
            camada.set(x, y, COR["ardosia"])


def _pinta_hera(camada: Canvas) -> None:
    """Hera que desce do tabuleiro em alguns trechos."""
    for x in range(LARGURA):
        fio = int(ruido_fixo(x, 8, 3) ** 2 * 18) if ruido_fixo(x // 11, 9, 3) > 0.62 else 0
        na_pedra = [(x, y) for y in range(TABULEIRO_Y, TABULEIRO_Y + fio) if camada.get(x, y) is not None]
        camada.fill(na_pedra, COR["mata"])


def _pinta_arvore_oca(tela: Canvas) -> None:
    """Tronco gigante aberto no meio, topo partido e galhos secos com musgo pendurado."""
    camada = camada_vazia()
    pinta_galho(camada, [(TRONCO_X, 40), (TRONCO_X - 1, 58), (TRONCO_X, 80)], 10.0, 15.0, "breu")
    for pontos, raio0, raio1 in GALHOS + RAIZES:
        pinta_galho(camada, pontos, raio0, raio1, "breu")
    sombreia_silhueta(camada, "ardosia", "preto", 1, 2)
    _pinta_casca(camada)
    camada.fill(camada.mask_ellipse(TRONCO_X + 1, 63, 7, 13), COR["noite"])
    camada.fill(camada.mask_ellipse(TRONCO_X + 2, 64, 6, 12), COR["preto"])
    for x, y, comprimento in MUSGOS:
        camada.fill(camada.mask_rect(x, y, 1, comprimento), COR["mata"])
        camada.fill(camada.mask_rect(x + 1, y, 1, comprimento - 3), COR["mata"])
    tela.blit(camada, 0, 0)


def _pinta_casca(camada: Canvas) -> None:
    """Veios verticais da casca, so no miolo do tronco."""
    for x, y in product(range(TRONCO_X - 14, TRONCO_X + 14), range(38, AGUA_Y)):
        veio = ruido_fixo(x + (y // 9) % 2, y // 9, 12) > 0.74
        if veio and camada.get(x, y) == COR["breu"]:
            camada.set(x, y, COR["noite"])
