"""Chave dourada (16 quadros 16x16): a chave especial (cabeca com rubi) girando e brilhando."""
import math

from torre_rei_partes.cores import BRANCO, ESCURECE, OURO, OURO_C, RUBI
from torre_rei_partes.mascaras import N, borda_fora, mapa, pinta, relevo, vazio

CHAVE = [
    "....GGG....",
    "..GGGGGGG..",
    ".GGGRRRGGG.",
    ".GGGERRGGG.",
    ".GGGRRSGGG.",
    "..GGGGGGG..",
    "....GGG....",
    "...GGGGG...",
    "....GGG....",
    "....GGG....",
    "....GGGGG..",
    "....GGG....",
    "....GGGGGG.",
    "....GGGGGG.",
]


def chave_dourada():
    base = mapa(CHAVE, 0, 0)
    return [_quadro_chave(base, f) for f in range(N)]


def _quadro_chave(base, f):
    ang = 2 * math.pi * f / N
    co = math.cos(ang)
    qd = vazio(16, 16)
    cel = _de_lado(base) if abs(co) < 0.25 else _girada(base, co)
    ouro = {p for p, ch in cel.items() if ch in "GB"}
    tudo = set(cel)
    pinta(qd, borda_fora(tudo), OURO_C)
    relevo(qd, ouro, OURO, todo=tudo)
    for p, ch in cel.items():
        if ch == "B":
            qd[p[1]][p[0]] = OURO[2] if co < 0 else OURO[1]
    # rubi pulsando
    nivel = 1 + round(1.2 * math.sin(2 * math.pi * f / N))
    for (x, y), ch in cel.items():
        if ch in "RES":
            i = {"E": 2, "R": 1, "S": 0}[ch] + nivel - 1
            qd[y][x] = RUBI[max(0, min(3, i))]
    if abs(co) < 0.6:                    # meio de lado: tudo um tom mais escuro
        for x, y in ouro:
            qd[y][x] = ESCURECE.get(qd[y][x], qd[y][x])
    _brilho(qd, ouro, f)
    return qd


def _de_lado(base):
    """De lado: uma tira fina."""
    cel = {}
    for (x, y), ch in base.items():
        cel[(7, y + 1)] = "G"
    for y in range(2, 7):
        cel[(8, y)] = "G"
    return cel


def _girada(base, co):
    cel = {}
    meia = abs(co) * 5.5
    for sx in range(16):
        d = (sx + 0.5 - 8.0)
        if abs(d) > meia + 0.01:
            continue
        u = 5.0 + d / co             # espelha quando esta de costas
        ui = int(math.floor(u + 0.5 - 0.5)) if co > 0 else int(math.floor(u))
        _coluna(cel, base, sx, max(0, min(10, ui)), co)
    return cel


def _coluna(cel, base, sx, ui, co):
    for y in range(14):
        ch = base.get((ui, y))
        if ch is None:
            continue
        if co < 0 and ch in "RES":
            ch = "B"         # as costas da cabeca: ouro, sem rubi
        cel[(sx, y + 1)] = ch


def _brilho(qd, ouro, f):
    """Faixa diagonal branca passando pela frente (quadros 14, 15, 0, 1, 2)."""
    fb = (f + 2) % N
    if fb > 4:
        return
    pos = fb * 4 - 2
    for x, y in ouro:
        if pos <= x + y - 6 <= pos + 1:
            qd[y][x] = BRANCO
