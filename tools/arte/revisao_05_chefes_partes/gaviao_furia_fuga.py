"""Furia (penas erissadas e paleta pulsando para o vermelho), fuga com a chave e as trocas de
paleta do clarao e do voo furioso."""
import math

from chefes_partes.desenho import remendo, vazio
from chefes_partes.gaviao_cores import G_CORPO
from chefes_partes.gaviao_pose import gaviao_pose
from pixelkit.paleta import hexc
from revisao_05_chefes_partes.cores import AMARELO, BRANCO, C_BICHO, OURO, VERM, VERM_L, VERM_S
from revisao_05_chefes_partes.gaviao_ajustes import fundo_corpo, perna
from revisao_05_chefes_partes.gaviao_voo import ANG_VOO, DY_VOO, K_VOO
from revisao_05_chefes_partes.grade import troca_paleta

FURIA_ANG = (84, 91, 79, 88, 76, 93, 81, 86, 74, 90, 83, 78, 89, 80, 94, 85)
FURIA_NIVEL = (0, 1, 2, 3, 3, 2, 1, 2, 3, 3, 3, 2, 1, 0, 1, 2)
F1 = {hexc("ead4aa"): VERM_L, hexc("e8b796"): VERM_L, hexc("e4a672"): VERM_L}
F2 = {**F1, hexc("b86f50"): hexc("be4a2f"), hexc("c28569"): hexc("be4a2f")}
F3 = {**F2, hexc("e4a672"): VERM, hexc("733e39"): VERM_S, hexc("be4a2f"): VERM}
FURIA_MAPAS = ({}, F1, F2, F3)
CLARAO = {hexc("b86f50"): AMARELO, hexc("c28569"): AMARELO, hexc("e4a672"): BRANCO,
          hexc("e8b796"): BRANCO, hexc("ead4aa"): BRANCO, hexc("733e39"): OURO,
          hexc("be4a2f"): OURO, hexc("fee761"): BRANCO, hexc("feae34"): BRANCO}
# chave dourada pendurada (mapa de cor; contorno 3e2731 posto em volta)
CHAVE = [".YY.",
         "YRrY",
         "YrrY",
         ".YY.",
         "..Y.",
         "..Y.",
         ".YY.",
         "..Y.",
         ".YY."]
CHAVE_COR = {"Y": OURO, "R": VERM_L, "r": VERM}
FUGA_BICO = (0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 0)


def _espinho(cv, x, top, h):
    for t in range(1, h + 1):
        if vazio(cv, x, top - t):
            cv.px[top - t][x] = G_CORPO if t < h else C_BICHO
            cv.part[top - t][x] = "corpo"


def g_furia(i, nivel):
    """Asas no alto tremendo, bico aberto, penas erissadas na nuca e nas costas (espinhos de
    1x2 / 1x3 saindo do topo da silhueta; a fileira alterna) e a paleta pulsando para o
    vermelho (desenhada, nao tingida)."""
    cv = gaviao_pose(nivel, FURIA_ANG[i], dy=(0, -1, 0, 1)[i % 4], dx=(0, 1, -1, 1, 0, -1, 1, -1)[i % 8],
                     grito=True, cabeca=(35, 18 - (i % 2)))
    alterna = i % 2
    for n, x in enumerate(range(14 + alterna, 36, 3)):
        top = next((y for y in range(cv.h) if cv.px[y][x] is not None), None)
        if top is None or top < 4:
            continue
        _espinho(cv, x, top, 2 + ((n + i) % 2))
    return troca_paleta(cv, FURIA_MAPAS[FURIA_NIVEL[i]])


def _chave(pts, kx, yk, i):
    celulas = ((r, c, chv) for r, linha in enumerate(CHAVE) for c, chv in enumerate(linha))
    for r, c, chv in celulas:
        if chv in CHAVE_COR:
            pts[(kx - 1 + c, yk + r)] = CHAVE_COR[chv]
    pts[(kx - 1, yk)] = AMARELO  # brilho no alto da argola
    if i % 8 in (2, 3):  # rubi cintilando
        pts[(kx + 1, yk + 1)] = BRANCO


def g_fuga(i, nivel):
    """Voo subindo (bico para cima) com a chave dourada nas garras, balancando; ri de bico aberto."""
    a = ANG_VOO[(i + 2) % 16] + 4
    cv = gaviao_pose(nivel, a, dy=-5 + DY_VOO[i], k_asa=K_VOO[(i + 2) % 16], patas="nenhuma",
                     rot=-10, bico_aberto=bool(FUGA_BICO[i]), ang_longe=ANG_VOO[(i + 1) % 16] + 12)
    bal = int(round(1.4 * math.sin(2 * math.pi * i / 16.0)))
    pts = {}
    hx = 25
    top = fundo_corpo(cv, hx) or 33
    kx = hx + bal  # coluna da argola
    perna(pts, hx, top - 1, kx, top + 2, dedos_frente=1)
    _chave(pts, kx, top + 3, i)
    remendo(cv, pts, C_BICHO, por_cima=False)
    return cv
