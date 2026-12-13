"""Flor unica e buque pequeno (16x16, 16 quadros).

A cabeca balanca num circulo de 8 posicoes (2 voltas por laco) e a folha muda de 4 em 4
quadros (1 volta lenta): os 16 quadros sao todos diferentes e emendam. Caule e folha com
contorno 193c3e (vegetacao); flor com contorno 3e2731."""
from fazenda_partes.cores import PAPEL, PAPEL_L
from fazenda_partes.flores import CORES_FLOR, brilho, contorno_geral
from revisao_08_cutscene_partes.cores import (AMAR, CONT, CONT_F, VERDE, VERDE_E, VERDE_L, VERM,
                                              VERM_E, VERM_L)
from revisao_08_cutscene_partes.grade import N, mapa, pinta, vazio

ANEL = [(0, 0), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1)]
FLOR_CABECA = [".AB.", "ABCD", "ACDD", ".DD."]
FLOR_COR = {"A": VERM_L, "B": VERM, "C": VERM, "D": VERM_E}
FOLHAS = {  # (desenho, dx a partir do caule, dy a partir da linha 10)
    0: (["LL.", ".MM"], -3, 0),
    1: (["L..", "LMM"], -3, -1),
    2: ([".LL", "MM."], -3, 1),
    3: (["LLM", "..M"], -3, 0),
}
VERDES = {"L": VERDE_L, "M": VERDE, "D": VERDE_E}


def flor_unica():
    qs = []
    for q in range(N):
        hdx, hdy = ANEL[q % 8]
        g = vazio(16, 16)
        caule = {}
        topo = 6 + hdy
        n = 14 - topo
        for i in range(n + 1):
            t = i / max(1, n)  # 0 na cabeca, 1 no pe (o pe fica parado)
            x = round(7 + hdx * (1 - t) ** 1.5)
            caule[(x, topo + i)] = VERDE_L if i < 2 else VERDE
        fl, fx, fy = FOLHAS[q // 4]
        xb = [x for (x, y) in caule if y == 10][0]
        caule.update(mapa(fl, VERDES, xb + fx, 10 + fy))
        pinta(g, caule, CONT_F)
        pinta(g, mapa(FLOR_CABECA, FLOR_COR, 6 + hdx, 2 + hdy), CONT)
        if 9 <= q <= 11:  # brilho (cruz de 3x3) como nos buques
            brilho(g, 12, 2, q, 9)
        qs.append(g)
    return qs


FLORES_BUQUE = [("amar", 3, 3, 0), ("bran", 9, 3, 3), ("verm", 6, 1, 5)]
FUNDO_BUQUE = [  # a folhagem: as pontas de folha dos lados mexem de 4 em 4 quadros
    ["...DDDDDD...", "..DDDDDDDD..", ".LDDDDDDDDL.", "..LMDDDDML..", "....DDDD...."],
    ["...DDDDDD...", "..DDDDDDDD..", "LLDDDDDDDDL.", ".LLMDDDDML..", "....DDDD...."],
    ["...DDDDDD...", "..DDDDDDDD..", ".LDDDDDDDDLL", "..LMDDDDMLL.", "....DDDD...."],
    ["...DDDDDD...", "..DDDDDDDD..", ".LDDDDDDDDL.", "LLLMDDDDMLLL", "....DDDD...."],
]
EMBRULHO = ["KKKKKk", "KKKKkk", ".KKkk.", ".Kkk..", "..k..."]


def _flor_do_buque(g, q, tipo, x, y, fase):
    dx, dy = ANEL[(q + fase) % 8]
    if tipo != "verm":  # as do lado nao entram no papel: so 0..1 px
        dx, dy = max(0, dx) * (1 if tipo == "amar" else -1), max(0, dy)
    cl, cm, cs = CORES_FLOR[tipo]
    miolo = AMAR if tipo in ("bran", "azul", "rosa") else cm
    pinta(g, mapa([".AB.", "ABCD", "BCDD", ".DD."], {"A": cl, "B": cm, "C": miolo, "D": cs},
                  x + dx, y + dy))


def buque_pequeno():
    """3 flores (amarela, branca e vermelha no alto) num fundo de folhas, embrulhadas em papel;
    cada cabeca anda no anel com uma fase propria, a folhagem muda de 4 em 4 quadros e um brilho
    passa; contorno 3e2731 uma vez so em volta de tudo (como o buque_grande)."""
    qs = []
    for q in range(N):
        g = vazio(16, 16)
        pinta(g, mapa(FUNDO_BUQUE[q // 4], VERDES, 2, 3))
        for tipo, x, y, fase in FLORES_BUQUE:
            _flor_do_buque(g, q, tipo, x, y, fase)
        pinta(g, mapa(EMBRULHO, {"K": PAPEL_L, "k": PAPEL}, 5, 9))
        contorno_geral(g)
        if 5 <= q <= 7:
            brilho(g, 13, 2, q, 5)
        qs.append(g)
    return qs
