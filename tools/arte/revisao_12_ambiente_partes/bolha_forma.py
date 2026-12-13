"""Forma e pintura de uma bolha (contorno, anel de luz, miolo vazado) e pingos do estouro."""
import math
from itertools import product

from revisao_12_ambiente_partes.cores import BRANCO, CIANO, CONT_B
from revisao_12_ambiente_partes.grade import TAU, put, rd


def forma_bolha(lado, sx=0, sy=0):
    """Pontos de uma bolha de 'lado' px (com o contorno), achatada em sx/sy px."""
    w, h = lado + sx, lado - sy
    if lado == 3 and sx == 0 and sy == 0:
        return {(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)}
    pts = set()
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    rx, ry = w / 2.0, h / 2.0
    for y, x in product(range(h), range(w)):
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= (1.18 if lado == 5 else 1.0):
            pts.add((x, y))
    return pts


def borda(pts):
    return {(x, y) for (x, y) in pts
            if any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def pinta_bolha(g, pts, ox, oy, brilho_ang, vazada=True):
    """Contorno 124e89 na borda; dentro, anel branco do lado da luz e ciano do outro; o meio da
    bolha grande fica vazado (aparece a agua atras)."""
    b1 = borda(pts)
    dentro = pts - b1
    b2 = borda(dentro) if dentro else set()
    meio = dentro - b2
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    for (x, y) in b1:
        put(g, ox + x, oy + y, CONT_B)
    for (x, y) in b2:
        a = math.atan2(y - cy, x - cx)
        luz = math.cos(a - brilho_ang)
        put(g, ox + x, oy + y, BRANCO if luz > 0.35 else CIANO)
    if not vazada:
        for (x, y) in meio:
            put(g, ox + x, oy + y, CIANO)
    elif meio:
        # um brilho solto no miolo, andando com o angulo
        mx, my = min(meio, key=lambda p: math.cos(math.atan2(p[1] - cy, p[0] - cx) - brilho_ang) * -1
                     if p != (cx, cy) else 0)
        put(g, ox + mx, oy + my, BRANCO)


def gotas(g, cx, cy, k, n, raio, cores, queda=0.0, fase=0.35):
    for i in range(n):
        a = TAU * i / n + fase
        x = cx + math.cos(a) * raio
        y = cy + math.sin(a) * raio * 0.9 + queda
        put(g, rd(x), rd(y), cores[i % len(cores)])
