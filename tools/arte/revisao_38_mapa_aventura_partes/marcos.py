"""Marcos 16x16 dos pontos de fase (icones parados, nao animacao):
0 = fase liberada (bandeira vermelha), 1 = trancada (bandeira apagada com cadeado),
2 = anel de selecao (miolo vazio: vai por cima de outro marco), 3 = concluida (bandeira verde
com estrela). Contorno de 1 px 181425 (familia 'pedra', a da moldura da UI)."""
import math
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.contorno import contorna
from pixelkit.paleta import hexc
from revisao_38_mapa_aventura_partes.medidas import COR, LADO_MARCO

CORES_DOS_MARCOS = {
    "y": "feae34", "P": "c28569", "p": "733e39", "R": "f6757a", "r": "e43b44", "d": "a22633",
    "M": "e4a672", "m": "c28569", "n": "b86f50", "k": "181425",
    "g": "8b9bb4", "Q": "5a6988", "q": "3a4466", "A": "8b9bb4", "a": "5a6988", "b": "3a4466",
    "N": "262b44", "S": "c0cbdc", "l": "c0cbdc", "L": "8b9bb4", "w": "5a6988",
    "G": "63c74d", "v": "3e8948", "s": "fee761",
}
_MONTE = ["....MMPpmmm.....", "..MMmmmmmmmnn...", ".nnnnnnnnnnnnn..", "................"]
_MASTRO = ["......Pp........"] * 4
MARCO_LIBERADO = ["................", "......yy........", "......PpRRRRR...", "......PpRRrrrr..",
                  "......Pprrrrrrr.", "......Pprrrrrrd.", "......Pprrrrdd..", "......Ppddd.....",
                  ] + _MASTRO + _MONTE
MARCO_TRANCADO = ["................", "......gg........", "......QqAAAAA...", "......QqAAaaaa..",
                  "......Qqaakkkka.", "......QqakSSSSk.", "......QqakSkkSk.", "......QqbkSkkSk.",
                  "......Qqkkkkkkkk", "......Qqkllllllk", "......QqkLLLLLwk", "......QqkLLkkLwk",
                  "....bbQqkLLLkLwk", "..bbbbbbkLLLLLwk", ".NNNNNNNkwwwwwwk", "........kkkkkkkk"]
MARCO_CONCLUIDO = ["................", "......yy........", "......PpGGGsGGv.", "......PpGGsssGv.",
                   "......PpGsssssv.", "......PpGGsssGv.", "......PpGGsvsGv.", "......Ppvvvvvv..",
                   ] + _MASTRO + _MONTE
RAIO_ANEL_DENTRO, RAIO_ANEL_FORA = 5.0, 6.6


def _marco_de_mapa(desenho: list[str]) -> Canvas:
    if len(desenho) != LADO_MARCO or any(len(linha) != LADO_MARCO for linha in desenho):
        raise ValueError("marco fora de %dx%d: %s" % (LADO_MARCO, LADO_MARCO, [len(x) for x in desenho]))
    marco = Canvas(LADO_MARCO, LADO_MARCO)
    pintados = [(x, y, letra) for y, linha in enumerate(desenho)
                for x, letra in enumerate(linha) if letra != "."]
    for x, y, letra in pintados:
        marco.set(x, y, hexc(CORES_DOS_MARCOS[letra]))
    contorna(marco, COR["moldura"])
    return marco


def _anel_de_selecao() -> Canvas:
    """Anel amarelo (metade de baixo em ouro) com brilho branco no alto, contornado dos dois lados."""
    marco = Canvas(LADO_MARCO, LADO_MARCO)
    meio = (LADO_MARCO - 1) / 2.0
    for y, x in product(range(LADO_MARCO), repeat=2):
        d = math.hypot(x - meio, y - meio)
        if not RAIO_ANEL_DENTRO <= d < RAIO_ANEL_FORA:
            continue
        brilho = y < meio - 3 and x < meio
        marco.set(x, y, COR["branco"] if brilho else COR["amarelo"] if y <= meio else COR["ouro"])
    contorna(marco, COR["moldura"])
    return marco


def tira_dos_marcos() -> Canvas:
    """Os 4 marcos lado a lado (64x16)."""
    marcos = [_marco_de_mapa(MARCO_LIBERADO), _marco_de_mapa(MARCO_TRANCADO), _anel_de_selecao(),
              _marco_de_mapa(MARCO_CONCLUIDO)]
    tira = Canvas(LADO_MARCO * len(marcos), LADO_MARCO)
    for i, marco in enumerate(marcos):
        tira.blit(marco, i * LADO_MARCO, 0)
    return tira
