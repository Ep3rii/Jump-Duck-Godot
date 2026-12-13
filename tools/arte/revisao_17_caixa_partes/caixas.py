"""Pecas da moldura: caixa 24x24, aba do nome 12x12 e bico do balao, cada uma com 1 px de sombra
embaixo/direita, nos temas madeira (fazenda/brejo) e pedra (torre)."""
from itertools import product

from pixelkit.contorno import CONTORNO, CONTORNO_PEDRA
from revisao_17_caixa_partes.cores import (AMAR, CINZA, CINZA_E, CINZA_L, LARANJA, MAD, MAD_BRILHO,
                                           MAD_E, MAD_LUZ, MAD_N, NOITE, NOITE_L, PRETO, SOMBRA)
from revisao_17_caixa_partes.grade import cheios_da_forma, put, vazio

CEL = 25          # celula da folha
CAIXA = 24        # caixa sem a sombra (a sombra vai ate 24)
MARGEM = 6        # canto de cima/esquerda; baixo/direita = 7 (com a sombra)
ABA = 12          # aba sem a sombra
ABA_M = 4         # margem da aba (baixo/direita = 5)

TEMAS = {
    "madeira": {
        "linha": CONTORNO,            # 3e2731
        "luz_ce": MAD_BRILHO,         # d=1 em cima/esquerda
        "luz_bd": MAD,                # d=1 embaixo/direita
        "corpo": MAD,                 # tabua
        "corpo_luz": MAD_LUZ,         # veio claro
        "emenda": MAD_E,              # emenda entre tabuas
        "dentro_ce": PRETO,           # borda rebaixada em cima/esquerda (sombra da moldura)
        "dentro_bd": MAD_E,
        "miolo": MAD_N,
        "prego": (CINZA_L, CINZA_E),
    },
    "pedra": {
        "linha": CONTORNO_PEDRA,      # 181425
        "luz_ce": CINZA_L,
        "luz_bd": CINZA_E,
        "corpo": CINZA,
        "corpo_luz": CINZA_L,
        "emenda": CINZA_E,
        "dentro_ce": PRETO,
        "dentro_bd": NOITE_L,
        "miolo": NOITE,
        "prego": (AMAR, LARANJA),
    },
}
BICO = ["LCCCCCL",
        ".LCCCL.",
        "..LCL..",
        "...L..."]


def _silhueta(lado):
    """Quadrado de 'lado' px com os 4 cantos arredondados (1 px), linha a linha."""
    ult = lado - 1
    return [(x, y) for y, x in product(range(lado), range(lado))
            if not ((x in (0, ult)) and (y in (0, ult)))]


def _sombra(q, silhueta):
    for x, y in silhueta:
        put(q, x + 1, y + 1, SOMBRA)


def _cor_caixa(t, x, y, ult):
    d = min(x, y, ult - x, ult - y)
    if d == 0:
        return t["linha"]
    if d == 1:
        return t["luz_bd"] if (y == ult - 1 or x == ult - 1) else t["luz_ce"]
    if d in (2, 3):
        # emendas com periodo 6 ao longo da faixa (ladrilham sem costura)
        cima_baixo = min(y, ult - y) <= min(x, ult - x)  # faixa horizontal?
        ao_longo = x if cima_baixo else y
        if ao_longo % 6 == 3:
            return t["emenda"]
        return t["corpo_luz"] if ao_longo % 6 == 0 and d == 2 else t["corpo"]
    if d == 4:
        return t["dentro_bd"] if (y == ult - 4 or x == ult - 4) else t["dentro_ce"]
    return t["miolo"]


def _pregos(q, tema, ult):
    """Pregos/rebites nos 4 cantos da moldura."""
    claro, escuro = TEMAS[tema]["prego"]
    for px, py in ((2, 2), (ult - 3, 2), (2, ult - 3), (ult - 3, ult - 3)):
        put(q, px, py, claro)
        put(q, px + 1, py, escuro if tema == "madeira" else claro)
        put(q, px, py + 1, escuro if tema == "madeira" else claro)
        put(q, px + 1, py + 1, escuro)


def caixa(tema):
    """Caixa 24x24 + 1 px de sombra embaixo/direita (25x25)."""
    t = TEMAS[tema]
    q = vazio(CEL, CEL)
    ult = CAIXA - 1
    silhueta = _silhueta(CAIXA)
    _sombra(q, silhueta)
    for x, y in silhueta:
        q[y][x] = _cor_caixa(t, x, y, ult)
    _pregos(q, tema, ult)
    return q


def _cor_aba(t, x, y, ult):
    d = min(x, y, ult - x, ult - y)
    if d == 0:
        return t["linha"]
    if d == 1:
        return t["luz_bd"] if (y == ult - 1 or x == ult - 1) else t["luz_ce"]
    if d == 2:
        return t["dentro_bd"] if (y == ult - 2 or x == ult - 2) else t["dentro_ce"]
    return t["miolo"]


def aba(tema):
    """Aba do nome: 12x12 + sombra, 9-slice com margem 4 (3 de moldura + miolo)."""
    t = TEMAS[tema]
    q = vazio(CEL, CEL)
    ult = ABA - 1
    silhueta = _silhueta(ABA)
    _sombra(q, silhueta)
    for x, y in silhueta:
        q[y][x] = _cor_aba(t, x, y, ult)
    return q


def bico(tema):
    """Ponta do balao (8x5 com a sombra), pendurada embaixo da caixa, apontando para baixo."""
    t = TEMAS[tema]
    q = vazio(CEL, CEL)
    _sombra(q, cheios_da_forma(BICO, "LC"))
    for x, y in cheios_da_forma(BICO, "L"):
        q[y][x] = t["linha"]
    for x, y in cheios_da_forma(BICO, "C"):
        q[y][x] = t["corpo"] if y == 0 else t["luz_bd"]
    return q
