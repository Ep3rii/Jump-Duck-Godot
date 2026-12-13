"""Kit de UI em 9-slice (ui/kit_ui.png): pecas lado a lado em fendas de 24 px, com as margens de
cada uma (copiadas em scripts/interface/ui/pincel_ui.gd KIT_PECAS)."""
from itertools import product

from PIL import Image

from revisao_10_ui_partes.cores import (AMAR, AMAR_L, BRANCO, MARROM, MARROM_E, MOLDURA, VERDE,
                                         VERDE_E, VERDE_L, VERDE_N)
from revisao_10_ui_partes.grade import pinta, put, vazio
from revisao_10_ui_partes.imagens import img

SLOT = 24


def _recuo(y, h, r):
    """Quanto a linha y entra nos cantos arredondados (0 no meio do retangulo)."""
    if y < r:
        return r - y
    if y > h - 1 - r:
        return r - (h - 1 - y)
    return 0


def rr(w, h, r):
    """Retangulo de cantos arredondados em degraus (como o arredondado de scripts/interface/ui/pincel_ui.gd)."""
    pts = set()
    for y, x in product(range(h), range(w)):
        inset = _recuo(y, h, r)
        if inset <= x <= w - 1 - inset:
            pts.add((x, y))
    return pts


def peca_painel(w=24, h=24):
    q = vazio(w, h)
    fora = rr(w, h, 3)
    pinta(q, fora, MOLDURA)
    anel = rr(w - 2, h - 2, 2)
    for (x, y) in anel:
        # anel de 2 px: claro em cima/esquerda, verde medio embaixo/direita
        cor = VERDE_L if (y <= 1 or x <= 1) and not (y >= h - 4 or x >= w - 4) else VERDE
        put(q, x + 1, y + 1, cor)
    dentro = rr(w - 6, h - 6, 1)
    for (x, y) in dentro:
        cor = VERDE_N
        if y == 0 or x == 0:
            cor = MOLDURA          # sombra interna do rebaixo (luz de cima)
        put(q, x + 3, y + 3, cor)
    # rebites dourados nos 4 cantos (dentro das margens de 8)
    for (x, y) in ((5, 5), (w - 6, 5), (5, h - 6), (w - 6, h - 6)):
        put(q, x, y, AMAR_L)
        put(q, x + 1, y + 1, MARROM)
        put(q, x + 1, y, AMAR)
        put(q, x, y + 1, AMAR)
    return q


def peca_botao(w, h, r, queda, cores):
    """Botao almofada: sombra 'queda' px embaixo, contorno, brilho em cima e sombra embaixo."""
    fill, brilho, fundo = cores
    q = vazio(w, h)
    corpo = rr(w, h - queda, r)
    pinta(q, corpo, MOLDURA, 0, queda)        # sombra
    pinta(q, corpo, MOLDURA)
    miolo = rr(w - 2, h - queda - 2, max(0, r - 1))
    hm = h - queda - 2
    for (x, y) in miolo:
        cor = fill
        if y == 0:
            cor = brilho
        elif y == hm - 1:
            cor = fundo
        put(q, x + 1, y + 1, cor)
    return q


def peca_placa(w=24, h=24):
    q = peca_botao(w, h, 3, 2, (AMAR_L, BRANCO, AMAR))
    # pregos de ferro nas pontas de cima
    for x in (3, w - 4):
        put(q, x, 3, MARROM)
        put(q, x, 2, AMAR)
    return q


def peca_trilho(w, h, fill, topo):
    q = vazio(w, h)
    pinta(q, rr(w, h, 1), MOLDURA)
    for (x, y) in rr(w - 2, h - 2, 0):
        put(q, x + 1, y + 1, topo if y == 0 else fill)
    return q


def peca_campo(w, h, borda):
    q = vazio(w, h)
    pinta(q, rr(w, h, 0), borda)
    for (x, y) in rr(w - 2, h - 2, 0):
        put(q, x + 1, y + 1, MOLDURA if (y == 0 or x == 0) else VERDE_N)
    return q


def _cor_do_segmento(x, y, cheio):
    if not cheio:
        return VERDE_E if y == 5 else VERDE_N   # rebaixo vazio: o fundo pega a luz
    if y == 0:
        return BRANCO
    if y == 5 or x == 3:
        return AMAR
    return AMAR_L


def peca_seg(cheio):
    q = vazio(6, 8)
    pinta(q, rr(6, 8, 1), MOLDURA)
    for (x, y) in rr(4, 6, 0):
        put(q, x + 1, y + 1, _cor_do_segmento(x, y, cheio))
    return q


# nome: (grade, (margem_esq, margem_cima, margem_dir, margem_baixo))
def kit():
    return [
        ("painel", peca_painel(), (8, 8, 8, 8)),
        ("botao", peca_botao(24, 24, 2, 2, (VERDE, VERDE_L, VERDE_E)), (3, 3, 3, 5)),
        ("botao_sel", peca_botao(24, 24, 2, 2, (AMAR_L, BRANCO, AMAR)), (3, 3, 3, 5)),
        ("botao_peq", peca_botao(16, 16, 1, 1, (VERDE, VERDE_L, VERDE_E)), (2, 2, 2, 3)),
        ("botao_peq_sel", peca_botao(16, 16, 1, 1, (AMAR_L, BRANCO, AMAR)), (2, 2, 2, 3)),
        ("placa", peca_placa(), (5, 4, 5, 5)),
        ("trilho", peca_trilho(12, 12, MARROM_E, MOLDURA), (2, 2, 2, 2)),
        ("trilho_sel", peca_trilho(12, 12, MARROM, MARROM_E), (2, 2, 2, 2)),
        ("campo", peca_campo(12, 12, MOLDURA), (2, 2, 2, 2)),
        ("campo_sel", peca_campo(12, 12, BRANCO), (2, 2, 2, 2)),
        ("seg_vazio", peca_seg(False), (0, 0, 0, 0)),
        ("seg_cheio", peca_seg(True), (0, 0, 0, 0)),
    ]


def kit_img(pecas):
    im = Image.new("RGBA", (SLOT * len(pecas), SLOT), (0, 0, 0, 0))
    tabela = []
    for i, (nome, q, m) in enumerate(pecas):
        im.alpha_composite(img(q), (i * SLOT, 0))
        tabela.append((nome, i * SLOT, 0, len(q[0]), len(q), m))
    return im, tabela


def _origem_9_slice(pos, destino, origem, margem_ini, margem_fim):
    """Posicao na peca de origem para a posicao 'pos' da peca esticada, num eixo."""
    if pos < margem_ini:
        return pos
    if pos >= destino - margem_fim:
        return origem - (destino - pos)
    return margem_ini + (pos - margem_ini) * (origem - margem_ini - margem_fim) // max(
        1, destino - margem_ini - margem_fim)


def nove(q, m, w, h):
    """9-slice em Python (so para a previa): estica as faixas do meio."""
    sw, sh = len(q[0]), len(q)
    l, t, r, b = m
    out = vazio(w, h)
    for y, x in product(range(h), range(w)):
        sy = _origem_9_slice(y, h, sh, t, b)
        sx = _origem_9_slice(x, w, sw, l, r)
        out[y][x] = q[sy][sx]
    return out
