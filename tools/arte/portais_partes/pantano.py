"""3. portal_pantano (fim do lago): arvores mortas em arco, musgo pendurado, vaga-lumes."""
import math
from itertools import product

from portais_partes.camada import Cam
from portais_partes.cores import FOLHA_CONT, MORTO, NOITE, PRETO, VERDE_ESC
from portais_partes.detalhes import chao_grama
from portais_partes.mascaras import arco, grossa
from portais_partes.medidas import N, TAU, VIZINHOS_4, onda
from portais_partes.quadro import hash_pixel, put, put_sobre, vazio

TRONCO_ESQ = [(12, 63), (14, 52), (12, 40), (15, 28), (19, 18), (25, 11), (32, 8)]
TRONCO_DIR = [(51, 63), (49, 52), (51, 41), (48, 29), (44, 19), (38, 12), (32, 8)]
RAIZES = (([(9, 63), (11, 59)], 1.2, 1), ([(17, 63), (15, 59)], 1.0, 1),
          ([(54, 63), (52, 59)], 1.2, 2), ([(46, 63), (48, 59)], 1.0, 2))
GALHOS = [((13, 36), (5, 30), (3, 24)), ((16, 25), (9, 19), (8, 13)), ((22, 14), (18, 7), (19, 3)),
          ((50, 37), (58, 31), (60, 25)), ((47, 24), (54, 18), (55, 12)), ((40, 12), (45, 6), (44, 2))]
NOS_DA_CASCA = ((13, 45), (13, 46), (50, 46), (50, 47), (14, 33), (49, 34))
MUSGOS = [(20, 16, 9, 0.0), (24, 12, 6, 0.3), (29, 9, 11, 0.55), (35, 9, 7, 0.2), (40, 13, 10, 0.75),
          (44, 18, 6, 0.45), (7, 21, 7, 0.9), (56, 20, 8, 0.1), (5, 31, 5, 0.6), (58, 32, 6, 0.35)]
VAGA_LUMES = [(9, 46, 3, 2, 0.0), (55, 48, 2, 3, 0.35), (31, 28, 4, 2, 0.6), (24, 40, 2, 2, 0.15),
              (41, 36, 3, 2, 0.8)]


def _pixel_do_breu(q, x, y):
    if 18 < y < 30 and (y < 27 or (x + y) % 2 == 0):
        put(q, x, y, "193c3e")                     # nevoa verde no alto
    if y < 55:
        return
    put(q, x, y, "193c3e")
    if y in (57, 59) and hash_pixel(x, y, 2) % 5 == 0:
        put(q, x, y, "265c42")                     # brilho fraco na agua parada


def _breu_la_dentro(q, f):
    """Breu do pantano, agua parada e um par de olhos amarelos piscando."""
    cena = arco(17, 46, 14, 63, 14)
    Cam(PRETO).add(cena, PRETO).pinta(q)
    for (x, y) in cena:
        _pixel_do_breu(q, x, y)
    for x in range(17, 47):
        put(q, x, 55, "265c42" if x % 3 else "193c3e")
    for x, y in product((21, 27, 38, 43), range(24, 55)):     # troncos la no fundo
        if (y + x) % 7:
            put(q, x, y, "193c3e")
    piscando = f in (9, 10)
    for ox in (34, 37):
        put(q, ox, 49, "193c3e" if piscando else "fee761")


def _arvores_mortas(q):
    """Tronco grosso embaixo, galhos se juntando em arco em cima."""
    arv = Cam(PRETO)
    for pts, parte in ((TRONCO_ESQ, 1), (TRONCO_DIR, 2)):
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
            r = max(1.0, 3.2 - i * 0.45)
            arv.add(grossa([(x0, y0), (x1, y1)], r), MORTO, parte)
    for pts, r, parte in RAIZES:
        arv.add(grossa(pts, r), MORTO, parte)
    for g in GALHOS:
        arv.add(grossa(list(g), 0), MORTO, 3)
        arv.add(grossa(list(g[:2]), 0.6), MORTO, 3)
    arv.pinta(q)
    for (x, y), _ in list(arv.px.items()):       # rachaduras da casca
        if hash_pixel(x, y, 11) % 11 == 0:
            put_sobre(q, x, y, NOITE)
    for (x, y) in NOS_DA_CASCA:
        put(q, x, y, NOITE)


def _musgo(q, t, x0, y0, n, fs):
    """Musgo pendurado de um galho (balanca)."""
    fio = set()
    for i in range(n):
        dx = round(onda(t, fs) * 1.3 * (i / n) ** 1.3)
        fio.add((x0 + dx, y0 + i))
        if i < n // 2:
            fio.add((x0 + 1 + dx, y0 + i))
    Cam(FOLHA_CONT).add(fio, ("3e8948", "3e8948", "265c42")).pinta(q)


def _vaga_lume(q, t, cx, cy, ax, ay, fs):
    """Vaga-lume em voltas, com o brilho pulsando."""
    x = cx + round(ax * math.cos(TAU * (t + fs)))
    y = cy + round(ay * math.sin(TAU * (2 * t + fs)))
    forte = onda(t, fs, 2) > -0.2
    put(q, x, y, "fee761" if forte else "feae34")
    if not forte:
        return
    for ox, oy in VIZINHOS_4:
        if q[y + oy][x + ox] in (None, PRETO, "193c3e", "265c42"):
            put(q, x + ox, y + oy, "f77622" if q[y + oy][x + ox] is None else "feae34")


def portal_pantano(f):
    t = f / N
    q = vazio()
    _breu_la_dentro(q, f)
    chao_grama(q, 0, 63, verde=VERDE_ESC)          # chao de lama com grama escura
    for x in range(14, 50):
        put(q, x, 61, "3e2731" if (x * 5) % 7 else "733e39")
        put(q, x, 62, "3e2731")
    _arvores_mortas(q)
    for (x0, y0, n, fs) in MUSGOS:
        _musgo(q, t, x0, y0, n, fs)
    for (cx, cy, ax, ay, fs) in VAGA_LUMES:
        _vaga_lume(q, t, cx, cy, ax, ay, fs)
    return q
