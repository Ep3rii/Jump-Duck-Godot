"""Flor unica e buques (16x16): cabecas de flor de 4x4, folhagem, embrulho e brilho."""
from fazenda_partes.camada import Camada, anima
from fazenda_partes.cores import (AMAR, AMAR_L, AZUL, AZUL_L, AZUL_S, BRANCO, CINZA, CINZA_L, CONT,
                                  LACO, LACO_L, LARANJA, PAPEL, PAPEL_L, ROSA, ROSA_L, ROSA_S,
                                  VERDE, VERDE_E, VERDE_L, VERM, VERM_L, VERM_S)


# Cabeca de flor 4x4 (miolo 2x2) como a flor coletavel, em varias cores: cada camada tem
# contorno #3e2731 proprio, e as cabecas sobem/descem 1 px fora de fase.
def cabeca(cl, cm, cs, miolo=None):
    m = miolo or cm
    return ([".AB.", "ABCD", "ACDD", ".DD."],
            {"A": cl, "B": cm, "C": m, "D": cs})


def cabeca_peq(cl, cm, cs):
    return ([".A.", "ABC", ".C."], {"A": cl, "B": cm, "C": cs})


def flor_cam(tipo, x, y, fase, peq=False):
    cores = {"verm": (VERM_L, VERM, VERM_S), "amar": (AMAR_L, AMAR, LARANJA),
             "bran": (BRANCO, CINZA_L, CINZA), "rosa": (ROSA_L, ROSA, ROSA_S),
             "azul": (AZUL_L, AZUL, AZUL_S)}[tipo]
    if peq:
        mapa, cs = cabeca_peq(*cores)
    else:
        miolo = AMAR if tipo in ("bran", "azul", "rosa") else None
        mapa, cs = cabeca(*cores, miolo=miolo)
    return Camada(mapa, cs, x, y, CONT, fase=fase, amp=1, sobe=None)


VERDES = {"L": VERDE_L, "M": VERDE, "D": VERDE_E}


def brilho(qd, x, y, q, q0, dur=3):
    """Estrelinha de brilho (cruz de 3x3, miolo branco) aceso por dur quadros a partir de q0."""
    if not (q0 <= q < q0 + dur):
        return
    cores = {0: (CINZA_L, BRANCO), 1: (BRANCO, BRANCO)}.get(q - q0, (CINZA_L, CINZA_L))
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
        qd[y + dy][x + dx] = cores[0]
    qd[y][x] = cores[1]


def flor_unica():
    caule = Camada(["L", "M", "M", "LM", ".M", ".M", ".M"], VERDES, 7, 7, None, fase=0.0, dobra=3)
    folha = Camada(["LL.", ".MM"], VERDES, 4, 9, None, fase=0.15)
    flor = Camada([".AB.", "ABCD", "ACDD", ".DD."],
                  {"A": VERM_L, "B": VERM, "C": VERM, "D": VERM_S}, 6, 2, CONT, fase=0.0)
    return anima(16, 16, [caule, folha, flor, lambda qd, q: brilho(qd, 11, 2, q, 9)])


# Nos buques as flores NAO tem contorno proprio (com 7 cabecas o contorno de cada uma virava uma
# grade escura): ficam sobre um fundo de folhagem verde-escura e o contorno #3e2731 sai uma vez
# so em volta do buque inteiro (contorno_geral), como na silhueta das outras pecas.
CORES_FLOR = {"verm": (VERM_L, VERM, VERM_S), "amar": (AMAR_L, AMAR, LARANJA),
              "bran": (BRANCO, CINZA_L, CINZA), "rosa": (ROSA_L, ROSA, ROSA_S),
              "azul": (AZUL_L, AZUL, AZUL_S)}


def cabeca_solta(tipo, x, y, fase, botao=False):
    """Cabeca 4x4 sem contorno (luz em cima/esq., miolo amarelo nas claras); botao = 2x2."""
    cl, cm, cs = CORES_FLOR[tipo]
    if botao:
        return Camada(["AB", "BD"], {"A": cl, "B": cm, "D": cs}, x, y, None, fase=fase)
    miolo = AMAR if tipo in ("bran", "azul", "rosa") else cm
    return Camada([".AB.", "ABCD", "BCDD", ".DD."], {"A": cl, "B": cm, "C": miolo, "D": cs},
                  x, y, None, fase=fase)


def contorno_geral(qd, q=0):
    h, w = len(qd), len(qd[0])
    borda = [(x, y) for y in range(h) for x in range(w) if qd[y][x] is None and any(
        0 <= x + ox < w and 0 <= y + oy < h and qd[y + oy][x + ox] is not None
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in borda:
        qd[y][x] = CONT


EMB_CORES = {"K": PAPEL_L, "k": PAPEL}
LACO_CORES = {"X": LACO_L, "x": LACO}


def buque_pequeno():
    fundo = Camada(["..DDDDDD..", ".DDDDDDDD.", "LDDDDDDDDL", ".LMDDDDML.", "...DDDD..."],
                   VERDES, 3, 3, None, fase=0.25, dobra=2)
    emb = Camada(["KKKKKk", "KKKKkk", ".KKkk.", ".Kkk..", "..k..."], EMB_CORES, 5, 9)
    flores = [cabeca_solta("amar", 3, 3, 0.5), cabeca_solta("bran", 9, 3, 0.75),
              cabeca_solta("verm", 6, 1, 0.0)]
    return anima(16, 16, [fundo] + flores + [emb, contorno_geral,
                                              lambda qd, q: brilho(qd, 13, 2, q, 5)])


def buque_grande():
    fundo = Camada(["...DDDDDDDD...", ".DDDDDDDDDDDD.", "DDDDDDDDDDDDDD", "LDDDDDDDDDDDDL",
                    "LMDDDDDDDDDDML", ".LMDDDDDDDDML.", "..LMDDDDDDML..", "....DDDDDD...."],
                   VERDES, 1, 2, None)
    emb = Camada(["KKKKKKKk", ".KKKKKkk", "..KKKkk.", "..KKkk..", "...Kk..."], EMB_CORES, 4, 10)
    laco = Camada(["XX.XX", ".xXx."], LACO_CORES, 5, 10)
    flores = [cabeca_solta("verm", 2, 6, 0.4, botao=True), cabeca_solta("bran", 12, 6, 0.9, botao=True),
              cabeca_solta("rosa", 4, 5, 0.5), cabeca_solta("azul", 8, 5, 0.1),
              cabeca_solta("bran", 2, 2, 0.35), cabeca_solta("amar", 10, 2, 0.85),
              cabeca_solta("verm", 6, 1, 0.0)]
    return anima(16, 16, [fundo] + flores + [emb, laco, contorno_geral,
                                              lambda qd, q: brilho(qd, 14, 1, q, 3),
                                              lambda qd, q: brilho(qd, 1, 13, q, 11)])
