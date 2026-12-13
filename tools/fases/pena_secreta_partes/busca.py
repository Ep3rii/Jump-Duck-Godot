"""Onde esconder a pena numa cena feita fora do gerar.py, com as mesmas regras do
gerar_partes/esconderijo.py: um nicho de 1x2 numa parede ao lado do chao (bloco embaixo e atras)
ou, sem parede, um chao falso de 1 bloco. Sem objeto da cena no caminho."""
import itertools
import re

import cena_util as cu

PIVOS_SEM_CONFLITO = ("Decoracao", "Animais")  # enfeites e bichos ficam atras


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


def _nicho(oc, col, linha, lado):
    if (col, linha) not in oc or (col, linha - 1) in oc or (col, linha - 2) in oc:
        return None
    c = col + lado
    cels = [(c, linha - 1), (c, linha - 2)]
    precisa = cels + [(c, linha), (c + lado, linha - 1), (c + lado, linha - 2)]
    return cels if all(p in oc for p in precisa) else None


def _bolso(oc, col, linha):
    perto = [(col, linha), (col, linha + 1), (col - 1, linha), (col + 1, linha)]
    if not all(p in oc for p in perto) or (col, linha - 1) in oc or (col, linha - 2) in oc:
        return None
    return [(col, linha)]


def _livre(objs, cels):
    x0 = min(c for c, _ in cels) * 16 - 16
    x1 = (max(c for c, _ in cels) + 1) * 16 + 16
    y0, y1 = min(r for _, r in cels) * 16 - 16, (max(r for _, r in cels) + 2) * 16
    return not any(x0 <= x < x1 and y0 <= y < y1 for x, y in objs)


def lugar(s, colunas, linhas):
    """(celulas da parede falsa, (x, y) da pena) do primeiro lugar que cabe, ou None."""
    oc, objs = solidos(s), objetos(s)
    for linha, col, lado in itertools.product(linhas, colunas, (1, -1)):
        cels = _nicho(oc, col, linha, lado)
        if cels and _livre(objs, cels):
            return cels, ((col + lado) * 16 + 8, linha * 16)
    for linha, col in itertools.product(linhas, colunas):
        cels = _bolso(oc, col, linha)
        if cels and _livre(objs, cels):
            return cels, (col * 16 + 8, (linha + 1) * 16)
    return None
