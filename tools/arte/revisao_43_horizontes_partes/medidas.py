"""Tamanho das pecas, cores da Endesga 32 por nome e o ruido fixo que todas as pecas usam."""
import math

from pixelkit.canvas import BAYER4
from pixelkit.paleta import hexc

LARGURA, ALTURA = 480, 190
PX_DA_EMENDA = 32  # trecho final da tira em que o ruido vira o do comeco

COR = {nome: hexc(valor) for nome, valor in {
    "branco": "ffffff", "gelo": "c0cbdc", "nevoa": "8b9bb4", "ardosia": "5a6988",
    "noite": "3a4466", "breu": "262b44", "preto": "181425",
    "folha_clara": "63c74d", "folha": "3e8948", "mata": "265c42", "mata_funda": "193c3e",
    "trigo": "ead4aa", "palha": "e4a672", "pele": "e8b796", "barro": "c28569",
    "madeira": "b86f50", "madeira_escura": "733e39", "raiz": "3e2731",
    "telha": "be4a2f", "telha_escura": "a22633", "roxo": "68386c",
    "luz": "fee761", "brasa": "feae34", "agua": "0099db"}.items()}


def limiar_bayer(x: int, y: int) -> float:
    """Limiar 0..1 da matriz Bayer 4x4 (pontilhado ordenado das transicoes de cor)."""
    return (BAYER4[y % 4][x % 4] + 0.5) / 16.0


def ruido_fixo(x: int, y: int = 0, semente: int = 0) -> float:
    """Ruido 0..1 repetivel (sem random): a simulacao e o PNG saem iguais toda vez."""
    v = math.sin(x * 12.9898 + y * 78.233 + semente * 37.719) * 43758.5453
    return v - math.floor(v)


def ruido_suave(posicao: float, semente: int) -> float:
    """Ruido -1..1 que varia aos poucos (interpola o ruido fixo entre inteiros)."""
    inteiro = math.floor(posicao)
    t = posicao - inteiro
    t = t * t * (3 - 2 * t)
    a, b = ruido_fixo(inteiro, 3, semente), ruido_fixo(inteiro + 1, 3, semente)
    return (a + (b - a) * t) * 2 - 1


def ruido_que_emenda(x: int, divisor: float, semente: int) -> float:
    """ruido_suave(x / divisor) ao longo da tira: no fim dela vai virando o do comeco, para a
    repeticao da peca nao mostrar um degrau."""
    valor = ruido_suave(x / divisor, semente)
    volta = max(0.0, 1.0 - (LARGURA - x) / PX_DA_EMENDA)
    return valor + (ruido_suave((x - LARGURA) / divisor, semente) - valor) * volta
