"""Formas do trono (48x48), simetricas pelo meio: penas das asas, encosto, painel capitone,
crista com joia, bracos, almofada, base, placa e degrau."""
import math
from itertools import product

from torre_rei_partes.mascaras import borda_fora, mapa

TW = 48


def sim(pts):
    return set(pts) | {(TW - 1 - x, y) for x, y in pts}


# penas da asa esquerda (ponta, base): capsulas que abrem para cima e para fora do encosto;
# a de cima fica na frente (desenhada por ultimo)
PENAS = [((2, 3), (17, 10)), ((1, 9), (17, 14)), ((2, 15), (17, 18)), ((6, 20), (17, 22))]


def capsula(a, b, r):
    (ax, ay), (bx, by) = a, b
    pts = set()
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    for y, x in product(range(min(ay, by) - 3, max(ay, by) + 4), range(min(ax, bx) - 3, max(ax, bx) + 4)):
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L2))
        if math.hypot(x - (ax + t * (bx - ax)), y - (ay + t * (by - ay))) <= r:
            pts.add((x, y))
    return pts


def _encosto():
    encosto = set()
    for y in range(3, 35):
        meia = {3: 3, 4: 5, 5: 7, 6: 8}.get(y, 9)
        encosto.update((x, y) for x in range(24 - meia, 24 + meia))
    return encosto


PENAS_MASCARA = [capsula(a, b, 1.6) for a, b in PENAS]
ENCOSTO = _encosto()
PAINEL = {(x, y) for x in range(19, 29) for y in range(12, 29)}
PAINEL_ARO = borda_fora(PAINEL)
CRISTA = mapa([
    "..OOOO..",
    ".OOOOOO.",
    "OOOJJOOO",
    "OOJJJJOO",
    ".OOJJOO.",
    "..OOOO..",
], 20, 0)
CRISTA_O = set(CRISTA)
JOIA1 = {p for p, ch in CRISTA.items() if ch == "J"}
BRACO = {(x, y) for x in range(8, 15) for y in range(25, 43)}
BRACO_TAMPA = {(x, y) for x in range(7, 16) for y in range(21, 25)} - {(7, 21), (15, 21)}
ALMOFADA = {(x, y) for x in range(15, 33) for y in range(28, 33)} - {(15, 28), (32, 28)}
BASE = {(x, y) for x in range(15, 33) for y in range(33, 43)}
DEGRAU = {(x, y) for x in range(5, 43) for y in range(43, 47)}
PLACA = {(x, y) for x in range(21, 27) for y in range(36, 41)} - {(21, 36), (26, 36), (21, 40), (26, 40)}
JOIA2 = {(23, 37), (24, 37), (23, 38), (24, 38), (23, 39), (24, 39)}
