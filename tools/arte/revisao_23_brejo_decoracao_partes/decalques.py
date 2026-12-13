"""Decalques 8x8 do brejo (capim, broto de junco e os estaticos) e a folha deles."""
import math

from PIL import Image
from revisao_23_brejo_decoracao_partes.cores import (AGUA, AGUA_ESC, AGUA_LUZ, CREME, MADEIRA,
                                                     MADEIRA_CLARA, MADEIRA_ESC, MADEIRA_LUZ, N,
                                                     TAU, VERDE, VERDE_ESC)
from revisao_23_brejo_decoracao_partes.grade import G, distintos, tira


def capim(f):
    g = G(8, 8)
    for xb, alto, fase in ((2, 5, 0), (4, 6, 1), (5, 4, 3)):
        s = math.sin(TAU * (f + fase) / 16.0)
        for k in range(alto):
            dx = int(round(s * (k / alto) * 1.4)) if k > 1 else 0
            g.put(xb + dx, 7 - k, VERDE if k % 2 else VERDE_ESC)
    g.put(3, 7, VERDE_ESC)
    return g


def broto_junco(f):
    """Broto de junco com a pontinha marrom e duas folhas curtas, cada haste no seu tempo."""
    g = G(8, 8)
    for xb, alto, alta, fase in ((4, 7, True, 0), (2, 4, False, 2), (6, 3, False, 6)):
        s = math.sin(TAU * (f + fase) / 16.0)
        for k in range(alto):
            dx = int(round(s * (k / alto) * 1.5)) if k > 1 else 0
            cor = (VERDE if k < 5 else MADEIRA) if alta else VERDE_ESC
            g.put(xb + dx, 7 - k, cor)
    return g


def _cogumelinho():
    g = G(8, 8)
    for y in (5, 6, 7):
        g.put(4, y, CREME)
    for x in (2, 3, 4, 5, 6):
        g.put(x, 4, MADEIRA_LUZ)
    for x in (3, 4, 5):
        g.put(x, 3, MADEIRA_CLARA)
    return g


def _pocinha():
    g = G(8, 8)
    for x in range(1, 7):
        g.put(x, 7, AGUA_ESC)
    for x in range(2, 6):
        g.put(x, 6, AGUA)
    g.put(3, 6, AGUA_LUZ)
    return g


def _raiz_saindo_do_chao():
    g = G(8, 8)
    for x, y in ((1, 7), (2, 6), (3, 5), (4, 5), (5, 6), (6, 7)):
        g.put(x, y, MADEIRA_LUZ)
    for x, y in ((2, 7), (3, 6), (4, 6), (5, 7)):
        g.put(x, y, MADEIRA_ESC)
    return g


def _pedra_molhada():
    g = G(8, 8)
    for x in range(2, 7):
        g.put(x, 7, AGUA)
    for x in range(3, 6):
        g.put(x, 6, AGUA_LUZ if x == 3 else AGUA)
    g.put(5, 5, VERDE)
    g.put(4, 5, VERDE_ESC)
    return g


def estaticos():
    return [_cogumelinho(), _pocinha(), _raiz_saindo_do_chao(), _pedra_molhada()]


def decalques():
    linhas = [[capim(f) for f in range(N)], [broto_junco(f) for f in range(N)], estaticos()]
    out = Image.new("RGBA", (8 * N, 8 * len(linhas)), (0, 0, 0, 0))
    for i, gs in enumerate(linhas):
        out.paste(tira(gs), (0, i * 8))
    for i, gs in enumerate(linhas[:2]):
        assert distintos(gs) == N, ("decalques linha", i, distintos(gs))
    return out
