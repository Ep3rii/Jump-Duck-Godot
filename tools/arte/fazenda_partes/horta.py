"""Plantacoes da fazenda (cenario): milho, repolho e cenoura na terra arada."""
from fazenda_partes.camada import Camada, anima
from fazenda_partes.cores import (AMAR, AMAR_L, CENOURA_C, CONT, FOLHA_CONT, LARANJA, PALHA,
                                  PALHA_L, TERRA, TERRA_L, VERDE, VERDE_E, VERDE_L, c)


def terra_arada(qd, q=0):
    """Leira de terra de 32x5 na base do quadro 32x16: topo claro, corpo escuro, sulcos."""
    w, h = len(qd[0]), len(qd)
    y0 = h - 5
    for y in range(y0, h):
        for x in range(w):
            qd[y][x] = TERRA
    for x in range(1, w - 1):
        qd[y0 + 1][x] = TERRA_L
    for x in range(w):           # contorno: topo e base; pontas arredondadas
        qd[y0][x] = CONT
        qd[h - 1][x] = CONT
    for y in range(y0, h):
        qd[y][0] = CONT
        qd[y][w - 1] = CONT
    qd[y0][0] = None
    qd[y0][w - 1] = None
    for x in (4, 5, 13, 14, 22, 23, 29):   # torroes (sulcos escuros na terra)
        qd[y0 + 3][x] = CONT
    for x in (9, 18, 26):
        qd[y0 + 2][x] = TERRA_L


# ---------------------------------------------------------------- milho
MILHO_CORES = {"L": VERDE_L, "M": VERDE, "D": VERDE_E, "Y": AMAR_L, "O": AMAR,
               "T": PALHA, "t": PALHA_L}
# Um pe de milho: talo de 2 px (claro/escuro), folhas largas de 2 tons saindo dos nos e
# caindo na ponta, espiga amarela com palha verde, pendao de palha no alto.
PE_MILHO = [
    "....tT.....",
    "...t.tT....",
    "....tT.....",
    "....LM.....",
    "....LM.....",
    "LL..LM.....",
    ".LLLLM.....",
    "..MMLM..LL.",
    "....LMLLLMM",
    "....LMMM..M",
    "....LM.....",
    "....LMYO...",
    "....LMYO...",
    ".LL.LMYO...",
    "L.LLLMLO...",
    "L..MLMLM...",
    "....LMM....",
    "....LM.LL..",
    "....LMLLML.",
    "....LMM..MM",
    "....LM....M",
    "....LM.....",
    ".LL.LM.....",
    "L.LLLM.....",
    "...MLM.....",
    "....LM.....",
    "....LM.....",
]


def _milho_pe(x, y, fase, espelha=False, corta=0):
    mapa = PE_MILHO[corta:]
    if espelha:
        mapa = [r[::-1] for r in mapa]
        # o talo continua claro a esquerda (luz da esquerda) depois de espelhar
        mapa = [r.replace("ML", "LM") for r in mapa]
    return Camada(mapa, MILHO_CORES, x, y, FOLHA_CONT, fase=fase, dobra=len(mapa) - 9,
                  base_aberta=True)


def plantacao_milho():
    W, H = 32, 32
    camadas = [
        _milho_pe(11, H - len(PE_MILHO) - 3, 0.30, espelha=True),         # o de tras, mais alto
        _milho_pe(0, H - len(PE_MILHO) + 2, 0.0, corta=2),
        _milho_pe(19, H - len(PE_MILHO) + 2, 0.55, corta=0),
    ]
    return anima(W, H, camadas)


# ---------------------------------------------------------------- repolho
REPOLHO_CORES = {"L": VERDE_L, "M": VERDE, "D": VERDE_E, "W": c("c0cbdc")}
# Cabeca redonda de folhas: miolo claro em cima/esquerda, folhas de fora mais escuras, nervura
REPOLHO = [
    "..LLLL...",
    ".LLLLLM..",
    "LLLMLLMM.",
    "LLMLLMMMD",
    "MLLLMMMDD",
    ".MMMMMDD.",
]
FOLHA_SOLTA_E = ["LL.", ".MM"]     # folha de fora que abre para o lado (balanca)
FOLHA_SOLTA_D = [".LL", "MM."]


def plantacao_repolho():
    W, H = 32, 16
    camadas = [terra_arada]
    for i, x in enumerate((1, 12, 22)):
        f = i * 0.33
        y = H - 5 - len(REPOLHO) + 2
        camadas.append(Camada(FOLHA_SOLTA_E, REPOLHO_CORES, x - 1, y + 2, FOLHA_CONT, fase=f))
        camadas.append(Camada(FOLHA_SOLTA_D, REPOLHO_CORES, x + 8, y + 2, FOLHA_CONT, fase=f + 0.5))
        camadas.append(Camada(REPOLHO, REPOLHO_CORES, x, y, FOLHA_CONT, fase=f, dobra=2,
                              base_aberta=True))
    return anima(W, H, camadas)


# ---------------------------------------------------------------- cenoura
CENOURA_CORES = {"L": VERDE_L, "M": VERDE, "O": LARANJA, "o": AMAR, "R": CENOURA_C}
# Rama em leque (3 talos de 1 px com folhinhas) e o ombro laranja saindo da terra
CENOURA = [
    ".L...L.",
    "LML.LML",
    ".L.L.L.",
    "..LML..",
    "...M...",
    "..oOO..",
    "..OOR..",
]


def plantacao_cenoura():
    W, H = 32, 16
    camadas = [terra_arada]
    for i, x in enumerate((1, 9, 17, 25)):
        y = H - 5 - len(CENOURA) + 2
        camadas.append(Camada(CENOURA, CENOURA_CORES, x, y, FOLHA_CONT, fase=i * 0.27,
                              dobra=4, base_aberta=True))
    return anima(W, H, camadas)
