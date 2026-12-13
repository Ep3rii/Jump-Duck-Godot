"""Mergulhado: pato deitado na horizontal, cabeca e bico a frente, pes batendo atras (pernada).
Desenhado direto em 16 (as mesmas pecas acabadas das outras tiras: contorno #262b44, olho
#181425 cercado de branco, bico 3x2 laranja com contorno #be4a2f, pes #feae34/#f77622)."""
from itertools import product

from pixelkit.canvas import Canvas
from pato16_partes.cores import MERGULHO_COR
from pato16_partes.grade import copia

MERGULHO_CORPO = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "........AAAA....",
    ".AA....ABBBBA...",
    ".ABAAAABBBBBA...",
    ".ABBBBBBBBCBADD.",
    ".ABBBBBBBBBBHHHD",
    ".ABBGGGGBBBBIIID",
    "..ABBBBGBBBBADD.",
    "...AAAAAAAAA....",
    "................",
    "................",
]
# pes: recolhidos embaixo da barriga -> meio -> esticados para tras e para baixo (o empurrao)
MERGULHO_PES = {
    "r": {13: "...FA", 14: "..AFEEA", 15: "...AAA"},
    "m": {12: "AFA", 13: "AEFA", 14: ".AA"},
    "b": {13: "AAAFA", 14: "AEEFA", 15: ".AAAA"},
}
MERGULHO_SEQ = "rrrrmmbbbbbbmmrr"  # 16 quadros: recolhe devagar, empurra e segura a pernada


def _pose_mergulho(pes):
    g = [list(r) for r in MERGULHO_CORPO]
    pixels_dos_pes = ((y, x, ch) for y, s in pes.items() for x, ch in enumerate(s) if ch != ".")
    for y, x, ch in pixels_dos_pes:
        g[y][x] = ch
    cv = Canvas(16, 16)
    for y, x in product(range(16), range(16)):
        if g[y][x] != ".":
            cv.px[y][x] = MERGULHO_COR[g[y][x]]
    return cv


def mergulhando():
    poses = {k: _pose_mergulho(pes) for k, pes in MERGULHO_PES.items()}
    return [copia(poses[c]) for c in MERGULHO_SEQ]
