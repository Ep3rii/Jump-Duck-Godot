"""Simulacao da tela do jogo (480x270) para julgar cada horizonte ja com a tinta da hora."""
import math
import os
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.paleta import hexc
from pixelkit.png import decodifica_png, escreve_png

TELA_L, TELA_A = 480, 270
FAIXAS = [0.0, 0.24, 0.44, 0.6, 0.74]  # FAIXAS de horas_ceu.gd
TORRE_CENTRO_X = TELA_L - 79
BASE_COLINAS_PERTO = 22
AMPLIACAO = 3
# copia dos valores de horas_ceu.gd e torre_ao_longe.gd; terreno = (px de altura, topo, corpo)
FAZENDA = {"ceu": ["0099db", "0099db", "2ce8f5", "c0cbdc", "ffffff"], "tinta": (1, 1, 1), "sol": (144, 78),
           "sol_tinta": (1, 1, 1), "perto": "colinas_perto", "torre": ("torre_muito_longe", 96),
           "terreno": (78, "63c74d", "b86f50")}
BREJO = {"ceu": ["262b44", "3a4466", "5a6988", "8b9bb4", "3e8948"], "tinta": (0.78, 0.9, 0.8),
         "sol": (96, 167), "sol_tinta": (1, 0.72, 0.5), "perto": "brejo_perto",
         "torre": ("torre_media", 82), "terreno": (100, "265c42", "733e39")}
CENAS = {
    "fazenda": FAZENDA,
    "caminho": {**FAZENDA, "ceu": ["0099db", "0099db", "0099db", "2ce8f5", "c0cbdc"], "sol": (110, 78),
                "torre": ("torre_longe", 92), "terreno": (52, "63c74d", "b86f50")},
    "brejo": BREJO,
    "pantano": {**BREJO, "torre": ("torre_perto", 62), "terreno": (100, "265c42", "193c3e")},
    "topo": {"ceu": ["262b44", "3a4466", "5a6988", "c28569", "d77643"], "tinta": (0.74, 0.68, 0.78),
             "sol": (105, 151), "sol_tinta": (1, 0.7, 0.45), "perto": None, "torre": None,
             "terreno": (39, "be4a2f", "5a6988")},
}


def grava_simulacao(fase: str, horizonte: Canvas, pasta_fundo: str, caminho: str) -> None:
    """Monta a tela da fase na ordem do ceu_aberto.gd e grava ampliada."""
    cena = CENAS[fase]
    tela = Canvas(TELA_L, TELA_A)
    _pinta_ceu(tela, cena["ceu"])
    sol_x, sol_y = cena["sol"]
    _cola_tingida(tela, _le_fundo(pasta_fundo, "sol"), sol_x - 24, sol_y - 24, cena["sol_tinta"], 48)
    _cola_tingida(tela, horizonte, 0, TELA_A - horizonte.h, cena["tinta"], TELA_L)
    if cena["torre"]:
        nome, base = cena["torre"]
        torre = _le_fundo(pasta_fundo, nome)
        _cola_tingida(tela, torre, TORRE_CENTRO_X - torre.w // 2, TELA_A - base - torre.h, cena["tinta"], torre.w)
    if cena["perto"]:
        perto = _le_fundo(pasta_fundo, cena["perto"])
        _cola_tingida(tela, perto, 0, TELA_A - BASE_COLINAS_PERTO - perto.h, cena["tinta"], TELA_L)
    altura, cor_topo, cor_corpo = cena["terreno"]
    tela.fill(tela.mask_rect(0, TELA_A - altura, TELA_L, altura), hexc(cor_corpo))
    tela.fill(tela.mask_rect(0, TELA_A - altura, TELA_L, 4), hexc(cor_topo))
    ampliada = Canvas(TELA_L * AMPLIACAO, TELA_A * AMPLIACAO)
    ampliada.blit(tela, 0, 0, AMPLIACAO)
    escreve_png(caminho, ampliada.px, ampliada.w, ampliada.h)


def _pinta_ceu(tela: Canvas, cores: list[str]) -> None:
    for fracao, cor in zip(FAIXAS, cores):
        y0 = math.floor(TELA_A * fracao)
        tela.fill(tela.mask_rect(0, y0, TELA_L, TELA_A - y0), hexc(cor))


def _le_fundo(pasta_fundo: str, nome: str) -> Canvas:
    with open(os.path.join(pasta_fundo, nome + ".png"), "rb") as arquivo:
        largura, altura, pixels = decodifica_png(arquivo.read())
    peca = Canvas(largura, altura)
    peca.px = pixels
    return peca


def _cola_tingida(tela: Canvas, peca: Canvas, x0: int, y0: int, tinta: tuple, largura: int) -> None:
    """Cola os primeiros 'largura' px da peca multiplicados pela tinta (como o modulate do jogo)."""
    for y, x in product(range(peca.h), range(min(largura, peca.w))):
        cor = peca.px[y][x]
        if cor is not None and cor[3] > 0:
            tela.set(x0 + x, y0 + y, tuple(int(c * t) for c, t in zip(cor[:3], tinta)) + (255,))
