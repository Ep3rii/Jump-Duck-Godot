"""Cobra da fazenda (23x17, cobra-do-milho laranja com selas cor de tijolo): inimigo de chao como
a raposa, olhando para a DIREITA (o jogo espelha), barriga na linha 15 e o contorno na 16. Pivo:
(12, 16), o mesmo PIVO da raposa (meio da largura na ultima linha).

O corpo e uma espinha de discos (formas.traco): a cauda e o meio do corpo deitados no chao com
corcovas que correm para tras (o rastejar visto de lado), o pescoco sobe ate a cabeca.
Partes: corpo (g), selas (d), barriga (b), cabeca (g), olho (p) com sobrancelha brava (B) ou em X
(x), boca aberta (m) com presas (w) e a lingua bifida (l, traco sem contorno)."""
import math

from animais_partes.mapa import render
from pixelkit.contorno import CONTORNO
from revisao_40_ideias_partes.formas import elipse, fecha, nova, ponto, traco, troca_onde

LARGURA, ALTURA = 23, 17
PIVO = (12, 16)
CHAO = 14.6              # linha do meio do corpo deitado (a barriga cai na 15)
COBRA_CORES = {
    "g": ("feae34", "f77622", "be4a2f"), "d": "be4a2f", "b": "ead4aa", "p": "181425",
    "B": "733e39", "x": "181425", "m": "a22633", "w": "ffffff", "l": "e43b44",
}


def espinha(fase, amp, cabeca, cauda_ergue=0.0):
    """Pontos (x, y, raio) da ponta da cauda ate a nuca. fase anda as corcovas para tras."""
    pts = []
    for k in range(13):
        x = 2.5 + 0.92 * k
        corcova = max(0.0, math.sin(2 * math.pi * x / 8.0 + fase))
        r = 0.5 + 0.7 * min(1.0, k / 6.0)
        y = CHAO - amp * corcova - cauda_ergue * max(0.0, 1.0 - k / 3.0)
        pts.append((x, y + (1.2 - r) * 0.6, r))
    hx, hy = cabeca
    x0, y0 = pts[-1][0], pts[-1][1]
    for k in range(1, 7):
        t = k / 6.0
        s = t * t * (3 - 2 * t)
        pts.append((x0 + (hx - 1.6 - x0) * t, y0 + (hy + 0.4 - y0) * s, 1.2 - 0.1 * t))
    return pts


def _selas(g):
    """Selas escuras em cima do corpo (x fixo no corpo: elas nao correm com as corcovas)."""
    topo = {}
    for y, linha in enumerate(g):
        for x, ch in enumerate(linha):
            if ch == "g" and x not in topo:
                topo[x] = y
    for x, y in topo.items():
        if x < 15 and (x + 1) % 4 < 2:
            ponto(g, x, y + 1, "d", so_cheio=True)


def _barriga(g, ate_x):
    for x in range(min(ate_x, len(g[0]))):
        fundo = [y for y in range(len(g)) if g[y][x] == "g"]
        if fundo:
            g[max(fundo)][x] = "b"


def _cabeca(g, hx, hy, boca, olho):
    elipse(g, hx, hy, 2.4, 1.6, "g")
    ex, ey = hx + 0.4, hy - 0.6
    if olho == "x":
        for a, b in ((-1, -1), (0, 0), (1, 1), (-1, 1), (1, -1)):
            ponto(g, ex + a, ey + b, "x", so_cheio=True)
    else:
        ponto(g, ex, ey, "p")
        ponto(g, ex - 1, ey - 1, "B", so_cheio=True)
    if boca:
        _boca(g, hx, hy, boca)


def _boca(g, hx, hy, boca):
    """Boca aberta: a mandibula desce 'boca' px e as presas aparecem."""
    ym = int(hy + 0.5)
    for k in range(boca):
        for x in range(int(hx) + k, int(hx + 2.0)):
            ponto(g, x, ym + k, "m")
    ponto(g, hx + 1.4, ym + boca, "g")                     # mandibula de baixo
    ponto(g, hx + 0.4, ym + boca, "g")
    ponto(g, hx + 1.8, ym, "w")
    if boca >= 2:
        ponto(g, hx + 1.2, ym + 1, "w")


def _lingua(g, hx, hy, lingua):
    """Lingua bifida (0 dentro, 1 curta, 2 comprida com a forquilha)."""
    if not lingua:
        return
    x0, y = int(hx + 1.9) + 1, int(hy + 0.5)   # em cima do contorno do focinho
    for k in range(lingua):
        ponto(g, x0 + k, y, "l")
    ponto(g, x0 + lingua, y - 1, "l")
    ponto(g, x0 + lingua, y + 1, "l")


def cobra(fase=0.0, amp=1.8, cabeca=(16.5, 10.5), boca=0, lingua=0, olho="bravo", cauda_ergue=0.0):
    """Desenho da cobra (Canvas 23x17). cabeca = meio da cabeca; amp = altura das corcovas."""
    g = nova(LARGURA, ALTURA)
    traco(g, espinha(fase, amp, cabeca, cauda_ergue), "g")
    _selas(g)
    _barriga(g, 14)
    hx, hy = cabeca
    _cabeca(g, hx, hy, boca, olho)
    troca_onde(g, "g", ".", lambda x, y: y >= ALTURA - 1)
    _lingua(g, hx, hy, lingua)
    return render(fecha(g), COBRA_CORES, "#" + CONTORNO, "l")
