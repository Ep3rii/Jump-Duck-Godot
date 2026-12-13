"""Sprites originais do GameMaker (tools/arte/originais/spr_player*.png, quadros de 32x32 com
origem 16,23) refeitos na categoria "plana crocante": dobra o quadro (grade 64), tira o contorno
de fora, arredonda os degraus de 2 px, refaz o contorno de 1 px e encaixa todos os quadros no
mesmo ponto do pato parado aprovado."""
import os
from itertools import product

from pixelkit.canvas import Canvas
from pixelkit.leitura import load_png
from pato_partes.cores import GRAY, OUTLINE, VIZINHOS_4, WHITE

PARTES = os.path.dirname(os.path.abspath(__file__))
SPR = os.path.join(os.path.dirname(PARTES), "originais")  # sprites originais (referencia)

# animacao -> (sprite original, quadros, fps no jogo)
ANIMS = {
    "parado": ("spr_playerAnima", 3, 3.0),
    "correndo": ("spr_playerCorrendo", 4, 10.0),
    "pulando": ("spr_playerPulando", 2, 10.0),
    "dano": ("spr_playerDano", 4, 24.0),
    "morte": ("spr_playerMorte", 4, 24.0),
}
CORPO_BRANCO = {WHITE, GRAY}
DIAGONAIS = ((-1, -1), (1, -1), (-1, 1), (1, 1))


def frame(sheet, i):
    c = Canvas(32, 32)
    for y, x in product(range(32), range(32)):
        c.px[y][x] = sheet.px[y][i * 32 + x]
    return c


def original(nome):
    return load_png(os.path.join(SPR, nome + ".png"))


def _cheio(g, x, y, W, H):
    return 0 <= x < W and 0 <= y < H and g[y][x] is not None


def _canto_de_fora(g, x, y, sx, sy, W, H):
    """Ponta de um degrau de 2 px (so no corpo branco/cinza-claro). A ponta da cauda (canto de
    cima/esquerda, na parte de tras do pato) fica viva."""
    def full(px, py):
        return _cheio(g, px, py, W, H)
    return (not full(x + sx, y) and not full(x, y + sy) and not full(x + sx, y + sy)
            and full(x - sx, y) and full(x, y - sy) and full(x - sx, y - sy)
            and full(x - 2 * sx, y) and full(x, y - 2 * sy)
            and g[y][x] in CORPO_BRANCO
            and not (sx < 0 and sy < 0 and x < 24))


def _dente_de_dentro(g, x, y, sx, sy, W, H):
    def full(px, py):
        return _cheio(g, px, py, W, H)
    return (full(x + sx, y) and full(x, y + sy) and full(x + sx, y + sy)
            and not full(x - sx, y) and not full(x, y - sy)
            and g[y][x + sx] in CORPO_BRANCO and g[y + sy][x] in CORPO_BRANCO)


def smooth_edges(g, W, H):
    """Arredonda cantos de fora dos degraus de 2 px e preenche os dentes de dentro (so na
    borda, so no corpo branco/cinza-claro)."""
    out = [r[:] for r in g]
    for y, x, (sx, sy) in product(range(H), range(W), DIAGONAIS):
        cheio = _cheio(g, x, y, W, H)
        if cheio and _canto_de_fora(g, x, y, sx, sy, W, H):
            out[y][x] = None
        elif not cheio and _dente_de_dentro(g, x, y, sx, sy, W, H):
            out[y][x] = g[y][x + sx]
    return out


def rebuild(fr):
    """Quadro original 32x32 -> grade 64x64 com contorno novo de 1 px (sem recortar)."""
    w = h = 32

    def empty(x, y):
        return not (0 <= x < w and 0 <= y < h) or fr.px[y][x] is None

    W, H = 64, 64
    inner = [[None] * W for _ in range(H)]
    for y, x in product(range(h), range(w)):
        c = fr.px[y][x]
        if c is None:
            continue
        if c == OUTLINE and any(empty(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            continue  # contorno de fora: sai
        for dy, dx in product((0, 1), (0, 1)):
            inner[y * 2 + dy][x * 2 + dx] = c
    inner = smooth_edges(inner, W, H)
    out = [r[:] for r in inner]
    for y, x in product(range(H), range(W)):
        if inner[y][x] is None and any(_cheio(inner, x + dx, y + dy, W, H) for dx, dy in VIZINHOS_4):
            out[y][x] = OUTLINE
    return out


def bbox(g):
    ys = [y for y in range(64) if any(g[y])]
    xs = [x for x in range(64) if any(g[y][x] for y in range(64))]
    return min(xs), min(ys), max(xs), max(ys)


def registration():
    """Deslocamento que leva a grade 64 do quadro 0 do pato parado ao lugar aprovado na grade
    de 32 (centralizado, contorno de baixo na ultima linha)."""
    idle = rebuild(frame(original("spr_playerAnima"), 0))
    x0, y0, x1, y1 = bbox(idle)
    ox = (32 - (x1 - x0 + 1)) // 2
    oy = 31 - (y1 - y0)
    return ox - x0, oy - y0


def to_grid32(g, dx, dy):
    cv = Canvas(32, 32)
    for y, x in product(range(64), range(64)):
        if g[y][x] is not None:
            cv.set(x + dx, y + dy, g[y][x])
    return cv


def upscale(src, f):
    out = Canvas(src.w * f, src.h * f)
    out.blit(src, 0, 0, f)
    return out


def parado_aprovado():
    """Quadro 0 do pato parado refeito e encaixado na grade de 32."""
    dx, dy = registration()
    return to_grid32(rebuild(frame(original("spr_playerAnima"), 0)), dx, dy)


def build(anim):
    name, n, fps = ANIMS[anim]
    sheet = original(name)
    dx, dy = registration()
    frames = [to_grid32(rebuild(frame(sheet, i)), dx, dy) for i in range(n)]
    return frames, fps
