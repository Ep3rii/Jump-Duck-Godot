"""Corrida redesenhada na grade de 32: o corpo do pato parado aprovado (sem os pes) olhando para a
frente, com pernas curtas e grossas e pes gordinhos posicionados por quadro (RUN_CYCLE)."""
from itertools import product

from pixelkit.canvas import Canvas
from pato_partes.cores import OUTLINE, VIZINHOS_4, WHITE, YELLOW, YELLOW_BACK, YELLOW_DARK
from pato_partes.reconstrucao import parado_aprovado

# por quadro: (dx_frente, ergue_frente, dx_tras, ergue_tras, balanco_do_corpo)
RUN_CYCLE = [
    (4, 0, -4, 0, 0),    # contato: pe da frente na frente, o de tras atras
    (2, 0, -3, 2, 0),
    (0, 0, -1, 3, -1),   # passagem: corpo sobe
    (-2, 0, 2, 2, -1),
    (-4, 0, 4, 0, 0),    # contato trocado
    (-3, 2, 2, 0, 0),
    (-1, 3, 0, 0, -1),
    (2, 2, -2, 0, -1),
]
HIP_X = 13
LEG_TOP = 25  # primeira linha abaixo da barriga


def idle_body():
    """Corpo e cabeca do pato parado aprovado (grade 32), sem os pes."""
    g = parado_aprovado()
    body = Canvas(32, 32)
    for y, x in product(range(LEG_TOP), range(32)):
        body.px[y][x] = g.px[y][x]
    return body


def foot_pixels(dx, lift, bob):
    """Perna curta e grossa (3 px) do quadril ate o pe; pe de 6x3 com o dedo para a frente
    (pes gordinhos, como no original). Erguido, o pe fica colado na barriga."""
    hx = HIP_X + dx
    bottom = 30 - lift            # ultima linha do miolo do pe
    top = LEG_TOP + bob
    px = set()
    for y, x in product(range(top, bottom - 2), range(hx, hx + 3)):
        px.add((x, y))
    for y, x in product(range(bottom - 2, bottom + 1), range(hx - 1, hx + 5)):
        px.add((x, y))
    return px, bottom


def _pinta_pe(cv, body_px, dx, lift, bob, col, col_shade):
    px, bottom = foot_pixels(dx, lift, bob)
    px -= body_px
    ring = set()
    for (x, y), (vx, vy) in product(px, VIZINHOS_4):
        nx, ny = x + vx, y + vy
        if (nx, ny) not in px and (nx, ny) not in body_px:
            ring.add((nx, ny))
    for (x, y) in ring:
        if 0 <= x < 32 and 0 <= y < 32:
            cv.set(x, y, OUTLINE)
    for (x, y) in px:
        # sombra: perna e parte de tras do pe no tom escuro
        shade = col_shade if (y < bottom - 2 or x <= HIP_X + dx) else col
        cv.set(x, y, shade)


def run_frame(body, cyc):
    dxf, lf, dxb, lb, bob = cyc
    cv = Canvas(32, 32)
    # corpo (com o balanco)
    for y, x in product(range(32), range(32)):
        c = body.px[y][x]
        if c is not None:
            cv.set(x, y + bob, c)
    body_px = {(x, y) for y in range(32) for x in range(32) if cv.px[y][x] is not None}
    for dx, lift, col, col_shade in ((dxb, lb, YELLOW_BACK, YELLOW_BACK), (dxf, lf, YELLOW, YELLOW_DARK)):
        _pinta_pe(cv, body_px, dx, lift, bob, col, col_shade)
    # contorno de baixo da barriga onde nao ha perna
    for (x, y) in list(body_px):
        c = cv.px[y][x]
        if c is not None and c != OUTLINE and (y + 1 < 32) and cv.px[y + 1][x] is None:
            cv.set(x, y + 1, OUTLINE)
    return cv


def look_forward(body):
    """Correndo ele olha para a frente (como na corrida original): fica so o olho perto do bico;
    o pontinho de tras vira branco."""
    b = Canvas(32, 32)
    for y, x in product(range(32), range(32)):
        b.px[y][x] = body.px[y][x]
    eyes = [(x, y) for y in range(4, 12) for x in range(12, 24)
            if body.px[y][x] == OUTLINE and all(body.px[y + dy][x + dx] is not None
                                                for dx in (-1, 0, 1) for dy in (-1, 0, 1))]
    if not eyes:
        return b
    cut = (min(x for x, _ in eyes) + max(x for x, _ in eyes)) / 2.0
    for x, y in eyes:
        if x < cut:
            b.px[y][x] = WHITE
    return b
