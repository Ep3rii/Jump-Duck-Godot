"""Onda de 1 px na folhagem (copa e arbusto): o miolo e amostrado deslocado em cada quadro, o
contorno e refeito, os cacos limpos e os enfeites (macas, flores) carimbados inteiros."""
from itertools import product

from pixelkit.contorno import contorna
from revisao_04_decoracao_partes.cores import C_FOLHA, LUZ, MEIO, SOMBRA, V4
from revisao_04_decoracao_partes.grade import anel, copia, vazio

VIZINHOS_8 = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def tira_contorno(g, cor):
    """Remove a beirada externa que for da cor do contorno (fica o miolo)."""
    g = copia(g)
    for x, y in anel(g):
        if g[y][x] == cor:
            g[y][x] = None
    return g


def _costura(out, w, h):
    """Um passo da limpeza da costura: tira o espeto de 1 px e tapa o dente vazio da borda."""
    muda = []
    for y, x in product(range(h), range(w)):
        viz = [out[y + b][x + a] for a, b in V4 if 0 <= x + a < w and 0 <= y + b < h]
        cheios = [v for v in viz if v is not None]
        if out[y][x] is not None and len(cheios) <= 1:
            muda.append((x, y, None))
        elif out[y][x] is None and len(cheios) >= 3:
            muda.append((x, y, max(set(cheios), key=cheios.count)))
    for x, y, v in muda:
        out[y][x] = v


def ondula(miolo, q, campo, cor):
    """Amostragem inversa: cada pixel do quadro le o miolo deslocado pelo campo (dx, dy) em px
    inteiros; nao abre buraco. Depois o contorno de 1 px e refeito em volta."""
    h, w = len(miolo), len(miolo[0])
    out = vazio(w, h)
    for y, x in product(range(h), range(w)):
        dx, dy = campo(q, x, y)
        sx, sy = x - dx, y - dy
        if 0 <= sx < w and 0 <= sy < h:
            out[y][x] = miolo[sy][sx]
    # a costura da onda pode deixar um espeto de 1 px (vira calombo no contorno) ou um dente
    # vazio na borda: tira o espeto e tapa o dente antes de contornar
    for _ in range(2):
        _costura(out, w, h)
    contorna(out, cor)
    return out


def limpa_soltos(g, cores_ok):
    """Pixel isolado (sem vizinho da mesma cor em 4-viz.) cercado so por cores_ok vira a cor
    mais comum dos vizinhos (cacos que a costura da onda deixa)."""
    h, w = len(g), len(g[0])
    troca = []
    for y, x in product(range(h), range(w)):
        p = g[y][x]
        if p is None or p not in cores_ok:
            continue
        viz = [g[y + dy][x + dx] for dx, dy in V4 if 0 <= x + dx < w and 0 <= y + dy < h]
        if p in viz:
            continue
        if all(v in cores_ok for v in viz) and viz:
            troca.append((x, y, max(set(viz), key=viz.count)))
    for x, y, cor in troca:
        g[y][x] = cor
    return g


def _vizinhos_novos(miolo, cores, ponto, visto):
    """Vizinhos (8-viz.) do enfeite ainda nao vistos; ja ficam marcados como vistos."""
    H, W = len(miolo), len(miolo[0])
    novos = []
    for dx, dy in VIZINHOS_8:
        n = (ponto[0] + dx, ponto[1] + dy)
        if 0 <= n[0] < W and 0 <= n[1] < H and n not in visto and miolo[n[1]][n[0]] in cores:
            visto.add(n)
            novos.append(n)
    return novos


def _componente(miolo, cores, inicio, visto):
    comp, pilha = [], [inicio]
    visto.add(inicio)
    while pilha:
        ponto = pilha.pop()
        comp.append(ponto)
        pilha.extend(_vizinhos_novos(miolo, cores, ponto, visto))
    return comp


def _tapa(miolo, comp, cores):
    """Tapa o lugar do enfeite com a cor de folha mais comum em volta."""
    H, W = len(miolo), len(miolo[0])
    viz = [miolo[b + dy][a + dx] for a, b in comp for dx, dy in V4
           if 0 <= a + dx < W and 0 <= b + dy < H
           and miolo[b + dy][a + dx] not in cores and miolo[b + dy][a + dx] is not None]
    tapa = max(set(viz), key=viz.count)
    for a, b in comp:
        miolo[b][a] = tapa


def tira_enfeites(miolo, cores):
    """Tira do miolo os enfeites (macas, florzinhas: grupos 8-viz. das 'cores') e tapa o lugar
    com a folha em volta. Devolve [(cx, cy, {(dx, dy): cor})]: eles sao carimbados inteiros de
    volta em cada quadro, andando junto com a folha (nunca rasgam na costura da onda)."""
    H, W = len(miolo), len(miolo[0])
    visto, enfeites = set(), []
    for y, x in product(range(H), range(W)):
        if miolo[y][x] not in cores or (x, y) in visto:
            continue
        comp = _componente(miolo, cores, (x, y), visto)
        cx = round(sum(p[0] for p in comp) / len(comp))
        cy = round(sum(p[1] for p in comp) / len(comp))
        enfeites.append((cx, cy, {(a - cx, b - cy): miolo[b][a] for a, b in comp}))
        _tapa(miolo, comp, cores)
    return enfeites


def _carimba_um(g, x0, y0, px):
    for (a, b), cor in px.items():
        x, y = x0 + a, y0 + b
        if 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] not in (None, C_FOLHA):
            g[y][x] = cor


def carimba(g, enfeites, q, campo):
    for cx, cy, px in enfeites:
        dx, dy = campo(q, cx, cy)
        _carimba_um(g, cx + dx, cy + dy, px)


def sombreia_copa(g):
    """Luz de cima/esquerda refeita na silhueta JA deslocada (a costura da onda nao quebra a
    sombra): no lado direito/de baixo, a luz a ate 2 px do contorno vira meio-tom; o meio-tom
    na beira de baixo/direita vira a sombra funda (3o tom)."""
    H, W = len(g), len(g[0])
    cheio = {(x, y) for y in range(H) for x in range(W) if g[y][x] not in (None, C_FOLHA)}
    xs = [x for x, _ in cheio]
    ys = [y for _, y in cheio]
    mx, my = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    troca = []
    for (x, y) in cheio:
        if g[y][x] != LUZ:
            continue
        if x > mx and ((x + 1, y) not in cheio or (x + 2, y) not in cheio):
            troca.append((x, y))
        elif y > my and ((x, y + 1) not in cheio or (x, y + 2) not in cheio):
            troca.append((x, y))
    for x, y in troca:
        g[y][x] = MEIO
    for (x, y) in cheio:
        if g[y][x] == MEIO and any((x + a, y + b) not in cheio
                                   for a, b in ((2, 1), (1, 2), (2, 2), (3, 0), (0, 3))):
            g[y][x] = SOMBRA
    return g

