"""Formas da vista da janela: serra de montanhas, morros, arvorezinha e nuvens que emendam.

Cores das camadas de fundo (fundos.py): montanhas c0cbdc/8b9bb4 com neve, colinas_longe
3e8948 chapado, colinas_perto 265c42 com crista 3e8948 e contorno 193c3e, nuvem ffffff/c0cbdc."""
from itertools import product

from revisao_11_fundos_partes.cores import c
from revisao_11_fundos_partes.grade import V4

VW, VH = 24, 46
NEVE, M_LUZ, M_SOMBRA = c("ffffff"), c("c0cbdc"), c("8b9bb4")
VERDE_L, VERDE, VERDE_E, VERDE_C = c("63c74d"), c("3e8948"), c("265c42"), c("193c3e")
NUVEM, NUVEM_S, NUVEM_E = c("ffffff"), c("c0cbdc"), c("8b9bb4")
SIMBOLOS_DA_NUVEM = {"#": NUVEM, "s": NUVEM_S, "e": NUVEM_E}
FILEIRAS_DO_MAR = [  # (dy, deslocamento x, desenho, cor do topo, cor de baixo, preenchimento)
    (0, 0, ["...##...", ".######.", "########", "ss####ss"], NUVEM, NUVEM_S, NUVEM_S),
    (6, 4, ["..####..", "########", "ssssssss"], NUVEM, NUVEM_E, NUVEM_S),
    (11, 1, ["..ssss..", "ssssssss", "eeeeeeee"], NUVEM_S, NUVEM_E, NUVEM_E),
]


def _topo_da_serra(picos):
    topo = {}
    for (x0, y0), (x1, y1) in zip(picos, picos[1:]):
        for x in range(x0, x1 + 1):
            t = y0 + (y1 - y0) * (x - x0) / float(max(1, x1 - x0))
            topo[x] = min(topo.get(x, 99), int(round(t)))
    return topo


def _na_sombra(x, y, picos_alt):
    """Sombra so na encosta direita do pico mais perto."""
    for px, py in picos_alt:
        if x > px and y >= py and (x - px) <= (y - py) * 1.2 + 0.5 and \
                min(picos_alt, key=lambda q: abs(q[0] - x)) == (px, py):
            return True
    return False


def _cor_da_serra(x, y, picos_alt, sombra, neve_min):
    cor = M_SOMBRA if sombra and _na_sombra(x, y, picos_alt) else M_LUZ
    for px, py in picos_alt:
        if py <= neve_min and y <= py + 2 + (abs(x - px) + x) % 2 and abs(x - px) <= 2:
            cor = NEVE if x <= px else M_LUZ
    return cor


def serra(g, picos, base, sombra=True, neve_min=99):
    """Montanhas: picos [(x, topo)], linha reta entre eles ate 'base'. Face direita na sombra,
    neve nos picos com topo <= neve_min."""
    topo = _topo_da_serra(picos)
    picos_alt = [(x, y) for i, (x, y) in enumerate(picos)
                 if 0 < i < len(picos) - 1 and y < picos[i - 1][1] and y < picos[i + 1][1]]
    for x, t in topo.items():
        if not 0 <= x < VW:
            continue
        for y in range(t, base):
            g.put(x, y, _cor_da_serra(x, y, picos_alt, sombra, neve_min))


def _na_borda_do_morro(x, y, mask):
    fora = [(x + dx, y + dy) for dx, dy in V4 if 0 <= x + dx < VW and 0 <= y + dy < VH]
    return any(q not in mask for q in fora)


def morro(g, alt, cor, crista=None, contorno=None):
    """Morro: alt[x] = y do topo; preenche ate o fundo. crista: 1 px de luz no topo."""
    mask = set()
    for x in range(VW):
        for y in range(alt[x], VH):
            mask.add((x, y))
            g.put(x, y, cor)
    if crista:
        for x in range(VW):
            g.put(x, alt[x] + 1, crista)
    if not contorno:
        return mask
    for x, y in mask:
        if _na_borda_do_morro(x, y, mask):
            g.put(x, y, contorno)
    return mask


def arvore(g, x, y):
    """Arvorezinha: copa redonda 265c42 com luz 3e8948 e contorno 193c3e, tronco 733e39."""
    copa = {(x + dx, y + dy) for dx in range(-2, 3) for dy in range(-2, 2)
            if abs(dx) + abs(dy + 0.5) <= 3}
    for q in copa:
        g.put(q[0], q[1], VERDE_E)
    for q in ((x - 1, y - 1), (x, y - 2), (x - 1, y - 2)):
        if q in copa:
            g.put(q[0], q[1], VERDE)
    for q in copa:
        if any((q[0] + dx, q[1] + dy) not in copa for dx, dy in V4):
            g.put(q[0], q[1], VERDE_C)
    g.put(x, y + 2, c("733e39"))
    g.put(x, y + 3, c("3e2731"))


def nuvem_faixa(g, y0, desenho):
    """Nuvem que emenda na horizontal (periodo VW): desenho = linhas de texto com '#' branco,
    's' sombra c0cbdc, '.' vazio; a linha i fica em y0 + i."""
    celulas = [(i, x, ch) for i, linha in enumerate(desenho) for x, ch in enumerate(linha)]
    for i, x, ch in celulas:
        if ch in SIMBOLOS_DA_NUVEM:
            g.put(x % VW, y0 + i, SIMBOLOS_DA_NUVEM[ch])


def _bolota(g, x, y, bolha, cores_da_bolha):
    celulas = [(i, dx, ch) for i, linha in enumerate(bolha) for dx, ch in enumerate(linha)]
    for i, dx, ch in celulas:
        cor = cores_da_bolha.get(ch)
        if cor:
            g.put(x + dx, y + i, cor)


def mar_de_nuvens(g, y0):
    """Mar de nuvens a partir de y0: tres fileiras de bolotas, cada uma mais apagada (mais longe
    da luz e do olho). A de cima (branca, periodo 8) emenda na horizontal e e a que rola."""
    for dy, ox, bolha, topo, baixo, fundo in FILEIRAS_DO_MAR:
        for y, x in product(range(y0 + dy + len(bolha) - 1, VH), range(VW)):
            g.put(x, y, fundo)
        cores_da_bolha = {"#": topo, "s": baixo if topo == NUVEM else topo, "e": baixo}
        for x0 in range(-8, VW + 8, 8):
            _bolota(g, x0 + ox, y0 + dy, bolha, cores_da_bolha)
