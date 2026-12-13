"""Amplia um sprite original do GameMaker e refaz o contorno de fora com 1 px (como no pato)."""
from itertools import product

from pixelkit.canvas import Canvas

MINIMO_DO_DESENHO = 12   # grupos com menos pixels sao brilhinhos soltos e saem
VIZINHOS_8 = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def refazer(src, x0, w, h, contorno, escala=2, sem_branco=False):
    """Como no pato: amplia o quadro original (x0..x0+w) e troca o contorno de fora, que
    ficaria grosso, por um novo de 1 px na mesma cor. Pixels soltos (brilhinhos) saem."""
    px = _leitor_do_quadro(src, x0, w, h, sem_branco)
    grupo = _grupos(px, w, h)
    soltos = {k for k, m in grupo.items() if len(m) < MINIMO_DO_DESENHO}
    g = _ampliado(px, w, h, soltos, contorno, escala)
    W, H = w * escala, h * escala
    cv = Canvas(W, H)
    for y, x in product(range(H), range(W)):
        if g[y][x] is not None:
            cv.px[y][x] = g[y][x]
        elif escala > 1 and _encosta_no_desenho(g, x, y, W, H):
            cv.px[y][x] = tuple(contorno[:3]) + (255,)
    return cv


def _leitor_do_quadro(src, x0, w, h, sem_branco):
    def px(x, y):
        c = src.px[y][x0 + x] if 0 <= x < w and 0 <= y < h else None
        if sem_branco and c is not None and min(c[:3]) > 240:
            return None  # o miolo branco do brilhinho
        return c
    return px


def _e_contorno(c, contorno):
    return c is not None and sum(abs(c[i] - contorno[i]) for i in range(3)) < 30


def _grupos(px, w, h):
    """Pixel -> lista dos membros do seu grupo (8-vizinhos), para achar os brilhinhos soltos."""
    grupo = {}
    for y, x in product(range(h), range(w)):
        if px(x, y) is None or (x, y) in grupo:
            continue
        _inunda(px, (x, y), grupo)
    return grupo


def _inunda(px, inicio, grupo):
    pilha, membros = [inicio], []
    grupo[inicio] = membros
    while pilha:
        cx, cy = pilha.pop()
        membros.append((cx, cy))
        vizinhos = [(cx + dx, cy + dy) for dx, dy in VIZINHOS_8]
        novos = [n for n in vizinhos if px(*n) is not None and n not in grupo]
        for n in novos:
            grupo[n] = membros
            pilha.append(n)


def _fica(px, x, y, soltos, contorno, escala):
    c = px(x, y)
    if c is None or (x, y) in soltos:
        return False
    viz = [px(x + dx, y + dy) for dx, dy in VIZINHOS_8 if dx or dy]
    if all(v is None for v in viz):
        return False  # pixel solto
    # contorno de fora: sera refeito fino
    return not (escala > 1 and _e_contorno(c, contorno) and any(v is None for v in viz))


def _ampliado(px, w, h, soltos, contorno, escala):
    W, H = w * escala, h * escala
    g = [[None] * W for _ in range(H)]
    for y, x in product(range(h), range(w)):
        if not _fica(px, x, y, soltos, contorno, escala):
            continue
        c = px(x, y)
        for dy, dx in product(range(escala), range(escala)):
            g[y * escala + dy][x * escala + dx] = c
    return g


def _encosta_no_desenho(g, x, y, W, H):
    return any(0 <= x + dx < W and 0 <= y + dy < H and g[y + dy][x + dx] is not None
               for dx, dy in VIZINHOS_4)
