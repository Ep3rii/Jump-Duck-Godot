"""Grade de caracteres na escala do jogo: criar, carimbar linhas, pontos, tracos ligados e o
desenho final pelo render() do animais (contorno da familia 'bicho')."""
from animais_partes.mapa import render
from pixelkit.contorno import CONTORNO

CONT = "#" + CONTORNO


def nova(w, h):
    return [["."] * w for _ in range(h)]


def _carimba_celula(g, x, y, ch, so_vazio):
    if ch == "." or not (0 <= x < len(g[0]) and 0 <= y < len(g)):
        return
    if so_vazio and g[y][x] != ".":
        return
    g[y][x] = "." if ch == "_" else ch


def carimba(g, x0, y0, rows, so_vazio=False):
    """Copia 'rows' na grade: '.' nao mexe, '_' apaga, o resto pinta. so_vazio: so onde esta vazio."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            _carimba_celula(g, x0 + dx, y0 + dy, ch, so_vazio)


def pontos(g, lista, ch, so_vazio=False):
    H, W = len(g), len(g[0])
    for x, y in lista:
        if 0 <= x < W and 0 <= y < H and (not so_vazio or g[y][x] == "."):
            g[y][x] = ch


def liga(pts):
    """Traco de 1 px ligado por lado (sem degrau so na diagonal, que viraria pixel solto)."""
    out = []
    for p in pts:
        q = out[-1] if out else None
        if q is not None and abs(p[0] - q[0]) == 1 and abs(p[1] - q[1]) == 1:
            out.append((q[0], p[1]))
        out.append(p)
    return out


def fecha(g):
    return ["".join(r) for r in g]


def desenha(grade, cores, linhas=""):
    return render(grade, cores, CONT, linhas)
