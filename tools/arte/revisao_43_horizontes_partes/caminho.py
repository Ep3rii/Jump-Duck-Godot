"""Horizonte do caminho (fase 2): macico nevado, vale com rio e ponte de pedra em arco."""
import math

from pixelkit.canvas import Canvas
from revisao_43_horizontes_partes.formas import camada_vazia
from revisao_43_horizontes_partes.medidas import ALTURA, COR, LARGURA
from revisao_43_horizontes_partes.plantas import pinta_pinheiral
from revisao_43_horizontes_partes.relevo import linha_de_crista, pinta_cordilheira, pinta_encosta

# macico largo de pico duplo e um chifre torto a direita (nada de piramides iguais)
MACICO = [(0, 58), (28, 46), (52, 60), (92, 72), (128, 62), (150, 42), (164, 45), (184, 17),
          (196, 24), (206, 20), (226, 44), (240, 54), (262, 50), (292, 24), (302, 21), (310, 38),
          (330, 58), (372, 70), (420, 66), (452, 52), (480, 58)]
ESPINHACOS = [(28, 0.5), (92, -0.3), (150, -0.5), (184, 0.1), (206, 0.7), (262, -0.6), (302, -0.15),
              (330, 0.8), (420, 0.2), (452, 0.4)]
PINHEIRAL = [(0, 82), (60, 76), (120, 86), (180, 80), (236, 82), (280, 78), (330, 74), (400, 88), (480, 82)]
VALE = [(0, 92), (70, 97), (140, 88), (200, 88), (250, 83), (300, 80), (350, 84), (410, 97), (480, 92)]
# rio: (x do meio, y, meia largura), do fundo do vale para a frente
RIO = [(292, 81, 0.6), (312, 85, 1.4), (300, 89, 2.2), (252, 95, 4.0), (250, 104, 9.0),
       (252, 111, 11.0), (296, 124, 14.0), (250, 145, 20.0), (230, 190, 26.0)]
PONTE_X0, PONTE_X1, PONTE_Y = 212, 290, 94
# arcos da ponte: (x do meio, meia largura, altura do vao)
ARCOS = [(226, 7, 9), (251, 13, 17), (276, 7, 9)]


def horizonte_do_caminho(com_marco: bool) -> Canvas:
    tela = camada_vazia()
    macico = linha_de_crista(MACICO, 1.6, 23, suave=False)
    pinta_cordilheira(tela, macico, ESPINHACOS, ("nevoa", "ardosia"), ("branco", "gelo"), 56)
    pinheiral = linha_de_crista(PINHEIRAL, 0.6, 5)
    pinta_encosta(tela, pinheiral, "mata", "mata", "mata")
    pinta_pinheiral(tela, pinheiral, (0, LARGURA), "folha", "mata", 31)
    vale = linha_de_crista(VALE)
    pinta_encosta(tela, vale, "folha_clara", "folha", "mata")
    meia_encosta = [y + 8 for y in vale]
    for faixa in ((108, 136), (180, 194), (332, 354)):
        pinta_pinheiral(tela, meia_encosta, faixa, "mata", "mata_funda", 17)
    if com_marco:
        _pinta_rio(tela)
        _pinta_ponte(tela)
    return tela


def _pinta_rio(tela: Canvas) -> None:
    """Rio serpenteando: margem escura, corpo azul e reflexos em tracos curtos."""
    for y in range(RIO[0][1], ALTURA):
        meio, meia = _meio_do_rio(y)
        for x in range(math.floor(meio - meia) - 1, math.ceil(meio + meia) + 2):
            tela.set(x, y, COR[_cor_do_rio(x, y, meio, meia)])


def _meio_do_rio(y: int) -> tuple[float, float]:
    """(x do meio, meia largura) do rio nesta linha."""
    for (xa, ya, ma), (xb, yb, mb) in zip(RIO, RIO[1:]):
        if ya <= y <= yb:
            t = (y - ya) / (yb - ya)
            curva = 0.5 - 0.5 * math.cos(math.pi * t)
            return xa + (xb - xa) * curva, ma + (mb - ma) * t
    raise ValueError("linha %d fora do rio (esperado de %d a %d)" % (y, RIO[0][1], RIO[-1][1]))


def _cor_do_rio(x: int, y: int, meio: float, meia: float) -> str:
    if abs(x - meio) > meia:
        return "mata"
    reflexo = (x * 3 + y * 11) % 23 < 5 and y % 3 == 0
    return "gelo" if reflexo and meia > 1.5 else "agua"


def _pinta_ponte(tela: Canvas) -> None:
    """Ponte de pedra: tabuleiro em lombo, tres arcos vazados e o fio de luz no parapeito."""
    for x in range(PONTE_X0, PONTE_X1 + 1):
        lombo = PONTE_Y - round(7 * math.sin(math.pi * (x - PONTE_X0) / (PONTE_X1 - PONTE_X0)))
        for y in [linha for linha in range(lombo, PONTE_Y + 16) if not _no_vao_do_arco(x, linha)]:
            tela.set(x, y, COR[_cor_da_ponte(x, y, y - lombo)])
        if not _no_vao_do_arco(x, PONTE_Y + 15):
            tela.set(x, PONTE_Y + 16, COR["mata"])


def _no_vao_do_arco(x: int, y: int) -> bool:
    for meio, meia, altura in ARCOS:
        dx = (x - meio) / (meia + 0.5)
        if abs(dx) < 1 and y > PONTE_Y + 15 - altura * math.sqrt(1 - dx * dx):
            return True
    return False


def _cor_da_ponte(x: int, y: int, fundo: int) -> str:
    if fundo == 0:
        return "trigo"
    if fundo == 3 or _no_vao_do_arco(x - 1, y) or _no_vao_do_arco(x, y + 1):
        return "ardosia"
    junta = y % 3 == 0 and (x + (y // 3) * 3) % 6 < 2
    return "nevoa" if junta else "gelo"
