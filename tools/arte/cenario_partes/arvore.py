"""Arvore do cenario: tronco (com a parte atras da copa) e copa com tufos e macas."""
from itertools import product

from cenario_partes.cores import CONTORNO_COPA, ESC_MADEIRA
from cenario_partes.retoque16 import amplia2, brilho_solto, em16
from estilo import Desenho, P

COPA_BOLAS = [(80, 70, 62, 56), (40, 94, 34, 30), (120, 94, 34, 30), (54, 42, 38, 30),
              (108, 46, 36, 28), (80, 112, 44, 22)]
COPA_TUFOS = [(52, 62, 22, 18), (104, 70, 24, 18), (78, 34, 20, 14), (34, 98, 16, 12),
              (118, 104, 18, 12), (76, 96, 22, 14)]
MACAS = [(38, 80), (64, 54), (98, 40), (120, 82), (86, 100), (54, 110), (108, 116)]
MACA_DESENHO = [".RR.", "RRRR", "RRRS", ".SS."]


def arvore_tronco(s=1.0):
    """Tronco (com a parte que fica atras da copa). s = tamanho (1 = arvore grande)."""
    W, H = int(160 * s), int(224 * s)
    d = Desenho(W, H)
    k = lambda v: int(round(v * s))  # noqa: E731
    cx = W // 2
    d.poli([(cx - k(22), H), (cx - k(14), H - k(20)), (cx - k(10), H - k(40)), (cx - k(10), k(96)),
            (cx + k(10), k(96)), (cx + k(10), H - k(40)), (cx + k(14), H - k(20)), (cx + k(22), H)],
           P["madeira"], "tronco")
    # galhos entrando na copa
    d.poli([(cx - k(10), k(132)), (cx - k(34), k(100)), (cx - k(26), k(96)), (cx - k(4), k(120))],
           P["madeira"], "tronco")
    d.poli([(cx + k(10), k(138)), (cx + k(32), k(108)), (cx + k(24), k(104)), (cx + k(4), k(126))],
           P["madeira"], "tronco")
    d.sombra("tronco", P["madeira_sombra"], dx=max(3, k(7)), dy=0)
    # dx minimo 4 na grade de 32: com 2 a luz vira 1 px e o contorno refeito a engole (tronco jovem)
    d.luz("tronco", P["madeira_luz"], dx=max(4, k(4)), dy=0)
    # no da madeira
    if s >= 0.9:
        d.elipse(cx - 1, H - 58, 4, 5, P["madeira_sombra"], so=["tronco"])
        d.elipse(cx - 1, H - 58, 2, 3, P["madeira"], so=["tronco"])
    d.contorno(ESC_MADEIRA)
    return d


def _meia_lua(cv, pontos, W, H):
    for x, y in pontos:
        if 0 <= x < W and 0 <= y < H and cv.part[y][x] == "copa" and cv.px[y][x] == P["folha"]:
            cv.px[y][x] = P["folha_sombra"]


def _tufos(cv, s, W, H):
    """Cada tufo e uma bola com a meia-lua de sombra embaixo/direita (volume das folhas)."""
    for cx, cy, rx, ry in COPA_TUFOS:
        fora = set(cv.mask_ellipse(cx * s, cy * s, rx * s, ry * s))
        dentro = set(cv.mask_ellipse((cx - 5) * s, (cy - 6) * s, rx * s, ry * s))
        _meia_lua(cv, fora - dentro, W, H)


def _macas(cv, s):
    pontos = [(i, j, ch) for j, row in enumerate(MACA_DESENHO) for i, ch in enumerate(row) if ch != "."]
    for ax, ay in MACAS:
        x, y = int(ax * s), int(ay * s)
        if cv.part[y][x] != "copa":
            continue
        for i, j, ch in pontos:
            cv.px[y + j][x + i] = P["vermelho"] if ch == "R" else P["vermelho_sombra"]
        cv.px[y + 1][x + 1] = P["vermelho_luz"]


def arvore_copa(s=1.0, macas=True):
    W, H = int(160 * s), int(224 * s)
    d = Desenho(W, H)
    for cx, cy, rx, ry in COPA_BOLAS:
        d.elipse(cx * s, cy * s, rx * s, ry * s, P["folha"], "copa")
    d.sombra("copa", P["folha_sombra"], dx=max(5, int(12 * s)), dy=max(6, int(14 * s)))
    d.luz("copa", P["folha_luz"], dx=max(4, int(9 * s)), dy=max(4, int(9 * s)))
    _tufos(d.cv, s, W, H)
    if macas:
        _macas(d.cv, s)
    d.contorno(ESC_MADEIRA)
    return d


def _troca_lado_da_sombra(cv, luz, som, esc):
    """Claro do lado da sombra que deve virar sombra (ver copa16)."""
    xs = [x for y in range(cv.h) for x in range(cv.w) if cv.px[y][x] is not None]
    ys = [y for y in range(cv.h) for x in range(cv.w) if cv.px[y][x] is not None]
    mx, my = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    troca = []
    for y, x in product(range(cv.h), range(cv.w)):
        if cv.px[y][x] != luz:
            continue
        if x > mx and esc in (cv.get(x + 1, y), cv.get(x + 2, y)):
            troca.append((x, y))
        elif y > my and esc in (cv.get(x, y + 1), cv.get(x, y + 2)):
            troca.append((x, y))
        elif x > mx and cv.get(x - 1, y) == som and cv.get(x + 1, y) == som:
            troca.append((x, y))  # fiapo claro de 1 px entre duas sombras
    return troca


def copa16(d):
    """Copa em 16x16 sem brilho solto do lado da sombra: (1) pixel claro quase sem vizinho
    claro e encostado na sombra vira sombra (repete ate parar); (2) na metade direita/de baixo,
    claro a ate 2 px do contorno (para a direita/para baixo) vira sombra, para a borda da
    sombra ir inteira ate o contorno (luz de cima/esquerda), sem fiapo claro de 1 px entre
    duas sombras."""
    cv, cor = em16(d.cv)
    luz, som, esc = cor(P["folha"]), cor(P["folha_sombra"]), cor(CONTORNO_COPA)
    brilho_solto(cv, luz, som, esc)
    for x, y in _troca_lado_da_sombra(cv, luz, som, esc):
        cv.px[y][x] = som
    brilho_solto(cv, luz, som, esc)
    return amplia2(cv)
