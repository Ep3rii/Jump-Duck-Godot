"""Reducao de um quadro da grade de 32 para a de 16 refazendo o contorno de 1 px.

A silhueta vale onde metade ou mais do bloco 2x2 esta preenchido; o miolo leva a cor mais
comum (empate: a mais escura); linhas escuras que ocupam metade do bloco ficam; detalhes
pequenos que sumiriam (olho, narina, dente) viram 1 pixel; e a borda da silhueta nova recebe a
cor do contorno original."""
from __future__ import annotations

from itertools import product

from pixelkit.paleta import luminancia

_V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
TAMANHO_MAXIMO_DETALHE = 12      # componentes maiores ja aparecem na reducao
CONTRASTE_MINIMO_DETALHE = 90    # diferenca de luminancia para o detalhe contar


def reduz_quadro(px, out_px, fx, fy, largura, altura, emenda=False) -> None:
    """Reduz o quadro (fx, fy, largura, altura) de 'px' e escreve a metade em 'out_px'."""
    def g(x, y):
        return px[fy + y][fx + x]
    w2, h2 = largura // 2, altura // 2
    if _ja_ampliado_2x(g, largura, altura):
        # ja e uma ampliacao 2x (blocos 2x2 de uma cor so): so amostra, sem mudar nada
        res = [[g(x * 2, y * 2) for x in range(w2)] for y in range(h2)]
    else:
        borda = _anel_de_borda(g, largura, altura, emenda)
        res, cor_borda = _reduz_blocos(g, borda, w2, h2)
        _preserva_detalhes(g, borda, res, largura, altura)
        _refaz_contorno(res, cor_borda, w2, h2, emenda)
    for y, x in product(range(h2), range(w2)):
        out_px[fy // 2 + y][fx // 2 + x] = res[y][x]


def _ja_ampliado_2x(g, largura, altura) -> bool:
    return all(g(x, y) == g(x + 1, y) == g(x, y + 1) == g(x + 1, y + 1)
               for y in range(0, altura, 2) for x in range(0, largura, 2))


def _anel_de_borda(g, largura, altura, emenda) -> set:
    """Anel de contorno na grade de 32: pixel cheio com vizinho vazio DENTRO do quadro."""
    borda = set()
    for y, x in product(range(altura), range(largura)):
        if g(x, y) is not None and _encosta_no_vazio(g, x, y, largura, altura, emenda):
            borda.add((x, y))
    return borda


def _encosta_no_vazio(g, x, y, largura, altura, emenda) -> bool:
    for dx, dy in _V4:
        nx, ny = x + dx, y + dy
        fora = not (0 <= nx < largura and 0 <= ny < altura)
        if (fora and not emenda) or (not fora and g(nx, ny) is None):
            return True
    return False


def _reduz_blocos(g, borda, w2, h2):
    """Cor de cada bloco 2x2 (None se menos da metade cheia) e a cor de contorno dele."""
    res = [[None] * w2 for _ in range(h2)]
    cor_borda = [[None] * w2 for _ in range(h2)]
    for by, bx in product(range(h2), range(w2)):
        pts = [(bx * 2 + i, by * 2 + j) for j in (0, 1) for i in (0, 1)]
        cheios = [p for p in pts if g(*p) is not None]
        bs = [g(*p) for p in cheios if p in borda]
        if bs:
            cor_borda[by][bx] = min(bs, key=luminancia)
        if len(cheios) >= 2:
            res[by][bx] = _cor_do_bloco(g, cheios, borda, bs)
    return res, cor_borda


def _cor_do_bloco(g, cheios, borda, bs):
    miolo = [g(*p) for p in cheios if p not in borda] or bs
    conta = {}
    for c in miolo:
        conta[c] = conta.get(c, 0) + 1
    cor = max(conta, key=lambda c: (conta[c], -luminancia(c)))
    escuras = [c for c in conta if luminancia(c) < 0.6 * luminancia(cor) and conta[c] >= 2]
    if escuras:
        cor = min(escuras, key=luminancia)
    return cor


def _preserva_detalhes(g, borda, res, largura, altura) -> None:
    """Detalhes pequenos (componentes de pixels que contrastam com o bloco onde cairam e que
    nao apareceram na reducao) viram 1 pixel no centro deles."""
    visto = set()
    for y, x in product(range(altura), range(largura)):
        c = g(x, y)
        if c is None or (x, y) in borda or (x, y) in visto:
            continue
        r = res[y // 2][x // 2]
        if r is None or c == r or abs(luminancia(c) - luminancia(r)) < CONTRASTE_MINIMO_DETALHE:
            continue
        componente = _componente_da_cor(g, (x, y), borda, visto, largura, altura)
        _marca_detalhe(res, componente, c)


def _componente_da_cor(g, inicio, borda, visto, largura, altura) -> list:
    """Pixels ligados (8 vizinhos) com a cor do inicio, fora do anel de borda; marca 'visto'."""
    c = g(*inicio)
    comp, pilha = [], [inicio]
    visto.add(inicio)
    while pilha:
        cx, cy = pilha.pop()
        comp.append((cx, cy))
        # os 8 vizinhos sao pontos distintos: marcar 'visto' depois do filtro da no mesmo
        novos = [(nx, ny) for nx, ny in product((cx - 1, cx, cx + 1), (cy - 1, cy, cy + 1))
                 if 0 <= nx < largura and 0 <= ny < altura and (nx, ny) not in visto
                 and g(nx, ny) == c and (nx, ny) not in borda]
        visto.update(novos)
        pilha.extend(novos)
    return comp


def _marca_detalhe(res, comp, c) -> None:
    if len(comp) > TAMANHO_MAXIMO_DETALHE:
        return
    if any(res[py // 2][px_ // 2] == c for px_, py in comp):
        return
    mx = sum(p[0] for p in comp) // len(comp) // 2
    my = sum(p[1] for p in comp) // len(comp) // 2
    if res[my][mx] is not None:
        res[my][mx] = c


def _refaz_contorno(res, cor_borda, w2, h2, emenda) -> None:
    """Contorno novo de 1 px: pixel cheio com vizinho vazio (dentro do quadro) leva a cor do
    contorno original mais perto."""
    for by, bx in product(range(h2), range(w2)):
        if res[by][bx] is None or not _bloco_aberto(res, bx, by, w2, h2, emenda):
            continue
        cb = _cor_de_contorno_perto(cor_borda, bx, by, w2, h2)
        if cb is not None:
            res[by][bx] = cb


def _bloco_aberto(res, bx, by, w2, h2, emenda) -> bool:
    aberto = False
    for dx, dy in _V4:
        nx, ny = bx + dx, by + dy
        if not (0 <= nx < w2 and 0 <= ny < h2):
            aberto = aberto or not emenda
        elif res[ny][nx] is None:
            aberto = True
    return aberto


def _cor_de_contorno_perto(cor_borda, bx, by, w2, h2):
    for raio in (0, 1, 2):
        cands = [cor_borda[yy][xx] for yy in range(by - raio, by + raio + 1)
                 for xx in range(bx - raio, bx + raio + 1)
                 if 0 <= xx < w2 and 0 <= yy < h2 and cor_borda[yy][xx] is not None]
        if cands:
            return min(cands, key=luminancia)
    return None
