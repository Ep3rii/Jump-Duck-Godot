"""Onde cabe o pilar falso da pena numa cena feita fora do gerar.py: 3 colunas de chao cheio com
3 linhas livres em cima (em todas as camadas solidas) e nenhum objeto da cena no caminho."""
import itertools
import re

import cena_util as cu

LADO = 3
PIVOS_SEM_CONFLITO = ("Decoracao", "Animais")  # enfeites e bichos ficam atras do pilar


def solidos(s):
    """Celulas ocupadas de todas as camadas TileMapLayer do grupo solid_tiles."""
    ocupadas = set()
    for nome in re.findall(r'\[node name="([^"]+)" type="TileMapLayer"[^\]]*solid_tiles', s):
        ocupadas |= set(cu.celulas(s, nome)[2])
    return ocupadas


def objetos(s):
    """Posicoes (x, y) dos nos com posicao, fora dos enfeites."""
    out = []
    for m in re.finditer(r'\[node name="[^"]+"[^\]]*parent="([^"]+)"[^\]]*\]\n((?:[^\[\n][^\n]*\n)*)', s):
        p = re.search(r"position = Vector2\(([-\d.]+), ([-\d.]+)\)", m.group(2))
        if p and m.group(1) not in PIVOS_SEM_CONFLITO:
            out.append((float(p.group(1)), float(p.group(2))))
    return out


def _cabe(ocupadas, col, linha):
    for c in range(col, col + LADO):
        if (c, linha) not in ocupadas or any((c, linha - k) in ocupadas for k in range(1, LADO + 1)):
            return False
    return True


def _livre_de_objetos(objs, col, linha):
    x0, x1, y0, y1 = col * 16 - 16, (col + LADO) * 16 + 16, (linha - LADO - 1) * 16, linha * 16 + 1
    return not any(x0 <= x < x1 and y0 <= y < y1 for x, y in objs)


def lugar(s, colunas, linhas):
    """(col, linha) do primeiro lugar que cabe, ou None."""
    ocupadas, objs = solidos(s), objetos(s)
    for linha, col in itertools.product(linhas, colunas):
        if _cabe(ocupadas, col, linha) and _livre_de_objetos(objs, col, linha):
            return col, linha
    return None
