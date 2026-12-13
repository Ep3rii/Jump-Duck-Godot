"""Blocos de 16x16 do tileset (4 colunas x 10 linhas, mesmos indices do auto-tile)."""
from revisao_19_brejo_tiles_partes.cores import FLOR, GRAMA, hx

T = 16


def bloco(i):
    return (i % 4) * T, (i // 4) * T


def coluna_de_grama(im, x0, y0, x):
    """[y] da faixa de grama do topo da coluna x do bloco: do primeiro pixel opaco enquanto for
    grama/flor. Vazio se a coluna nao comeca em grama."""
    out = []
    for y in range(T):
        p = im.getpixel((x0 + x, y0 + y))
        if p[3] == 0 and out:
            break
        if p[3] == 0:
            continue
        if hx(p) not in GRAMA and hx(p) not in FLOR:
            break
        out.append(y)
    return out


def topo_do_bloco(im, i, x):
    """Primeira linha opaca da coluna x do bloco (16 = vazia)."""
    x0, y0 = bloco(i)
    for y in range(T):
        if im.getpixel((x0 + x, y0 + y))[3]:
            return y
    return T
