"""Torre do Rei Gaviao: cinco andares de pedra (corredor, trono, escadaria, vento, poco) e o
terraco com ameias e bandeira no topo, contornada na cor da pedra (familia 'pedra')."""
from pixelkit.canvas import Canvas
from pixelkit.contorno import contorna
from revisao_38_mapa_aventura_partes.medidas import (ALTURA_ANDAR, ALTURA_MAPA, CHAO_Y, COR,
                                                     LARGURA_MAPA, PONTOS_FASES, TORRE_PISO_TERRACO,
                                                     TORRE_TOPO_AMEIAS, TORRE_X0, TORRE_X1)

LARGURA_SOMBRA = 9           # a luz do poente vem da esquerda: a direita da torre e escura
ALTURA_FIADA, LARGURA_PEDRA = 4, 8
LARGURA_JANELA, ALTURA_JANELA = 6, 9
ANDARES_ACESOS = (1, 3)      # janelas com tocha (contando de baixo: corredor = 0, sem janela)
ANDAR_DO_VENTO = 3
MASTRO_X, MASTRO_TOPO = 286, 6


def camada_da_torre() -> Canvas:
    camada = Canvas(LARGURA_MAPA, ALTURA_MAPA)
    _corpo(camada)
    _cornijas(camada)
    for andar in range(5):
        _janela_do_andar(camada, andar)
    _porta(camada)
    _terraco(camada)
    contorna(camada, COR["moldura"])
    _vento_saindo(camada)
    return camada


def _cor_da_pedra(x: int, y: int):
    fiada = (y - TORRE_PISO_TERRACO) // ALTURA_FIADA
    junta_v = (x - TORRE_X0 + (fiada % 2) * (LARGURA_PEDRA // 2)) % LARGURA_PEDRA == 0
    if (y - TORRE_PISO_TERRACO) % ALTURA_FIADA == 0 or junta_v:
        return COR["pedra_escura"]
    if x >= TORRE_X1 - LARGURA_SOMBRA:
        return COR["pedra_escura"] if (x + y) % 2 else COR["pedra_media"]
    if x <= TORRE_X0 + 1:
        return COR["pedra"]
    return COR["pedra_media"]


def _corpo(camada: Canvas) -> None:
    for y in range(TORRE_PISO_TERRACO, CHAO_Y):
        for x in range(TORRE_X0, TORRE_X1):
            camada.set(x, y, _cor_da_pedra(x, y))


def _cornijas(camada: Canvas) -> None:
    """Uma cornija saliente entre andares (o piso de cada fase)."""
    for k in range(1, 6):
        y = TORRE_PISO_TERRACO + k * ALTURA_ANDAR
        camada.line(TORRE_X0 - 1, y, TORRE_X1, y, COR["pedra_clara"])
        camada.line(TORRE_X0 - 1, y + 1, TORRE_X1, y + 1, COR["pedra_escura"])


def _janela_do_andar(camada: Canvas, andar: int) -> None:
    """Janela em arco do lado oposto ao marco da fase (o marco fica livre por cima)."""
    marco_x, marco_y = PONTOS_FASES[4 + andar]
    if andar == 0:
        return  # o corredor tem a porta
    x0 = TORRE_X0 + 27 if marco_x < (TORRE_X0 + TORRE_X1) // 2 else TORRE_X0 + 8
    y0 = marco_y - ALTURA_JANELA // 2
    acesa = andar in ANDARES_ACESOS
    for y in range(y0, y0 + ALTURA_JANELA):
        for x in range(x0, x0 + LARGURA_JANELA):
            if y == y0 and x in (x0, x0 + LARGURA_JANELA - 1):
                continue  # canto do arco
            camada.set(x, y, _cor_da_janela(acesa, y - y0))
    camada.line(x0 - 1, y0 + ALTURA_JANELA, x0 + LARGURA_JANELA, y0 + ALTURA_JANELA, COR["pedra_clara"])


def _cor_da_janela(acesa: bool, linha: int):
    if not acesa:
        return COR["pedra_funda"]
    return COR["amarelo"] if linha < 3 else COR["ouro"] if linha < 6 else COR["laranja"]


def _porta(camada: Canvas) -> None:
    """Portao de madeira do corredor do rei, no pe da torre."""
    x0, y0 = TORRE_X0 + 26, CHAO_Y - 13
    for y in range(y0, CHAO_Y):
        for x in range(x0, x0 + 10):
            if y == y0 and x in (x0, x0 + 9):
                continue  # canto do arco
            cor = "tinta" if (x - x0) % 3 == 0 else "marrom"
            camada.set(x, y, COR[cor])
    camada.line(x0, y0 + 5, x0 + 9, y0 + 5, COR["pedra_escura"])
    camada.set(x0 + 7, y0 + 8, COR["ouro"])


def _terraco(camada: Canvas) -> None:
    """Muro do terraco mais largo, ameias e o mastro com a bandeira do rei."""
    x0, x1 = TORRE_X0 - 2, TORRE_X1 + 2
    for y in range(TORRE_TOPO_AMEIAS + 6, TORRE_PISO_TERRACO):
        for x in range(x0, x1):
            camada.set(x, y, COR["pedra_media"] if x < x1 - LARGURA_SOMBRA else COR["pedra_escura"])
    camada.line(x0, TORRE_TOPO_AMEIAS + 6, x1 - 1, TORRE_TOPO_AMEIAS + 6, COR["pedra_clara"])
    for xa in range(x0, x1, 8):
        camada.fill(camada.mask_rect(xa, TORRE_TOPO_AMEIAS, 5, 6), COR["pedra_media"])
        camada.line(xa, TORRE_TOPO_AMEIAS, xa + 4, TORRE_TOPO_AMEIAS, COR["pedra_clara"])
    camada.line(MASTRO_X, MASTRO_TOPO, MASTRO_X, TORRE_TOPO_AMEIAS - 1, COR["marrom"])
    bandeira = [(MASTRO_X + 1, MASTRO_TOPO), (MASTRO_X + 12, MASTRO_TOPO + 3), (MASTRO_X + 1, MASTRO_TOPO + 7)]
    camada.fill(camada.mask_poly(bandeira), COR["vermelho_vivo"])
    camada.line(MASTRO_X + 1, MASTRO_TOPO + 6, MASTRO_X + 9, MASTRO_TOPO + 4, COR["vermelho_escuro"])
    camada.set(MASTRO_X + 4, MASTRO_TOPO + 3, COR["ouro"])


def _vento_saindo(camada: Canvas) -> None:
    """Rajadas brancas saindo pelo lado da janela do andar do vento (sem contorno: e ar)."""
    _, marco_y = PONTOS_FASES[4 + ANDAR_DO_VENTO]
    for oy, comprimento in ((-3, 8), (0, 12), (3, 7)):
        y = marco_y + oy
        camada.line(TORRE_X0 - 3, y, TORRE_X0 - 2 - comprimento, y, COR["branco"])
        camada.set(TORRE_X0 - 3 - comprimento, y - 1, COR["branco"])
