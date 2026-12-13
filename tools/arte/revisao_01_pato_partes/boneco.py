"""O boneco parametrico: desenha um quadro 16x16 do pato a partir do dicionario de pose."""
from revisao_01_pato_partes.asas import ASAS, CAUDAS
from revisao_01_pato_partes.cores import A, B, E, F, G
from revisao_01_pato_partes.grade16 import contorna, dentro, linha, nova_grade, poe
from revisao_01_pato_partes.rosto import bico, olho


def _corpo(g, p, bx, top, bot, larg):
    for y in range(top, bot + 1):
        x0 = (1 if y < bot else 2) + bx
        x1 = 10 + bx + larg + (1 if p.get("peito") and top <= y <= top + 2 else 0)
        for x in range(x0, x1 + 1):
            poe(g, x, y, B)


def _cabeca_e_pescoco(g, bx, hx, hl, ht, top):
    for y in range(ht, ht + 5):
        for x in range(hl, hl + 4):
            poe(g, x, y, B)
    nx0, nx1 = 8 + bx + min(hx, 0), 10 + bx + max(hx, 0)
    for y in range(ht + 5, top):
        for x in range(nx0, nx1 + 1):
            poe(g, x, y, B)


def _sombras(g, bx, larg, hl, ht, top, bot):
    """Sombras do miolo: pescoco a direita, barriga embaixo."""
    nsx = hl + 2
    for y in range(ht + 5, top + 1):
        if dentro(nsx, y) and g[y][nsx] == B:
            g[y][nsx] = G
    for x in range(4 + bx, 9 + bx + larg):
        if dentro(x, bot) and g[bot][x] == B:
            g[bot][x] = G


def _cauda(g, p, bx, topo_corpo):
    """Desenha a cauda e devolve os pixels de contorno forcado dela."""
    cau = CAUDAS[p.get("cauda", "n")]
    for x, y in cau.get("B", []):
        poe(g, bx + x, topo_corpo + y, B)
    return [(bx + x, topo_corpo + y, A) for x, y in cau.get("A", [])]


def _pernas(g, p, bx, bot):
    # de tras primeiro, a da frente por cima
    for cor, perna in ((F, p.get("pt")), (E, p.get("pf"))):
        if not perna:
            continue
        hipx, fx, fy, toes = perna
        hipx += bx
        fx += bx
        for x, y in linha(hipx, bot + 1, fx, fy):
            poe(g, x, y, cor)
        for dx, dy in toes:
            poe(g, fx + dx, fy + dy, cor)


def _pixel_da_asa(g, x, y, ch, forcados):
    if ch == "B":
        poe(g, x, y, B)
    elif ch == "G":
        if dentro(x, y) and g[y][x] is not None:
            g[y][x] = G
        else:
            poe(g, x, y, B)
    elif ch == "_":
        poe(g, x, y, None)
    elif ch == "A":
        forcados.append((x, y, A))


def _asa(g, p, bx, topo_corpo, forcados):
    for ry, (x0, s) in ASAS[p.get("asa")].items():
        for i, ch in enumerate(s):
            _pixel_da_asa(g, bx + x0 + i, topo_corpo + ry, ch, forcados)


def pato(p):
    """Desenha um quadro 16x16 a partir do dicionario de pose p. Devolve grade [y][x]."""
    g = nova_grade()
    bx, by, sq = p.get("bx", 0), p.get("by", 0), p.get("sq", 0)
    hx, hy = p.get("hx", 0), p.get("hy", 0)
    bot = 11 + by
    top = 7 + by + sq
    larg = p.get("larg", 0)  # corpo mais largo para a frente (achatado)
    _corpo(g, p, bx, top, bot, larg)
    hl = 8 + bx + hx           # primeira coluna do miolo da cabeca
    ht = 1 + by + sq + hy      # primeira linha do miolo da cabeca
    _cabeca_e_pescoco(g, bx, hx, hl, ht, top)
    if p.get("sombra", True):
        _sombras(g, bx, larg, hl, ht, top, bot)
    forcados = _cauda(g, p, bx, top - 1)
    _pernas(g, p, bx, bot)
    _asa(g, p, bx, top - 1, forcados)
    # enfeites que entram na silhueta (ganham o contorno do pato)
    for x, y, cor in p.get("pre", []):
        poe(g, x, y, cor)
    contorna(g, A)
    for x, y, cor in forcados:
        if dentro(x, y) and g[y][x] is None:
            g[y][x] = cor
    bico(g, hl + 4, ht - 1, p.get("bico", "f"))   # hl + 4 = contorno da frente da cabeca
    olho(g, hl + 2, ht + 2, p.get("olho", "o"), p.get("fase_olho", 0))
    # enfeites por cima (ja com o proprio contorno)
    for x, y, cor in p.get("pos", []):
        poe(g, x, y, cor)
    return g
