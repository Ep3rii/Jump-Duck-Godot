"""Horizonte do brejo (fase 3): casa de palafita torta, ponte de tabuas e copas caidas na bruma."""
import math

from pixelkit.canvas import Canvas
from revisao_43_horizontes_partes.formas import camada_vazia, pinta_reflexos
from revisao_43_horizontes_partes.medidas import ALTURA, COR, LARGURA
from revisao_43_horizontes_partes.plantas import pinta_copa_caida, que_emenda
from revisao_43_horizontes_partes.relevo import linha_de_crista, pinta_encosta

MORROS_LONGE = [(0, 56), (50, 48), (105, 66), (160, 58), (220, 64), (290, 54), (350, 66), (410, 62), (480, 56)]
MORROS_MEIO = [(0, 72), (60, 78), (110, 80), (180, 73), (240, 78), (320, 74), (390, 80), (440, 76), (480, 72)]
AGUA_Y = 82
# arvores (x, chao, altura, meia largura da copa): as de longe palidas, as de perto verdes
ARVORES_LONGE = [(28, 72, 34, 15), (70, 78, 22, 11), (172, 74, 30, 14), (206, 78, 20, 9),
                 (312, 76, 28, 13), (344, 78, 20, 10), (462, 72, 32, 14)]
ARVORES_PERTO = [(8, 88, 48, 19), (152, 86, 40, 17), (440, 88, 28, 13)]
CASA_X, PISO_Y = 244, 66
PONTE_X0, PONTE_X1, VAO_DA_PONTE = 262, 337, 25


def horizonte_do_brejo(com_marco: bool) -> Canvas:
    tela = camada_vazia()
    pinta_encosta(tela, linha_de_crista(MORROS_LONGE), "gelo", "nevoa", "nevoa")
    pinta_encosta(tela, linha_de_crista(MORROS_MEIO), "ardosia", "ardosia", "ardosia")
    for x, chao, altura, meia in que_emenda(ARVORES_LONGE):
        pinta_copa_caida(tela, x, chao, altura, meia, ("ardosia", "ardosia", "noite"))
    tela.fill(tela.mask_rect(0, AGUA_Y, LARGURA, ALTURA - AGUA_Y), COR["noite"])
    pinta_reflexos(tela, AGUA_Y, 12, 4, "ardosia", 2)
    for x, chao, altura, meia in que_emenda(ARVORES_PERTO):
        pinta_copa_caida(tela, x, chao, altura, meia, ("folha", "mata", "mata_funda"))
    if com_marco:
        _pinta_ponte_de_tabuas(tela)
        _pinta_palafita(tela, CASA_X, PISO_Y)
        _pinta_paredes(tela, CASA_X, PISO_Y)
        _pinta_telhado(tela, CASA_X, PISO_Y)
    return tela


def _pinta_ponte_de_tabuas(tela: Canvas) -> None:
    """Passarela bamba da casa ate um toco: tabuas soltas, corda frouxa e estacas."""
    for x in range(PONTE_X0, PONTE_X1 + 1):
        frouxa = round(3 * math.sin(math.pi * ((x - PONTE_X0) % VAO_DA_PONTE) / VAO_DA_PONTE))
        y = PISO_Y + 4 + (x - PONTE_X0) // 18
        if (x - PONTE_X0) % 5 != 4:
            tela.set(x, y, COR["madeira"])
        tela.set(x, y + 1, COR["madeira_escura"])
        tela.set(x, y - 9 + frouxa, COR["madeira_escura"])
    for x in range(PONTE_X0, PONTE_X1 + 1, VAO_DA_PONTE):
        topo = PISO_Y - 6 + (x - PONTE_X0) // 18
        tela.fill(tela.mask_rect(x, topo, 2, AGUA_Y + 4 - topo), COR["madeira_escura"])
        tela.fill(tela.mask_rect(x + 1, topo, 1, AGUA_Y + 4 - topo), COR["raiz"])


def _pinta_palafita(tela: Canvas, x: int, y: int) -> None:
    """Estacas tortas, travessas e o assoalho saliente."""
    for i, dx in enumerate((-17, -9, 0, 9, 17)):
        tela.line(x + dx, y, x + dx + i % 3 - 1, AGUA_Y + 4, COR["madeira_escura"])
        tela.line(x + dx + 1, y, x + dx + i % 3, AGUA_Y + 4, COR["raiz"])
    tela.line(x - 17, y + 13, x - 9, y + 3, COR["raiz"])
    tela.line(x + 9, y + 3, x + 17, y + 13, COR["raiz"])
    tela.fill(tela.mask_rect(x - 20, y, 41, 2), COR["madeira"])
    tela.fill(tela.mask_rect(x - 20, y + 2, 41, 1), COR["raiz"])


def _pinta_paredes(tela: Canvas, x: int, y: int) -> None:
    """Paredes de tabua, porta e a janela acesa com o reflexo dela na agua."""
    for px, py in tela.mask_poly([(x - 13, y - 17), (x + 13, y - 15), (x + 15, y), (x - 15, y)]):
        tela.set(px, py, COR["raiz" if (px - x) % 5 == 0 or px > x + 9 else "madeira_escura"])
    tela.fill(tela.mask_rect(x + 3, y - 10, 6, 10), COR["raiz"])
    tela.fill(tela.mask_rect(x - 9, y - 10, 7, 6), COR["brasa"])
    tela.fill(tela.mask_rect(x - 9, y - 10, 3, 2), COR["luz"])
    tela.fill(tela.mask_rect(x - 6, y - 10, 1, 6), COR["raiz"])
    for i in range(4):
        tela.fill(tela.mask_rect(x - 9 + i % 2 * 2, AGUA_Y + 1 + i * 2, 6 - i, 1), COR["brasa"])


def _pinta_telhado(tela: Canvas, x: int, y: int) -> None:
    """Telhado de palha torto: a cumeeira cai para a direita e a chamine pende."""
    chamine = [(x + 7, y - 38), (x + 11, y - 37), (x + 10, y - 26), (x + 5, y - 26)]
    tela.fill(tela.mask_poly(chamine), COR["raiz"])
    tela.fill(tela.mask_rect(x + 5, y - 39, 8, 2), COR["madeira_escura"])
    palha = [(x - 21, y - 11), (x - 9, y - 34), (x + 1, y - 30), (x + 12, y - 29), (x + 22, y - 9),
             (x + 12, y - 13), (x, y - 11), (x - 12, y - 14)]
    for px, py in tela.mask_poly(palha):
        fiada = (py + (px - x) // 7) % 4 == 0
        tons = ("madeira", "madeira_escura") if px < x + 8 else ("madeira_escura", "raiz")
        tela.set(px, py, COR[tons[fiada]])
