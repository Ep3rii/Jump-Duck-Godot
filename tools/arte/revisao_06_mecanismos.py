"""Revisao de arte, lote 6: mecanismos e objetos de fase (porta, fechadura, pedra que cai, placa
de pressao, cipo, junco, vento, checkpoint e placa de dica).

Tudo desenhado JA em pixels do jogo (1 px do arquivo = 1 px do jogo), so com cores da Endesga 32,
alfa 0 ou 255, luz de cima/esquerda e contorno externo de 1 px na cor da familia
(pixelkit.CONTORNO 3e2731 para objetos/madeira, CONTORNO_FOLHA 193c3e para cipo e hastes do junco,
CONTORNO_PEDRA 181425 para a pedra da torre). Toda animacao tem 16 desenhos realmente diferentes.

  porta_abrir.png     16 quadros 16x48: porta de madeira girando para dentro do batente
                      (0 fechada .. 15 aberta, so o batente). Faixa de 16 px de cima = topo, do
                      meio = meio (repete em portas altas), de baixo = base (como porta.png).
  fechadura_abrir.png 16 quadros 16x16: cadeado parado (0), chave girando, estalo, arco abrindo,
                      cadeado caindo e sumindo (15 = so o brilho final).
  pedra_cai.png       2 linhas x 16 quadros 16x16: linha 0 rachadura crescendo (0 inteira),
                      linha 1 o bloco se desfazendo em lascas (tocada ao contrario na volta).
  placa.png           16 quadros 16x16: botao afundando com quique (0-7, 7 = apertada) e voltando
                      (8-15); 0 = solta.
  cipo.png            16 quadros 16x16: trecho que emenda na vertical (y=0/15), folhas e flor
                      balancando em fases diferentes.
  junco.png           16 quadros 16x28: 3 hastes com fase de vento propria, 2 taboas.
  vento.png           2 linhas x 16 quadros 12x12: linha 0 risco horizontal (aponta para a
                      direita), linha 1 vertical (para cima). O risco nasce, enrola uma espiral e
                      se desfaz.
  checkpoint.png      33 quadros 14x28: 0 apagado, 1-16 bandeira subindo o mastro (vermelha vira
                      verde), 17-32 tremulando no alto.
  dica.png            16 quadros 16x20: placa de dica (0 parada) balancando de leve com um brilho
                      correndo pela tabua.

Uso: python tools/arte/revisao_06_mecanismos.py [--salvar]
  previa em tools/arte/saida/revisao_06.png e GIFs em tools/arte/saida/revisao_06_<peca>.gif;
  --salvar grava os PNG 1:1 em assets/sprites/arte/.
"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA, CONTORNO_PEDRA  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
N = 16


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {tuple(p[:3]) if not isinstance(p, str) else tuple(c(p)[:3]) for p in ENDESGA32}

# ---------------------------------------------------------------- cores (Endesga 32)
CONT = c(CONTORNO)            # 3e2731 objetos, madeira, terra
FOLHA_C = c(CONTORNO_FOLHA)   # 193c3e vegetacao
PEDRA_C = c(CONTORNO_PEDRA)   # 181425 pedra da torre
MAD_L, MAD, MAD_S = c("d77643"), c("b86f50"), c("733e39")
P_L, P_M, P_S, P_D, P_DD = c("c0cbdc"), c("8b9bb4"), c("5a6988"), c("3a4466"), c("262b44")
OURO_L, OURO, OURO_S, OURO_D = c("fee761"), c("feae34"), c("f77622"), c("be4a2f")
VERDE_L, VERDE, VERDE_E = c("63c74d"), c("3e8948"), c("265c42")
VERM_L, VERM, VERM_S = c("f6757a"), c("e43b44"), c("a22633")
BRANCO = c("ffffff")
TABOA, TABOA_L = c("733e39"), c("b86f50")


# ---------------------------------------------------------------- grade
def vazio(w, h):
    return [[None] * w for _ in range(h)]


def put(g, x, y, cor):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = cor


def rect(g, x, y, w, h, cor):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(g, xx, yy, cor)


def camada(g, cheio, contorno=None, sem_baixo=False, sem_cima=False, diag=False):
    """cheio = {(x, y): cor}. Pinta o anel de contorno (4 vizinhos; 8 com diag) e depois o miolo.
    sem_baixo / sem_cima: nao fecha a linha de baixo / de cima (peca que entra no chao ou emenda)."""
    if contorno is not None and cheio:
        ys = [p[1] for p in cheio]
        fundo, topo = max(ys), min(ys)
        viz = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        if diag:
            viz += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        for (x, y) in cheio:
            for dx, dy in viz:
                p = (x + dx, y + dy)
                if p in cheio:
                    continue
                if sem_baixo and dy == 1 and y == fundo:
                    continue
                if sem_cima and dy == -1 and y == topo:
                    continue
                put(g, p[0], p[1], contorno)
    for (x, y), cor in cheio.items():
        put(g, x, y, cor)


def copia(g):
    return [list(r) for r in g]


def lerp(a, b, t):
    return a + (b - a) * t


# ================================================================ porta de madeira
def _porta_cheia():
    """Porta fechada de 16x48 = topo + meio + base de porta.png (tabuas de 4 px com veio claro,
    fresta escura, faixa de ferro com rebites, contorno 3e2731)."""
    g = vazio(16, 48)
    for banda, yf in ((0, 3), (1, 7), (2, 10)):
        y0 = banda * 16
        rect(g, 0, y0, 16, 16, MAD)
        for x in (1, 5, 9, 13):
            rect(g, x, y0, 1, 16, MAD_L)
        for x in (4, 8, 12):
            rect(g, x, y0, 1, 16, MAD_S)
        rect(g, 0, y0 + yf, 16, 3, P_S)
        rect(g, 0, y0 + yf, 16, 1, P_M)
        put(g, 2, y0 + yf + 1, P_DD)
        put(g, 13, y0 + yf + 1, P_DD)
    for y in range(48):
        put(g, 0, y, CONT)
        put(g, 15, y, CONT)
    rect(g, 0, 0, 16, 1, CONT)
    rect(g, 0, 47, 16, 1, CONT)
    return g


PORTA_LARG = [16, 15, 14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 0]
PORTA_RECUO = [0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 0]   # perspectiva da borda de longe


def _batente(g):
    """Verga do batente (aparece quando a porta gira): 16x4, como o quadro 'aberta' de porta.png."""
    rect(g, 0, 0, 16, 4, CONT)
    rect(g, 1, 1, 14, 2, MAD)
    rect(g, 1, 1, 14, 1, MAD_L)
    rect(g, 1, 2, 14, 1, MAD_S)
    put(g, 0, 4, CONT)          # dobradicas presas no batente
    put(g, 0, 5, P_DD)


def porta_abrir():
    cheia = _porta_cheia()
    qs = []
    for q in range(N):
        g = vazio(16, 48)
        if q > 0:
            _batente(g)
        w, rec = PORTA_LARG[q], PORTA_RECUO[q]
        if w > 0:
            # mais girada = menos luz na face (a luz vem de frente/esquerda)
            escurece = {}
            if w <= 11:
                escurece[MAD_L] = MAD
            if w <= 6:
                escurece[MAD_L], escurece[MAD] = MAD, MAD_S
                escurece[P_M], escurece[P_S] = P_S, P_D
            for i in range(w):
                if i == 0:
                    sx = 0
                elif i == w - 1:
                    sx = 15
                else:
                    sx = 1 + ((i - 1) * 14) // max(1, w - 2)
                r = int(round(rec * i / max(1, w - 1)))
                for y in range(48):
                    if y < r or y > 47 - r:
                        continue
                    cor = cheia[y][sx]
                    if y == r or y == 47 - r:
                        cor = CONT
                    cor = escurece.get(cor, cor)
                    g[y][i] = cor
            # espessura da tabua na borda de longe (aparece quando gira)
            if 2 <= w <= 13:
                for y in range(48):
                    if g[y][w - 1] == CONT and 0 < y < 47 and w - 2 > 0:
                        if g[y][w - 2] not in (CONT, None):
                            g[y][w - 2] = MAD_S if g[y][w - 2] in (MAD, MAD_L) else g[y][w - 2]
        qs.append(g)
    return qs


# ================================================================ fechadura (cadeado)
def _cadeado(arco_dy=0, arco_giro=0, buraco=0):
    """Cadeado sem contorno, em coordenadas locais (centro do corpo ~ (0,0)).
    arco_dy: quanto o arco subiu; arco_giro 0..3: arco abrindo para a esquerda (perna direita
    solta); buraco 0..2: fenda da chave vertical, diagonal, deitada."""
    cheio = {}
    # corpo 8x6 (x -4..3, y -1..4)
    for y in range(-1, 5):
        for x in range(-4, 4):
            cor = OURO
            if y == -1 or x == -4:
                cor = OURO_L
            if y == 4 or x == 3:
                cor = MAD_S
            elif y == 3:
                cor = OURO_S
            cheio[(x, y)] = cor
    cheio[(-4, -1)] = OURO
    cheio[(3, -1)] = OURO_S
    # buraco da chave
    cheio[(-1, 0)] = CONT
    cheio[(0, 0)] = CONT
    if buraco == 0:
        cheio[(-1, 1)] = CONT
        cheio[(-1, 2)] = CONT
    elif buraco == 1:
        cheio[(0, 1)] = CONT
        cheio[(1, 2)] = CONT
    else:
        cheio[(1, 1)] = CONT
        cheio[(2, 1)] = CONT
    # arco de metal (1 px, luz por fora). Ao abrir, o arco gira em volta da perna esquerda:
    # visto de frente a perna direita vem para perto da esquerda (arco de lado) e passa para o
    # outro lado (largura 5, 3, 1, -3).
    larg = [5, 3, 1, -3][arco_giro]
    xe, xd = -3, -3 + larg
    top = -5 - arco_dy
    arco = [(xe, y) for y in range(top + 1, -1)]
    arco += [(xd, y) for y in range(top + 1, -1 - arco_dy)]
    for x in range(min(xe, xd) + 1, max(xe, xd)):
        arco.append((x, top))
    if larg == 1:
        arco += [(xe, top), (xd, top)]
    for p in arco:
        if p not in cheio:
            cheio[p] = P_L if (p[0] == min(xe, xd) or p[1] == top) else P_M
    return cheio


def _gira(cheio, ang_graus):
    if not ang_graus:
        return dict(cheio)
    a = ang_graus * math.pi / 180.0
    xs = [p[0] for p in cheio]
    ys = [p[1] for p in cheio]
    out = {}
    for y in range(min(ys) - 4, max(ys) + 5):
        for x in range(min(xs) - 4, max(xs) + 5):
            sx = x * math.cos(a) + y * math.sin(a)
            sy = -x * math.sin(a) + y * math.cos(a)
            p = (int(round(sx)), int(round(sy)))
            if p in cheio:
                out[(x, y)] = cheio[p]
    return out


def _estrela(g, x, y, r, cor=BRANCO, miolo=None):
    put(g, x, y, miolo or cor)
    for k in range(1, r + 1):
        for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
            put(g, x + dx, y + dy, cor if k < r else OURO_L)


def _cadeado_mini(tam):
    """Cadeado aberto encolhendo (sem contorno, centro ~ (0,0)). tam 2: corpo 6x4, 1: 4x3,
    0: so a pepita 2x2. O arco aberto fica so na perna esquerda."""
    cheio = {}
    if tam == 0:
        cheio = {(-1, 0): OURO_L, (0, 0): OURO, (-1, 1): OURO, (0, 1): OURO_S}
        return cheio
    w, h = (6, 4) if tam == 2 else (4, 3)
    x0, y0 = -w // 2, 0
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            cor = OURO
            if y == y0 or x == x0:
                cor = OURO_L
            if y == y0 + h - 1 or x == x0 + w - 1:
                cor = OURO_S
            cheio[(x, y)] = cor
    cheio[(x0 + w // 2 - 1, y0 + 1)] = CONT       # buraco da chave
    perna = 3 if tam == 2 else 2
    for y in range(y0 - perna, y0):
        cheio[(x0 + 1, y)] = P_L
    cheio[(x0 + 2, y0 - perna)] = P_M
    return cheio


def fechadura_abrir():
    # 0-8: (dx, dy, giro do corpo, arco_dy, arco_giro, buraco, faisca). O estalo e o quadro 4.
    roteiro = [
        (0, 0, 0, 0, 0, 0, None),
        (0, 0, 0, 0, 0, 1, None),
        (1, 0, 0, 0, 0, 2, None),
        (-1, 0, 0, 0, 0, 2, None),
        (0, -1, 0, 1, 0, 2, (12, 3, 1)),
        (0, 0, 0, 2, 0, 2, (12, 3, 2)),
        (0, 0, 0, 2, 1, 2, (13, 2, 1)),
        (0, 0, 0, 2, 2, 2, None),
        (0, 0, 0, 2, 3, 2, None),
        (0, 1, 0, 1, 3, 2, None),     # 9: assenta (cai 1 px)
        (0, 2, 0, 0, 3, 2, None),     # 10: cai 2 px (contorno de baixo na linha 15)
        (1, 2, 0, 0, 3, 2, (3, 9, 1)),  # 11: quica e balanca; brilho nasce
    ]
    qs = []
    cx, cy = 8, 8
    for (dx, dy, giro, ady, agiro, bur, fa) in roteiro:
        g = vazio(16, 16)
        forma = _gira(_cadeado(ady, agiro, bur), giro)
        cheio = {(cx + x + dx, cy + y + dy): cor for (x, y), cor in forma.items()}
        camada(g, cheio, CONT)
        if fa:
            _estrela(g, fa[0], fa[1], fa[2])
        qs.append(g)
    # 12-14: encolhe dentro do quadro e vira brilho (sempre com o contorno inteiro)
    finais = [
        (2, (8, 10), [(3, 8, 2), (12, 6, 1)]),
        (1, (8, 10), [(4, 6, 1), (12, 9, 2), (8, 4, 1)]),
        (0, (8, 10), [(5, 5, 2), (11, 11, 1), (12, 5, 1)]),
    ]
    for tam, (ox, oy), estrelas in finais:
        g = vazio(16, 16)
        cheio = {(ox + x, oy + y): cor for (x, y), cor in _cadeado_mini(tam).items()}
        camada(g, cheio, CONT)
        for (x, y, r) in estrelas:
            _estrela(g, x, y, r)
        qs.append(g)
    # 15: o cadeado sumiu; so o brilho de onde ele estava, ja se apagando
    g = vazio(16, 16)
    _estrela(g, 8, 10, 1, OURO_L, BRANCO)
    put(g, 12, 6, OURO_L)
    put(g, 4, 12, OURO)
    qs.append(g)
    return qs


# ================================================================ pedra que cai
PEDRA_MAPA = [
    "################",
    "#llllllldllllll#",
    "#lmmmmmsdlmmmms#",
    "#lmmmmmsdlmmmms#",
    "#lmmmmmsdlmmmms#",
    "#lmmmmmsdlmmmms#",
    "#ssssssddssssss#",
    "#dddddddddddddd#",
    "#llldllllllldll#",
    "#lmsdlmmmmmsdlm#",
    "#lmsdlmmmmmsdlm#",
    "#lmsdlmmmmmsdlm#",
    "#lmsdlmmmmmsdlm#",
    "#sssdsssssssdss#",
    "#dddddddddddddd#",
    "################",
]
PEDRA_CORES = {"#": PEDRA_C, "l": P_L, "m": P_M, "s": P_S, "d": P_D}

# rachadura: ordem em que os pixels aparecem (nasce no meio e corre para as bordas)
RACHA = [(9, 5), (8, 6), (9, 4), (7, 7), (10, 3), (7, 8), (6, 9), (11, 2), (6, 10), (11, 1),
         (5, 11), (10, 8), (11, 9), (5, 12), (12, 10), (4, 13), (12, 11), (4, 14), (13, 12),
         (3, 4), (2, 5), (13, 13)]
RACHA_N = [0, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 15, 17, 19, 22]


def _pedra_base():
    return {(x, y): PEDRA_CORES[ch] for y, row in enumerate(PEDRA_MAPA) for x, ch in enumerate(row)}


def pedra_racha():
    qs = []
    for q in range(N):
        px = _pedra_base()
        n = RACHA_N[q]
        for (x, y) in RACHA[:n]:
            px[(x, y)] = PEDRA_C
            # borda clara embaixo/direita da fenda (profundidade), so nas pecas de pedra
            lado = (x + 1, y)
            if lado in px and px[lado] in (P_M, P_S, P_L) and lado not in RACHA[:n]:
                px[lado] = P_L if q >= 6 else px[lado]
        if q >= 10:   # a fenda abre: 2 px no trecho do meio
            for (x, y) in RACHA[:min(n, 4 + (q - 10) * 2)]:
                if (x - 1, y) in px and px[(x - 1, y)] != PEDRA_C:
                    px[(x - 1, y)] = P_DD
        if q >= 12:   # lascas da quina se soltam
            for p in [(14, 1), (14, 2), (13, 1)][:q - 11]:
                px.pop(p, None)
            px[(13, 2)] = PEDRA_C
            px[(14, 3)] = PEDRA_C
            px[(12, 1)] = PEDRA_C
        if q >= 14:
            for p in [(1, 14), (2, 14), (1, 13)][:q - 12]:
                px.pop(p, None)
            px[(1, 12)] = PEDRA_C
            px[(2, 13)] = PEDRA_C
            px[(3, 14)] = PEDRA_C
        g = vazio(16, 16)
        for (x, y), cor in px.items():
            put(g, x, y, cor)
        qs.append(g)
    return qs


def _regiao(x, y):
    """Divide o miolo da pedra pela rachadura em 3 lascas grandes e cada uma em 2 (pela junta)."""
    # linha da rachadura principal: x ~ 11.5 - 0.55*y
    lim = 11.5 - 0.55 * y
    if x < lim:
        base = 0
    elif y < 0.9 * (x - 4):
        base = 1
    else:
        base = 2
    sub = 0 if y <= 7 else 1
    return base, sub


LASCA_VEL = {   # (vx, vy) de cada lasca em px por quadro
    (0, 0): (-0.30, -0.30), (0, 1): (-0.12, 0.10),
    (1, 0): (0.30, -0.30), (1, 1): (0.12, 0.05),
    (2, 0): (0.10, -0.10), (2, 1): (0.05, 0.20),
}
# quadro em que cada lasca some (as menores primeiro); as 2 ultimas chegam ao quadro 15
LASCA_SOME = {(2, 0): 10, (0, 0): 11, (1, 0): 13, (2, 1): 14, (0, 1): 16, (1, 1): 16}
# lasquinhas 2x2 que voam do meio da rachadura: (quadro de nascer, x0, y0, vx, vy)
# as 2 lascas de baixo no fim (quadros 11-15): (x0, largura, altura) do miolo, base em y=14
PEDRINHAS = {(0, 1): [(2, 4, 3), (2, 3, 3), (1, 3, 2), (1, 2, 2), None],
             (1, 1): [(9, 5, 3), (10, 4, 3), (11, 4, 2), (11, 3, 2), (12, 2, 2)]}
LASQUINHAS = [(1, 8, 5, -0.9, -0.6), (2, 9, 8, 0.9, -0.5), (4, 7, 9, -0.7, -0.2),
              (6, 10, 4, 0.8, -0.7)]


def _abre_2x2(pts):
    """Fica so com os pixels que pertencem a algum bloco 2x2 cheio (sem rabiscos de 1 px)."""
    ok = set()
    for (x, y) in pts:
        for ax in (x - 1, x):
            for ay in (y - 1, y):
                bl = [(ax, ay), (ax + 1, ay), (ax, ay + 1), (ax + 1, ay + 1)]
                if all(q in pts for q in bl):
                    ok.update(bl)
    return ok


def _pinta_lasca(pts):
    """Sombreado de pedra solta: luz em cima/esquerda, sombra embaixo/direita, miolo cinza."""
    out = {}
    for (x, y) in pts:
        cor = P_M
        if (x + 1, y) not in pts or (x, y + 1) not in pts:
            cor = P_S
        if (x - 1, y) not in pts or (x, y - 1) not in pts:
            cor = P_L if (x, y - 1) not in pts else P_M
        out[(x, y)] = cor
    if len(pts) >= 9:   # um furinho de textura no meio das lascas grandes
        xs = sorted(pts)
        meio = xs[len(xs) // 2]
        if all((meio[0] + dx, meio[1] + dy) in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out[meio] = P_S
    return out


def pedra_esfarela():
    base = _pedra_base()
    miolo = {p: cor for p, cor in base.items() if 0 < p[0] < 15 and 0 < p[1] < 15}
    rach = set(RACHA)
    pecas = {}
    for (x, y), cor in miolo.items():
        if (x, y) in rach:
            continue
        b, s = _regiao(x, y)
        pecas.setdefault((b, s), {})[(x, y)] = cor
    qs = []
    for q in range(N):
        g = vazio(16, 16)
        k = float(q)
        for chave in sorted(pecas, key=lambda kk: (kk[1], kk[0])):
            if q >= LASCA_SOME[chave]:
                continue
            vx, vy = LASCA_VEL[chave]
            ox = vx * k * 1.3
            oy = vy * k * 1.3 + 0.03 * k * k
            pts = set(pecas[chave])
            # a lasca encolhe pela caixa (perde a borda de fora) e fica so com blocos 2x2
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
            hx = max(1.5, (max(xs) - min(xs) + 1) / 2.0 - 0.5 * q)
            hy = max(1.5, (max(ys) - min(ys) + 1) / 2.0 - 0.5 * q)
            pts = {p for p in pts if abs(p[0] + 0.5 - (cx + 0.5)) <= hx and abs(p[1] + 0.5 - (cy + 0.5)) <= hy}
            dx, dy = int(round(ox)), int(round(oy))
            if q >= 1 and dx == 0:
                dx = 1 if vx > 0 else -1
            if q >= 1 and dy == 0 and vy < 0:
                dy = -1
            # a borda que passa do lado ou do topo se esfarela (some); embaixo a lasca assenta
            maxy = max(p[1] for p in pts)
            dy = min(dy, 14 - maxy)
            pts = {(x + dx, y + dy) for (x, y) in pts if 1 <= x + dx <= 14 and y + dy >= 1}
            if q >= 11 and chave in PEDRINHAS:   # assentadas no chao, se gastam ate 2x2
                caixa = PEDRINHAS[chave][q - 11]
                if caixa is None:
                    continue
                bx, bw, bh = caixa
                pts = {(x, y) for x in range(bx, bx + bw) for y in range(15 - bh, 15)}
            pts = _abre_2x2(pts)
            if not pts:
                continue
            cheio = _pinta_lasca(pts)
            camada(g, cheio, PEDRA_C)
        for (q0, x0, y0, vx, vy) in LASQUINHAS:
            t = q - q0
            if t < 0 or t > 7:
                continue
            x = int(round(x0 + vx * t * 1.2))
            y = int(round(y0 + vy * t * 1.2 + 0.12 * t * t))
            if not (1 <= x <= 13 and 1 <= y <= 13):
                continue
            camada(g, {(x, y): P_L, (x + 1, y): P_M, (x, y + 1): P_M, (x + 1, y + 1): P_S}, PEDRA_C)
        qs.append(g)
    return qs


# ================================================================ placa de pressao
# (topo do botao, largura, poeira, lampada acesa, brilho no botao)
PLACA_ROTEIRO = [
    (8, 12, 0, 0, 3), (9, 12, 0, 0, 4), (10, 12, 0, 0, 5), (11, 14, 1, 1, 6),
    (11, 14, 2, 1, 7), (10, 12, 3, 2, 8), (9, 12, 0, 2, 9), (10, 12, 0, 3, 10),
    (10, 12, 0, 2, 9), (9, 12, 0, 1, 8), (8, 12, 0, 1, 7), (7, 10, 0, 0, 6),
    (7, 12, 0, 0, 5), (8, 14, 1, 0, 4), (8, 12, 2, 0, 3), (8, 12, 0, 0, 2),
]


def placa():
    qs = []
    for (topo, larg, poeira, lamp, bri) in PLACA_ROTEIRO:
        g = vazio(16, 16)
        # base de pedra encaixada no chao (contorno 3e2731)
        base = {}
        for y in range(13, 15):
            for x in range(1, 15):
                base[(x, y)] = P_M
        for x in range(1, 15):
            base[(x, 13)] = P_L
        base[(1, 14)] = P_L
        base[(14, 14)] = P_S
        camada(g, base, CONT)
        # lampada da base: apagada -> acesa (verde) quando apertada
        lc = [P_D, VERDE_E, VERDE, VERDE_L][lamp]
        put(g, 13, 14, lc)
        put(g, 12, 14, P_S)
        # botao vermelho
        x0 = 8 - larg // 2
        alt = 12 - topo + 1   # linhas do botao ate encostar na base (y 12)
        bot = {}
        for y in range(topo, 13):
            for x in range(x0, x0 + larg):
                bot[(x, y)] = VERM
        for x in range(x0, x0 + larg):
            bot[(x, topo)] = VERM_L
            bot[(x, 12)] = VERM_S
        if alt >= 3:
            for x in range(x0, x0 + larg):
                bot[(x, 11)] = VERM_S if alt == 3 else VERM
        bot[(x0, topo)] = VERM
        bot[(x0 + larg - 1, topo)] = VERM_S
        if alt >= 2:
            # brilho de 2 px correndo no topo do botao
            bx = x0 + 1 + (bri % max(1, larg - 3))
            put_b = (bx, topo)
            if put_b in bot:
                bot[put_b] = BRANCO
        camada(g, bot, CONT, sem_baixo=True)
        # poeira saindo pelos lados quando o botao bate
        if poeira:
            for sx in (-1, 1):
                px = 8 + sx * (larg // 2 + poeira)
                put(g, px, 12 - (poeira > 1), P_L)
                if poeira >= 2:
                    put(g, px + sx, 11 - (poeira > 2), P_L)
        qs.append(g)
    return qs


# ================================================================ cipo
def _folha_cipo(lado, pose):
    """Folha de cipo em coordenadas locais (0,0 = peciolo no caule). lado -1 esquerda, 1 direita.
    pose -2..2: ponta caida .. erguida (desenho redesenhado, nao so deslocado)."""
    formas = {
        -2: ["....", "LL..", "LMM.", ".MMD", "..DD"],
        -1: ["....", "LLL.", "LMMM", "..DD", "...."],
        0: ["....", "LLLL", "MMMM", ".DDD", "...."],
        1: [".L..", "LLMM", "MMMD", "..D.", "...."],
        2: ["L...", "LLM.", ".MMM", "..DD", "...."],
    }
    cores = {"L": VERDE_L, "M": VERDE, "D": VERDE_E}
    out = {}
    for y, row in enumerate(formas[pose]):
        for x, ch in enumerate(row):
            if ch in cores:
                xx = -(4 - x) if lado < 0 else (x + 1)
                if lado < 0:
                    xx = x - 4
                out[(xx, y - 2)] = cores[ch]
    return out


def _caule_x(y):
    return 7 if (y // 4) % 2 == 0 else 8


def cipo():
    qs = []
    for q in range(N):
        t = 2 * math.pi * q / N
        g = vazio(16, 16)
        # caule de 2 px (luz a esquerda) com contorno 193c3e dos dois lados, emenda em y=0/15
        caule = {}
        for y in range(16):
            x = _caule_x(y)
            caule[(x, y)] = VERDE_L
            caule[(x + 1, y)] = VERDE
        camada(g, caule, FOLHA_C, sem_baixo=True, sem_cima=True)
        # folhas: poses por seno com fases diferentes (pares (pose_a, pose_b) unicos nos 16)
        pa = int(round(2 * math.sin(t)))
        pb = int(round(2 * math.cos(t)))
        fa = {(_caule_x(3) - 1 + x, 3 + y): cor for (x, y), cor in _folha_cipo(-1, pa).items()}
        fb = {(_caule_x(11) + 2 + x, 11 + y): cor for (x, y), cor in _folha_cipo(1, pb).items()}
        camada(g, fa, FOLHA_C)
        camada(g, fb, FOLHA_C)
        # gavinha enrolada (1 px) que estica e enrola
        gx = _caule_x(13) + 2
        estica = int(round(1.5 + 1.5 * math.sin(t + 1.0)))
        gav = [(gx, 14), (gx + 1, 14)][:1 + (estica > 0)]
        if estica >= 2:
            gav.append((gx + 2, 13))
        if estica >= 3:
            gav.append((gx + 2, 12))
        for p in gav:
            if g[p[1]][p[0]] is None:
                put(g, p[0], p[1], VERDE_E)
        # flor de 3x3 a esquerda do caule, que balanca e gira de leve
        fx = _caule_x(7) - 3 + (1 if math.sin(t + 2.2) > 0.55 else 0)
        fy = 7 + (1 if math.sin(t + 0.6) < -0.6 else 0)
        flor = {(fx + 1, fy - 1): VERM_L, (fx, fy): VERM_L, (fx + 2, fy): VERM,
                (fx + 1, fy + 1): VERM_S, (fx + 1, fy): OURO_L}
        if int(q) % 4 == 1:
            flor[(fx + 1, fy - 1)] = BRANCO
        camada(g, flor, FOLHA_C)
        put(g, fx + 3, fy, VERDE)   # peciolo que prende a flor no caule
        qs.append(g)
    return qs


# ================================================================ junco
JUNCO_HASTES = [  # (x da base, altura, fase, amplitude, taboa?)
    (3, 17, 0.0, 2.0, False),
    (7, 25, 0.37, 2.4, True),
    (11, 19, 0.71, 1.8, True),
]


def junco():
    qs = []
    for q in range(N):
        g = vazio(16, 28)
        for (bx, h, fase, amp, tab) in JUNCO_HASTES:
            s = math.sin(2 * math.pi * (q / N + fase))
            s2 = math.sin(4 * math.pi * (q / N + fase) + 0.8)   # tremida curta do vento

            def ond(y):
                t = (27 - y) / float(h)
                return int(round((s * amp + s2 * 0.6) * t ** 1.6))
            topo = 28 - h
            haste = {}
            for y in range(topo + 1, 28):
                o = ond(y)
                haste[(bx + o, y)] = VERDE_L
                haste[(bx + 1 + o, y)] = VERDE
            haste[(bx + ond(topo) + (1 if s > 0.3 else 0), topo)] = VERDE   # ponta fina
            camada(g, haste, FOLHA_C, sem_baixo=True)
            if tab:
                yt = topo + 3
                o = ond(yt + 2)
                tx = bx + o
                tb = {}
                for y in range(yt, yt + 6):
                    tb[(tx, y)] = TABOA
                    tb[(tx + 1, y)] = TABOA
                tb[(tx, yt)] = TABOA_L
                tb[(tx, yt + 1)] = TABOA_L
                camada(g, tb, CONT)
        qs.append(g)
    return qs


# ================================================================ vento
def _caminho_vento():
    """Pontos do risco (px de 12x12): reta da esquerda e espiral enrolando para cima no fim."""
    pts = []
    for i in range(0, 50):
        pts.append((0.5 + i * 0.12, 7.0))           # reta: x 0.5..6.4
    cx, cy, r0 = 7.6, 4.6, 2.6
    for i in range(0, 120):
        a = math.pi / 2 - i * 0.05                  # comeca embaixo do centro, gira anti-horario
        r = r0 * (1 - i / 170.0)
        pts.append((cx + r * math.cos(a) * 1.25, cy + r * math.sin(a)))
    # rasteriza sem repetir
    ras = []
    for (x, y) in pts:
        p = (int(round(x)), int(round(y)))
        if not ras or ras[-1] != p:
            if p not in ras:
                ras.append(p)
    return ras


def vento_h():
    cam = _caminho_vento()
    L = len(cam)
    qs = []
    for q in range(N):
        cabeca = min(L, int(round((q + 1) * L / 9.0)))
        cauda = max(0, int(round((q - 6) * L / 9.5)))
        g = vazio(12, 12)
        seg = cam[cauda:cabeca]
        n = len(seg)
        for i, (x, y) in enumerate(seg):
            if q >= 11 and (i + q) % 3 == 0:    # se desfazendo em tracos
                continue
            t = i / max(1, n - 1)
            cor = P_M if t < 0.35 else (P_L if t < 0.8 else BRANCO)
            if q >= 13:
                cor = P_M if t < 0.6 else P_L
            put(g, x, y, cor)
        if q == 0:
            put(g, 0, 7, P_M)
            put(g, 1, 7, P_L)
        qs.append(g)
    return qs


def vento_v(hs):
    """O mesmo risco girado: a direita vira para cima (x, y) -> (y, 11 - x)."""
    qs = []
    for h in hs:
        g = vazio(12, 12)
        for y in range(12):
            for x in range(12):
                if h[y][x] is not None:
                    put(g, y, 11 - x, h[y][x])
        qs.append(g)
    return qs


# ================================================================ checkpoint
def _mastro(g):
    """Mastro de 4 px (contorno 3e2731, luz, corpo, contorno), base de madeira e ponteira."""
    for y in range(3, 25):
        put(g, 2, y, CONT)
        put(g, 3, y, VERDE_L)
        put(g, 4, y, VERDE)
        put(g, 5, y, CONT)
    base = {}
    for y in range(25, 28):
        for x in range(1, 7):
            base[(x, y)] = MAD
    for x in range(1, 7):
        base[(x, 25)] = MAD_L
        base[(x, 27)] = MAD_S
    camada(g, base, CONT, sem_baixo=False)
    rect(g, 1, 24, 6, 1, CONT)
    put(g, 2, 24, CONT)
    # ponteira dourada
    pont = {(3, 1): OURO_L, (4, 1): OURO, (3, 2): OURO, (4, 2): OURO_S}
    camada(g, pont, CONT)


def _bandeira(g, y0, larg, alt, q_onda, cor_l, cor, cor_s, amp=1.0, murcha=0.0, ponta=False):
    """Bandeira presa no mastro (x=6) com o topo em y0. Colunas de 1 px numa onda; murcha 0..1
    faz o pano cair (as colunas de fora encurtam e descem)."""
    cheio = {}
    for col in range(larg):
        hcol = max(2, alt - (col * (alt - 2)) // max(1, larg))      # afina para a ponta
        caida = int(round(murcha * col * 1.3))
        onda = math.sin(q_onda * 2 * math.pi / N + col * 0.75) + 0.4 * math.sin(q_onda * 4 * math.pi / N + col * 1.3)
        dy = int(round(amp * onda * min(1.0, col / 3.0)))
        if ponta and col >= larg - 3:
            # a ponta estala por conta propria (3 batidas por laco), defasada da onda
            dy += int(round(0.9 * math.sin(q_onda * 6 * math.pi / N + col * 1.1 + 0.6)))
        ytop = y0 + (alt - hcol) // 2 + dy + caida
        for y in range(ytop, ytop + hcol):
            # dobras escuras que correm com a onda (3 px de periodo)
            dobra = int(q_onda * 0.75) if not ponta else int(q_onda * 0.75) + int(q_onda) % 2
            cor_px = cor if (col + dobra) % 3 != 2 else cor_s
            if y == ytop and col < larg - 1:
                cor_px = cor_l
            cheio[(6 + col, y)] = cor_px
    camada(g, cheio, CONT)


def checkpoint():
    qs = []
    # 0: apagado, bandeira vermelha murcha no pe do mastro
    g = vazio(14, 28)
    _mastro(g)
    cheio = {}
    for col, (y0, y1) in enumerate(((13, 22), (14, 21), (15, 20), (16, 19), (17, 18))):
        for y in range(y0, y1):
            cheio[(6 + col, y)] = VERM
    camada(g, cheio, CONT)
    put(g, 6, 19, VERM_S)
    put(g, 6, 20, VERM_S)
    put(g, 7, 18, VERM_S)
    put(g, 7, 19, VERM_S)
    put(g, 8, 18, VERM_S)
    put(g, 6, 14, VERM_L)
    qs.append(g)
    # 1-16: sobe do pe (y 13) ate o alto (y 4), desenrolando; vira verde no meio do caminho
    alturas = [13, 13, 12, 11, 10, 9, 8, 7, 6, 5, 5, 4, 4, 4, 4, 4]
    for i in range(N):
        g = vazio(14, 28)
        _mastro(g)
        t = i / (N - 1.0)
        larg = int(round(lerp(5, 8, min(1.0, t * 1.5))))
        alt = int(round(lerp(9, 7, t)))
        murcha = max(0.0, 1.0 - t * 1.6)
        if i < 6:
            cores = (VERM_L, VERM, VERM_S)
        elif i == 6:
            cores = (BRANCO, VERM_L, VERM)    # o pano brilha ao virar
        elif i == 7:
            cores = (BRANCO, VERDE_L, VERDE)
        else:
            cores = (VERDE_L, VERDE_L, VERDE)
        _bandeira(g, alturas[i], larg, alt, i * 1.0, cores[0], cores[1], cores[2],
                  amp=0.4 + 0.6 * t, murcha=murcha)
        if i in (6, 7):
            _estrela(g, 12, alturas[i] + 1, 1 + (i == 6))
        if i >= 13:   # assentou no alto: tranco de 1 px no pano (quique)
            if i == 13:
                put(g, 13, 4, BRANCO)
        qs.append(g)
    # 17-32: tremulando no alto
    for i in range(N):
        g = vazio(14, 28)
        _mastro(g)
        _bandeira(g, 4, 8, 7, i + 3.0, VERDE_L, VERDE_L, VERDE, amp=1.0, ponta=True)
        qs.append(g)
    # o fim da subida (16) e igual ao quadro 29 do tremular: checkpoint.gd emenda o laco ali
    qs[16] = copia(qs[17 + CK_EMENDA])
    return qs


CK_EMENDA = 12   # quadro do laco (17 + 12 = 29) igual ao fim da subida


# ================================================================ placa de dica
def dica():
    qs = []
    for q in range(N):
        g = vazio(16, 20)
        t = 2 * math.pi * q / N
        if q == 0:
            topo_dx = 0
        else:
            topo_dx = int(round(1.2 * math.sin(t)))
        # poste: 1 px claro e 1 px escuro, inclina so no alto (fica preso no chao)
        for y in range(10, 20):
            dx = topo_dx if y < 13 else 0
            put(g, 7 + dx, y, MAD)
            put(g, 8 + dx, y, CONT)
        # tabua 12x8 (+contorno 14x10), inteira, acompanhando o alto do poste
        tab = {}
        for y in range(1, 9):
            dx = topo_dx
            for x in range(2, 14):
                cor = MAD
                if y == 1:
                    cor = MAD_L
                elif y == 8:
                    cor = MAD_S
                tab[(x + dx, y)] = cor
            if y in (3, 5):   # duas linhas de "texto"
                for x in ((3, 4, 5, 7, 8, 9, 10) if y == 3 else (3, 4, 5, 6, 8, 9)):
                    tab[(x + dx, y)] = CONT
        # brilho que corre pela tabua (diagonal de 2 px)
        if q > 0:
            bx = q
            for k in range(2):
                for y in range(2, 8):
                    x = bx + k - (y - 2) // 2
                    for p in list(tab):
                        if p[1] == y and p[0] - topo_dx == x and tab[p] in (MAD, MAD_L, MAD_S):
                            tab[p] = MAD_L if k == 0 else c("e4a672")
        camada(g, tab, CONT)
        # pregos
        for p in [(3, 2), (12, 2)]:
            x = p[0] + topo_dx
            if g[p[1]][x] in (MAD, MAD_L):
                put(g, x, p[1], MAD_S)
        qs.append(g)
    return qs


# ================================================================ saida
def pecas():
    vh = vento_h()
    return {
        "porta_abrir": [porta_abrir()],
        "fechadura_abrir": [fechadura_abrir()],
        "pedra_cai": [pedra_racha(), pedra_esfarela()],
        "placa": [placa()],
        "cipo": [cipo()],
        "junco": [junco()],
        "vento": [vh, vento_v(vh)],
        "checkpoint": [checkpoint()],
        "dica": [dica()],
    }


def tira_img(linhas):
    h, w = len(linhas[0][0]), len(linhas[0][0][0])
    n = len(linhas[0])
    im = Image.new("RGBA", (w * n, h * len(linhas)), (0, 0, 0, 0))
    for li, qs in enumerate(linhas):
        for i, qd in enumerate(qs):
            for y in range(h):
                for x in range(w):
                    if qd[y][x] is not None:
                        im.putpixel((i * w + x, li * h + y), qd[y][x])
    return im


def conferir(nome, linhas):
    probs = []
    for li, qs in enumerate(linhas):
        for i, qd in enumerate(qs):
            for row in qd:
                for p in row:
                    if p is not None and (tuple(p[:3]) not in PAL or p[3] != 255):
                        probs.append("%s: cor fora da paleta %r" % (nome, p))
        blocos = range(1, len(qs) - N + 1, N) if nome == "checkpoint" else range(0, len(qs) - N + 1, N)
        for b0 in blocos:
            bloco = [tuple(tuple(r) for r in q) for q in qs[b0:b0 + N]]
            d = len(set(bloco))
            if d < 15:
                probs.append("%s linha %d bloco %d: so %d distintos" % (nome, li, b0, d))
            print("  %-16s linha %d bloco %2d-%2d: %d desenhos distintos" % (nome, li, b0, b0 + N - 1, d))
    for p in probs[:10]:
        print("AVISO", p)
    return probs


def folha(p, S=5):
    tiras = [tira_img(ls) for ls in p.values()]
    W = max(t.width for t in tiras) + 8
    H = sum(t.height + 8 for t in tiras) + 4
    im = Image.new("RGBA", (W, H), (118, 194, 246, 255))
    y = 4
    for t in tiras:
        im.alpha_composite(t, (4, y))
        y += t.height + 8
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(OUT, "revisao_06.png"))


def gif(nome, qs, esc, ms=90):
    fr = []
    for qd in qs:
        h, w = len(qd), len(qd[0])
        im = Image.new("RGBA", (w, h), (118, 194, 246, 255))
        for y in range(h):
            for x in range(w):
                if qd[y][x] is not None:
                    im.putpixel((x, y), qd[y][x])
        fr.append(im.convert("RGB").resize((w * esc, h * esc), Image.NEAREST))
    fr[0].save(os.path.join(OUT, "revisao_06_%s.gif" % nome), save_all=True,
               append_images=fr[1:], duration=ms, loop=0)


def main():
    os.makedirs(OUT, exist_ok=True)
    p = pecas()
    total = 0
    for nome, linhas in p.items():
        total += len(conferir(nome, linhas))
        for li, qs in enumerate(linhas):
            esc = 10 if len(qs[0]) <= 20 else 6
            gif(nome + ("" if len(linhas) == 1 else "_%d" % li), qs, esc)
    folha(p)
    if "--salvar" in sys.argv:
        for nome, linhas in p.items():
            tira_img(linhas).save(os.path.join(ARTE, nome + ".png"))
        print("salvo:", ", ".join(sorted(p)))
    print("ok" if total == 0 else "%d avisos" % total)


if __name__ == "__main__":
    main()
