"""Tres quadros pendurados (fazenda, torre, gaviao) em moldura de madeira com cantos de ouro velho."""
from revisao_34_torre_decor_partes.cores import (
    BRANCO, CONT, CREME, FER, FER_BRILHO, FER_ESC, FER_LUZ, FER_PRETO, MAD, MAD_CLARA, MAD_ESC,
    MAD_LUZ, MAD_MEIO, NOITE, OURO, OURO_SOMBRA, ROXO, VERDE, VERDE_ESC, VERM, VERM_ESC)
from revisao_34_torre_decor_partes.grade import G

LADO_QUADRO = 24
TELA_X, TELA_Y = 3, 6     # a tela tem 18x14
CORES_TELA = {"c": FER_LUZ, "C": FER_BRILHO, "w": BRANCO, "g": VERDE, "G": VERDE_ESC, "r": VERM_ESC,
              "R": VERM, "e": MAD_ESC, "m": MAD, "M": MAD_LUZ, "l": MAD_CLARA, "p": CREME,
              "o": OURO, "s": FER, "S": FER_ESC, "n": NOITE, "a": FER_PRETO, "x": ROXO}
FAZENDA = [
    "cccccccccccccccccc",
    "ccCCCccccccccccccc",
    "cCCwwCCccccccCCccc",
    "cccccccccccCCwCCcc",
    "CCCCCeCCCCCCCCCCCC",
    "CCCCeeeCCCCCCCCCCC",
    "CCCeerrrCCCCCCGGGG",
    "GGeerrrrrGGGGGGGGG",
    "GGrrrwwrrGGGgggggg",
    "ggrrRwwRrggggglggl",
    "ggrrRwwRrglglllgll",
    "gggggpggggglllllll",
    "gggggppggllllmlllm",
    "gggggggppggggggggg"]
TORRE = [
    "aaaaaaaaaaaaaaaaaa",
    "aaaaaaaaaaaaaapwaa",
    "axaaaaaaaaaaaappaa",
    "aaaaasaSaSaaaaaaaa",
    "axxaasssSSaaaaxaaa",
    "aaaaacsssSaaaaaaxa",
    "xxxxxxcsSxxxxxxxxx",
    "xxxxxxcoSxxxxxxxxx",
    "xxxxxxcsSxxxxxxSxx",
    "xxSxxxcsSxxxxxSSSx",
    "xSSSxxcsoxxxSSSSSS",
    "SSSSSScsSSSSSSSSSS",
    "GGGGGccssSGGGGGGGG",
    "GGGGGcsnsSGGGGGGGG"]
GAVIAO = [
    "pppppppppppppppppp",
    "ppppppeeeepppppppp",
    "pppppeMMMMeppppppp",
    "ppppeMMMnMoopppppp",
    "ppppeMMMMMoeoppppp",
    "ppppeMMMlleppppppp",
    "pppeMMMlmllepppppp",
    "ppemMMMllmlepppppp",
    "ppemmMMlmllepppppp",
    "ppemmmMllmlepppppp",
    "ppeemmmMlleppppppp",
    "pppeemmMoeoppppppp",
    "llleemmeeellllllll",
    "llemmellllllllllll"]


def _moldura(g):
    g.rect(1, 4, 22, 21, MAD)
    g.rect(1, 4, 22, 4, MAD_MEIO)
    g.rect(1, 4, 1, 21, MAD_MEIO)
    g.rect(2, 5, 21, 20, MAD_ESC)
    for x, y in ((1, 4), (21, 4), (1, 20), (21, 20)):
        g.rect(x, y, x + 1, y + 1, OURO_SOMBRA)
        g.put(x, y, MAD_CLARA)


def quadro_de_parede(tela):
    """Uma pintura; o prego fica em (12, 0), a origem da peca."""
    g = G(LADO_QUADRO, LADO_QUADRO)
    _moldura(g)
    g.mapa(TELA_X, TELA_Y, tela, CORES_TELA)
    g.contorna(CONT)
    g.linha(12, 0, 6, 3, FER)
    g.linha(12, 0, 18, 3, FER)
    g.put(12, 0, FER_LUZ)
    return g


def quadros():
    return [quadro_de_parede(tela) for tela in (FAZENDA, TORRE, GAVIAO)]
