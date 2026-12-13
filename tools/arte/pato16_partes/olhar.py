"""Olhando para cima / para baixo: o corpo do pato parado e a cabeca redesenhada em 16 (mesmas
pecas: contorno #262b44, olho #181425 cercado de branco, bico laranja com contorno #be4a2f).
Cada tira: 2 quadros de virada (meio caminho), a pose segurada, uma piscada e de novo a pose;
toca uma vez e para no ultimo quadro enquanto o jogador segura CIMA/BAIXO."""
from pato16_partes.cores import MERGULHO_COR
from pato16_partes.grade import copia, piscando
from pato16_partes.parado import base_parado

OLHAR_CABECA = {
    "cima_meio": [
        "........AAAA....",
        ".......ABBBBA...",
        ".......ABBBBADD.",
        ".......ABBCBHHHD",
        ".......ABBBBIIID",
        ".......ABBBBADD.",
        "AAAAAAABBBGA....",
    ],
    "cima": [
        "........AAAADD..",
        ".......ABBBBHHD.",
        ".......ABBCBHID.",
        ".......ABBBBIDD.",
        ".......ABBBBA...",
        ".......ABBBBA...",
        "AAAAAAABBBGA....",
    ],
    "baixo_meio": [
        "........AAAA....",
        ".......ABBBBA...",
        ".......ABBBBA...",
        ".......ABBBBA...",
        ".......ABBCBADD.",
        ".......ABBBBHHHD",
        "AAAAAAABBBGAIIID",
        "ABBBBBBBBBGADD..",
    ],
    "baixo": [
        "................",
        "........AAAA....",
        ".......ABBBBA...",
        ".......ABBBBA...",
        ".......ABBBBA...",
        ".......ABBCBADD.",
        "AAAAAAABBBGAHHD.",
        "ABBBBBBBBBGAHID.",
        "ABBBBBBBBBBAIID.",
        "ABBBBBBBBBBADD..",
    ],
}
OLHAR_SEQ = "mmpppppppfpppppp"  # m = virando, p = pose, f = piscada
COLUNA_DA_CABECA = 7


def olhar_pose(nome):
    """So a coluna da cabeca/bico (x >= 7) e as linhas do corpo que a cabeca cobre mudam."""
    cv = copia(base_parado())
    desenho = ((y, x, ch) for y, linha in enumerate(OLHAR_CABECA[nome]) for x, ch in enumerate(linha))
    for y, x, ch in desenho:
        if x < COLUNA_DA_CABECA and y < 6:
            cv.px[y][x] = None if ch == "." else MERGULHO_COR[ch]
        elif ch != ".":
            cv.px[y][x] = MERGULHO_COR[ch]
        elif x >= COLUNA_DA_CABECA:
            cv.px[y][x] = None
    return cv


def olhando(lado):
    meio, pose = olhar_pose(lado + "_meio"), olhar_pose(lado)
    pisc = piscando(pose)
    return [copia({"m": meio, "p": pose, "f": pisc}[c]) for c in OLHAR_SEQ]
