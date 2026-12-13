"""Revisao de arte, lote 1: o pato (16x16, 16 desenhos DISTINTOS por animacao, laco suave).

Todas as tiras saem de um so boneco parametrico desenhado direto na grade de 16 (1 px do arquivo
= 1 px do jogo), com as mesmas pecas do pato aprovado (tools/arte/pato16.py):
  - corpo e cabeca brancos (#ffffff) com sombra #c0cbdc no pescoco e na barriga;
  - contorno externo de 1 px #262b44 (pixelkit.CONTORNO_HEROI), 4 vizinhos, em TODAS as tiras
    (dano e morte inclusive: o flash e o cinza ficam so no miolo);
  - olho de 1 px #181425 cercado de branco; bico 3x2 laranja (#feae34 em cima, #f77622 embaixo)
    com contorno #be4a2f; perna/pe da frente #feae34 e de tras #f77622;
  - luz de cima/esquerda (sombras embaixo e a direita).
Cada quadro e um dicionario de pose (deslocamento do corpo, achatamento, cabeca, asa, pernas,
cauda, olho, bico e enfeites). As sequencias combinam ciclos de periodos diferentes (pernas,
asa, cauda, respiracao, piscada) para que os 16 quadros sejam desenhos realmente diferentes.

Uso: python tools/arte/revisao_01_pato.py [--salvar]
  previa: tools/arte/saida/revisao_01.png (+ revisao_01_<tira>.gif)
  --salvar grava os PNG 1:1 (256x16) em assets/sprites/arte/ (so as tiras deste lote)."""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO_HEROI  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
N = 16
S = 16  # lado do quadro


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {tuple(p) + (255,) for p in ENDESGA32}
A = c(CONTORNO_HEROI)            # contorno do pato
B, G = c("ffffff"), c("c0cbdc")  # pena e sombra
OLHO = c("181425")
E, F = c("feae34"), c("f77622")  # pe/bico claro e escuro
D = c("be4a2f")                  # contorno do bico
BOCA = c("a22633")
# enfeites (flor, buque, estrelas, suor)
VERDE, VERDE_ESC, FOLHA_CONT = c("63c74d"), c("3e8948"), c("193c3e")
ROSA, VERM, VERM_ESC, AMAR, AMAR_CL = c("f6757a"), c("e43b44"), c("a22633"), c("feae34"), c("fee761")
AZUL_CL, AGUA = c("2ce8f5"), c("0099db")
CINZA, CINZA_ESC = c("8b9bb4"), c("5a6988")
for _k in (A, B, G, OLHO, E, F, D, BOCA, VERDE, VERDE_ESC, FOLHA_CONT, ROSA, VERM, VERM_ESC, AMAR,
           AMAR_CL, AZUL_CL, AGUA, CINZA, CINZA_ESC):
    assert _k in PAL, _k

V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

# ------------------------------------------------------------------ pecas desenhadas a mao
# Asas: linhas relativas a (bx, T), T = linha do contorno de cima do corpo (6 no pato parado).
# 'B' pena (entra na silhueta e ganha contorno), 'G' dobra/sombra da pena, 'A' contorno forcado,
# '_' apaga (volta a ser vazio antes do contorno).
ASAS = {
    None: {},
    # dobrada sobre o corpo (so a dobra das penas aparece, como no pato aprovado)
    "f0": {2: (5, "GGG"), 3: (3, "GG")},
    "f1": {2: (5, "GGG"), 3: (2, "GGG")},
    "f2": {2: (4, "GGGG"), 3: (2, "GG")},
    "f3": {1: (6, "GG"), 2: (4, "GG"), 3: (2, "GG")},
    "f4": {2: (5, "GG"), 3: (3, "GGG")},
    # meio erguida (ponta 1-2 px acima das costas)
    "meia": {-1: (4, "BB"), 0: (3, "BBBG"), 1: (2, "GGGGG")},
    "meia2": {-2: (3, "B"), -1: (3, "BBB"), 0: (3, "BBBG"), 1: (2, "GGGGG")},
    # erguida (ponta 3 px acima das costas), como no quadro de queda aprovado
    "alta": {-2: (4, "B"), -1: (4, "BB"), 0: (4, "BBG"), 1: (3, "GGGGG")},
    "alta2": {-3: (4, "B"), -2: (4, "B"), -1: (4, "BB"), 0: (4, "BBG"), 1: (3, "GGGG"), 2: (7, "G")},
    "alta3": {-4: (3, "B"), -3: (3, "BB"), -2: (4, "BB"), -1: (4, "BG"), 0: (4, "BBG"),
              1: (3, "GGGG"), 2: (7, "G")},
    # para tras, quase na horizontal, por cima da cauda
    "tras": {-1: (1, "BBBB"), 0: (1, "BBBBBB"), 1: (2, "GGGGG")},
    "tras2": {-2: (1, "BB"), -1: (1, "BBBB"), 0: (1, "BBBBBB"), 1: (3, "GGGG")},
    # para baixo (fim da batida): a ponta passa da barriga
    "baixa": {2: (3, "GGGGG"), 6: (3, "BBB"), 7: (4, "B")},
    "baixa2": {2: (4, "GGGG"), 3: (3, "G"), 6: (2, "BBBB"), 7: (2, "BB")},
    # para a frente (empurrar, oferecer, entregar)
    "frente": {2: (6, "GGGGGBB"), 3: (8, "GGGBB"), 4: (11, "B")},
    "frente2": {2: (6, "GGGGGBBB"), 3: (8, "GGGBBB")},
    "frente_baixa": {3: (6, "GGGGG"), 4: (8, "GGGBB"), 5: (10, "BBB")},
    # erguida na vertical atras da cabeca, ponta na linha 0 (segurando a caixa)
    "cima": {-6: (5, "B"), -5: (5, "BB"), -4: (5, "BB"), -3: (5, "BB"), -2: (5, "BB"), -1: (5, "BB"),
             0: (4, "BBB"), 1: (7, "G"), 2: (7, "G")},
    "cima2": {-6: (6, "B"), -5: (5, "BB"), -4: (5, "BB"), -3: (5, "BB"), -2: (5, "BB"),
              -1: (5, "BB"), 0: (4, "BBB"), 1: (7, "G"), 2: (6, "G")},
    # estufada para o alto e para tras (coragem, comemora)
    "viva": {-4: (2, "B"), -3: (2, "BB"), -2: (3, "BB"), -1: (3, "BBG"), 0: (3, "BBBG"),
             1: (2, "GGGGG")},
}

# Caudas: relativas a (bx, T)
CAUDAS = {
    "b": {},                                     # recolhida (canto redondo)
    "n": {"A": [(0, 0)]},                        # normal (ponta do canto, como no aprovado)
    "c": {"B": [(1, 0)], "A": [(0, 0)]},         # erguida 1 px
    "cc": {"B": [(1, 0), (1, -1), (2, 0)], "A": [(0, -1)]},  # bem erguida (ponta 2 px)
}


# ------------------------------------------------------------------ o boneco
def linha(x0, y0, x1, y1):
    pts, dx, dy = [], abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            return pts
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def pato(p):
    """Desenha um quadro 16x16 a partir do dicionario de pose p. Devolve grade [y][x]."""
    g = [[None] * S for _ in range(S)]
    bx, by, sq = p.get("bx", 0), p.get("by", 0), p.get("sq", 0)
    hx, hy = p.get("hx", 0), p.get("hy", 0)
    bot = 11 + by
    top = 7 + by + sq
    T = top - 1
    larg = p.get("larg", 0)  # corpo mais largo para a frente (achatado)

    def put(x, y, cor):
        if 0 <= x < S and 0 <= y < S:
            g[y][x] = cor

    # corpo
    for y in range(top, bot + 1):
        x0 = (1 if y < bot else 2) + bx
        x1 = 10 + bx + larg + (1 if p.get("peito") and top <= y <= top + 2 else 0)
        for x in range(x0, x1 + 1):
            put(x, y, B)
    # cabeca e pescoco
    hl = 8 + bx + hx           # primeira coluna do miolo da cabeca
    ht = 1 + by + sq + hy      # primeira linha do miolo da cabeca
    for y in range(ht, ht + 5):
        for x in range(hl, hl + 4):
            put(x, y, B)
    nx0, nx1 = 8 + bx + min(hx, 0), 10 + bx + max(hx, 0)
    for y in range(ht + 5, top):
        for x in range(nx0, nx1 + 1):
            put(x, y, B)
    # sombras do miolo: pescoco a direita, barriga embaixo
    if p.get("sombra", True):
        nsx = hl + 2
        for y in range(ht + 5, top + 1):
            if 0 <= y < S and 0 <= nsx < S and g[y][nsx] == B:
                g[y][nsx] = G
        for x in range(4 + bx, 9 + bx + larg):
            if 0 <= bot < S and 0 <= x < S and g[bot][x] == B:
                g[bot][x] = G
    # cauda
    forc = []
    cau = CAUDAS[p.get("cauda", "n")]
    for x, y in cau.get("B", []):
        put(bx + x, T + y, B)
    forc += [(bx + x, T + y, A) for x, y in cau.get("A", [])]
    # pernas (de tras primeiro, a da frente por cima)
    for cor, perna in (("F", p.get("pt")), ("E", p.get("pf"))):
        if not perna:
            continue
        hipx, fx, fy, toes = perna
        cc = F if cor == "F" else E
        hipx += bx
        fx += bx
        for x, y in linha(hipx, bot + 1, fx, fy):
            put(x, y, cc)
        for dx, dy in toes:
            put(fx + dx, fy + dy, cc)
    # asa
    for ry, (x0, s) in ASAS[p.get("asa")].items():
        for i, ch in enumerate(s):
            x, y = bx + x0 + i, T + ry
            if ch == "B":
                put(x, y, B)
            elif ch == "G":
                if 0 <= x < S and 0 <= y < S and g[y][x] is not None:
                    g[y][x] = G
                else:
                    put(x, y, B)
            elif ch == "_":
                put(x, y, None)
            elif ch == "A":
                forc.append((x, y, A))
    # enfeites que entram na silhueta (ganham o contorno do pato)
    for x, y, cor in p.get("pre", []):
        put(x, y, cor)
    # contorno externo
    contorna(g, A)
    for x, y, cor in forc:
        if 0 <= x < S and 0 <= y < S and g[y][x] is None:
            g[y][x] = cor
    # bico
    hxo = hl + 4               # coluna do contorno da frente da cabeca
    bico(g, hxo, ht - 1, p.get("bico", "f"))
    # olho
    olho(g, hl + 2, ht + 2, p.get("olho", "o"), p.get("fase_olho", 0))
    # enfeites por cima (ja com o proprio contorno)
    for x, y, cor in p.get("pos", []):
        put(x, y, cor)
    return g


def contorna(g, cor, viz=V4):
    alvo = set()
    for y in range(S):
        for x in range(S):
            if g[y][x] is None:
                continue
            for dx, dy in viz:
                nx, ny = x + dx, y + dy
                if 0 <= nx < S and 0 <= ny < S and g[ny][nx] is None:
                    alvo.add((nx, ny))
    for x, y in alvo:
        g[y][x] = cor


def bico(g, hxo, ht0, tipo):
    """hxo: coluna do contorno da frente da cabeca; ht0: linha do contorno de cima da cabeca."""
    y = ht0 + 4
    if tipo == "f":       # fechado
        miolo = [(hxo + i, y, E) for i in range(3)] + [(hxo + i, y + 1, F) for i in range(3)]
    elif tipo == "a":     # aberto (grasnando)
        miolo = [(hxo + i, y - 1, E) for i in range(3)] + [(hxo + 1, y, BOCA), (hxo + 2, y, BOCA)] + \
                [(hxo, y, F), (hxo, y + 1, F), (hxo + 1, y + 1, F)]
    elif tipo == "m":     # entreaberto
        miolo = [(hxo + i, y, E) for i in range(3)] + [(hxo, y + 1, F), (hxo + 1, y + 1, F)] + \
                [(hxo + 2, y + 1, BOCA)]
    elif tipo == "baixo":  # apontando para baixo (cabeca abaixada, pegando algo)
        miolo = [(hxo, y, E), (hxo + 1, y, E), (hxo, y + 1, F), (hxo + 1, y + 1, F), (hxo + 1, y + 2, F)]
    else:
        return
    pts = set()
    for x, yy, cor in miolo:
        if 0 <= x < S and 0 <= yy < S:
            g[yy][x] = cor
            pts.add((x, yy))
    for x, yy in pts:
        for dx, dy in V4:
            nx, ny = x + dx, yy + dy
            if 0 <= nx < S and 0 <= ny < S and g[ny][nx] is None:
                g[ny][nx] = A if nx == hxo else D


def olho(g, ex, ey, tipo, fase=0):
    def put(x, y, cor):
        if 0 <= x < S and 0 <= y < S and g[y][x] is not None:
            g[y][x] = cor
    if tipo == "o":
        put(ex, ey, OLHO)
    elif tipo == "p":       # piscando: a palpebra fechada e uma linha de 2 px #262b44
        put(ex, ey, A)
        put(ex - 1, ey, A)
    elif tipo == "meio":    # meio fechado: a palpebra (#262b44) desce e cobre metade do olho
        put(ex, ey, OLHO)
        put(ex - 1, ey, A)
        put(ex, ey - 1, A)
    elif tipo == "fechado":  # apertado de dor
        put(ex - 1, ey, A)
        put(ex, ey, A)
    elif tipo == "dor":     # apertado com a ruga em cima
        put(ex - 1, ey, A)
        put(ex, ey, A)
        put(ex + 1, ey - 1, A)
    elif tipo == "bravo":   # sobrancelha franzida
        put(ex, ey, OLHO)
        put(ex - 1, ey - 1, A)
        put(ex, ey - 1, A)
    elif tipo == "esforco":  # olho apertado de forca
        put(ex - 1, ey, A)
        put(ex, ey, A)
        put(ex - 1, ey - 1, A)
    elif tipo == "arregalado":
        put(ex, ey, OLHO)
        put(ex - 1, ey - 2, A)
        put(ex, ey - 2, A)
    elif tipo == "feliz":   # ^
        put(ex - 1, ey, A)
        put(ex, ey - 1, A)
        put(ex + 1, ey, A)
    elif tipo == "x":
        for d in range(3):
            put(ex - 1 + d, ey - 1 + d, A)
            put(ex + 1 - d, ey - 1 + d, A)
    elif tipo == "roda":    # olho rodando (tonto): pupila anda num quadrado de 2x2
        dx, dy = ((0, 0), (0, 1), (-1, 1), (-1, 0))[fase % 4]
        put(ex + dx, ey + dy, OLHO)
        put(ex - 1 - dx, ey + 1 - dy, G)


# ------------------------------------------------------------------ utilidades de grade
def copia(g):
    return [list(r) for r in g]


def tinge(g, mapa):
    return [[mapa.get(px, px) if px is not None else None for px in r] for r in g]


def roda90(g, vezes):
    for _ in range(vezes % 4):
        g = [[g[S - 1 - x][y] for x in range(S)] for y in range(S)]
    return g


def desloca(g, dx, dy):
    out = [[None] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            if g[y][x] is not None and 0 <= x + dx < S and 0 <= y + dy < S:
                out[y + dy][x + dx] = g[y][x]
    return out


def pinta(g, pts):
    out = copia(g)
    for x, y, cor in pts:
        if 0 <= x < S and 0 <= y < S:
            out[y][x] = cor
    return out


def mapa_pts(x0, y0, linhas, cores):
    """Desenho em texto -> lista de pontos (x, y, cor). '.' = nada."""
    pts = []
    for j, s in enumerate(linhas):
        for i, ch in enumerate(s):
            if ch != ".":
                pts.append((x0 + i, y0 + j, cores[ch]))
    return pts


# ------------------------------------------------------------------ pernas
def perna(hip, dx, fy, toe=((1, 0),)):
    return (hip, hip + dx, fy, toe)


EM_PE_T = (5, 5, 14, ((1, 0),))
EM_PE_F = (8, 8, 14, ((1, 0),))
FR = ((1, 0),)          # dedo para a frente
TR = ((-1, 0),)         # dedo para tras (pe erguido atras)
BX = ((0, 1),)          # dedo para baixo (pe solto no ar)
BXF = ((1, 1),)
NADA = ()

# ciclo de corrida de UMA perna (dx do pe em relacao ao quadril, linha do pe, dedo); 16 fases
CORRIDA = [(2, 14, FR), (1, 14, FR), (0, 14, FR), (-1, 14, FR), (-2, 14, FR), (-3, 14, TR),
           (-3, 13, TR), (-2, 13, TR), (-1, 13, TR), (0, 13, FR), (1, 13, FR), (2, 13, FR),
           (3, 13, FR), (3, 13, BXF), (3, 14, FR), (2, 14, FR)]


def pernas_ciclo(ciclo, i, desc=8, ht=5, hf=8):
    a = ciclo[i % 16]
    b = ciclo[(i + desc) % 16]
    return (ht, ht + a[0], a[1], a[2]), (hf, hf + b[0], b[1], b[2])


# ------------------------------------------------------------------ animacoes
def P(**kw):
    return kw


def base(**kw):
    p = dict(pt=EM_PE_T, pf=EM_PE_F, asa="f0", cauda="n")
    p.update(kw)
    return p


def parado():
    # Tres ciclos defasados, para que todo quadro tenha alguma parte em outra posicao:
    #  - respiracao (periodo 16): o corpo desce 1 px nos quadros 4-11 (joelho dobra);
    #  - aceno de cabeca (periodo 16, defasado 4): a cabeca desce 1 px nos quadros 8-15;
    #    juntos dao 4 blocos de 4 quadros com corpo/cabeca em alturas diferentes;
    #  - dentro de cada bloco a cauda (periodo 8) e a dobra da asa (periodo 4) passam por 4
    #    combinacoes que diferem 4 px ou mais entre si; piscada (palpebra #262b44) em 13-14.
    resp = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0]
    cab = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1]
    cau = ["n", "c", "cc", "c", "c", "n", "b", "c", "cc", "c", "n", "c", "c", "n", "b", "c"]
    asa = ["f0", "f2", "f3", "f4", "f3", "f4", "f2", "f1", "f3", "f4", "f0", "f2", "f1", "f4", "f2", "f3"]
    olh = ["o"] * 16
    olh[13] = "meio"
    olh[14] = "p"
    return [base(by=resp[i], hy=cab[i] - resp[i], cauda=cau[i], asa=asa[i], olho=olh[i],
                 pt=(5, 5, 14, FR), pf=(8, 8, 14, FR)) for i in range(N)]


def correndo():
    # duas passadas: cada perna faz o ciclo de 16 fases (a outra defasada 8); corpo desce 1 px no
    # contato, cabeca acompanha com 1 quadro de atraso, asa balanca em 4 posicoes, cauda sacode.
    bob = [0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0]
    asas = ["f1", "f2", "f3", "f3", "f2", "f1", "f0", "f4", "f1", "f2", "f3", "f3", "f2", "f1", "f0", "f4"]
    caud = ["n", "n", "b", "b", "n", "c", "c", "n", "n", "n", "b", "b", "n", "c", "cc", "c"]
    out = []
    for i in range(N):
        pt, pf = pernas_ciclo(CORRIDA, i)
        hb = bob[(i - 1) % 16]
        out.append(P(by=bob[i], hy=max(0, hb - bob[i]), pt=pt, pf=pf, asa=asas[i], cauda=caud[i],
                     bico="f"))
    return out


# andar calmo de UMA perna (dx do pe em relacao ao quadril, linha do pe, dedo): passada curta
# (o pe anda so de -1 a +1), 8 quadros apoiado e 8 erguido 1 px; a outra perna defasada 8
ANDAR = [(1, 14, FR), (1, 14, FR), (0, 14, FR), (0, 14, FR), (0, 14, FR), (-1, 14, FR),
         (-1, 14, FR), (-1, 14, TR), (-1, 13, TR), (-1, 13, TR), (0, 13, TR), (0, 13, FR),
         (1, 13, FR), (1, 13, FR), (1, 14, FR), (1, 14, FR)]


def andando():
    # gingado de pato, bem diferente da corrida: corpo ereto (sem inclinar), passada curta, asa
    # parada. O corpo e a cabeca gingam 1 px para a frente e para tras com o passo (periodo 16:
    # o peso passa de um pe para o outro), a cabeca balanca para a frente e para tras como a de
    # um pato (periodo 8) e o corpo afunda 1 px na troca de pe (quadros 15-0 e 7-8).
    ginga = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, -1, -1, -1, -1, 0]
    cab_x = [-1, -1, -1, -1, 0, 1, 0, -1] * 2  # recua devagar, da a bicada para a frente
    afunda = [1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1]
    caud = ["n", "c", "c", "n", "b", "b", "n", "n", "c", "cc", "cc", "c", "n", "b", "b", "n"]
    out = []
    for i in range(N):
        a = ANDAR[i]
        b = ANDAR[(i + 8) % 16]
        bx = ginga[i]
        # os pes apoiados ficam parados no chao: compensa o gingado do corpo
        pt = (5, 5 + a[0] - bx, a[1], a[2])
        pf = (8, 8 + b[0] - bx, b[1], b[2])
        out.append(P(bx=bx, by=afunda[i], hx=cab_x[i], pt=pt, pf=pf, asa="f0", cauda=caud[i]))
    return out


# ---- no ar
PERNAS_SUBIDA = ((5, 4, 13, FR), (8, 8, 13, FR))       # recolhidas
PERNAS_ESTICADAS = ((5, 4, 14, BX), (8, 8, 14, BX))    # esticadas para baixo (impulso)
PERNAS_SOLTAS = ((5, 5, 14, BX), (8, 9, 14, FR))


def pulando():
    # sai do chao esticado, a asa sobe e bate uma vez, as pernas recolhem; os ultimos quadros
    # ja sao a pose de subida (que fica segurada), com a cauda e a asa assentando.
    seq = [
        # (by, sq, asa, pernas(t,f), cauda, olho, bico)
        (0, 0, "f0", ((5, 4, 14, BX), (8, 9, 14, BXF)), "b", "o", "f"),
        (0, 0, "meia", ((5, 4, 14, BX), (8, 8, 14, BX)), "b", "o", "f"),
        (0, 0, "alta", ((5, 4, 14, BX), (8, 8, 14, BX)), "n", "o", "m"),
        (0, 0, "alta2", ((5, 4, 14, TR), (8, 8, 14, BX)), "n", "o", "m"),
        (0, 0, "alta3", ((5, 4, 13, TR), (8, 8, 14, BX)), "c", "o", "f"),
        (0, 0, "alta2", ((5, 4, 13, TR), (8, 7, 13, BX)), "c", "o", "f"),
        (0, 0, "tras2", ((5, 4, 13, TR), (8, 7, 13, FR)), "c", "o", "f"),
        (0, 0, "tras", ((5, 4, 13, FR), (8, 7, 13, FR)), "cc", "o", "f"),
        (0, 0, "meia", ((5, 4, 13, FR), (8, 8, 13, FR)), "cc", "o", "f"),
        (0, 0, "f3", ((5, 4, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
        (0, 0, "baixa", ((5, 5, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
        (0, 0, "baixa2", ((5, 5, 13, FR), (8, 8, 13, FR)), "n", "o", "f"),
        (0, 0, "f2", ((5, 4, 13, FR), (8, 8, 13, FR)), "n", "o", "f"),
        (0, 0, "f1", ((5, 4, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
        (0, 0, "meia", ((5, 4, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
        (0, 0, "meia2", ((5, 4, 13, FR), (8, 8, 13, FR)), "c", "o", "f"),
    ]
    return [P(by=b, sq=s, asa=a, pt=pp[0], pf=pp[1], cauda=ca, olho=o, bico=bi)
            for b, s, a, pp, ca, o, bi in seq]


def apice():
    # no alto: a asa bate de novo (meia -> alta -> tras -> baixa -> meia) e as pernas descem
    # de recolhidas para soltas; termina na pose que a queda comeca.
    pernas = [((5, 4, 13, FR), (8, 8, 13, FR))] * 3 + \
             [((5, 4, 13, FR), (8, 8, 14, FR))] * 3 + \
             [((5, 4, 14, FR), (8, 8, 14, FR))] * 3 + \
             [((5, 5, 14, BX), (8, 8, 14, FR))] * 3 + \
             [((5, 5, 14, BX), (8, 9, 14, FR))] * 4
    asas = ["meia2", "alta", "alta2", "alta3", "alta2", "tras2", "tras", "meia", "f3", "baixa",
            "baixa2", "f2", "meia", "alta", "alta2", "meia2"]
    caud = ["c", "c", "cc", "cc", "c", "c", "n", "n", "b", "b", "n", "n", "c", "c", "n", "n"]
    olh = ["o"] * 16
    olh[8] = "meio"
    bic = ["f"] * 16
    bic[3] = bic[4] = "m"
    return [P(asa=asas[i], pt=pernas[i][0], pf=pernas[i][1], cauda=caud[i], olho=olh[i], bico=bic[i])
            for i in range(N)]


def caindo():
    # asa batendo em 8 posicoes (duas batidas por laco), pernas pedalando soltas num ciclo de 16
    asas = ["alta", "alta2", "alta3", "alta2", "meia2", "meia", "f3", "baixa",
            "alta", "alta2", "alta3", "tras2", "tras", "meia", "f2", "baixa2"]
    pt = [(5, 5, 14, BX), (5, 5, 14, BX), (5, 4, 14, BX), (5, 4, 14, BX), (5, 4, 13, BX), (5, 4, 13, BX),
          (5, 5, 13, BX), (5, 5, 13, BX), (5, 6, 14, BX), (5, 6, 14, BX), (5, 5, 14, BX), (5, 5, 14, FR),
          (5, 4, 14, FR), (5, 4, 13, FR), (5, 5, 13, FR), (5, 5, 14, FR)]
    pf = [pt[(i + 8) % 16] for i in range(16)]
    pf = [(8, 8 + (x - 5), y, t) for _, x, y, t in pf]
    caud = ["c", "c", "cc", "cc", "c", "n", "n", "c", "c", "cc", "cc", "c", "c", "n", "n", "c"]
    bic = ["f"] * 16
    bic[2] = bic[10] = "m"
    return [P(asa=asas[i], pt=pt[i], pf=pf[i], cauda=caud[i], bico=bic[i]) for i in range(N)]


# fim da batida com o corpo encolhido: a asa desce colada ao corpo, sem passar da barriga
# (a base do corpo continua fechada por um contorno reto)
ASAS["baixa_c"] = {2: (3, "GGGGG"), 3: (4, "GGGG"), 4: (5, "GGG")}
ASAS["baixa_c2"] = {2: (4, "GGGG"), 3: (3, "GGGGG"), 4: (3, "GG")}


def pulo_duplo():
    # batida forte: corpo encolhido (pernas recolhidas), asa em 4 posicoes duas vezes (a 2a mais
    # ampla), cabeca baixa no esforco e terminando na pose de subida.
    seq = [
        ("meia", 1, 0, "b", "esforco", "f", ((5, 4, 12, FR), (8, 8, 12, FR))),
        ("alta2", 1, 0, "b", "esforco", "f", ((5, 4, 12, FR), (8, 8, 12, FR))),
        ("alta3", 1, 0, "n", "esforco", "m", ((5, 4, 12, FR), (8, 7, 12, FR))),
        ("tras2", 1, 1, "n", "esforco", "m", ((5, 4, 12, FR), (8, 7, 12, FR))),
        ("tras", 1, 1, "c", "esforco", "f", ((5, 4, 12, FR), (8, 8, 12, FR))),
        ("baixa_c", 1, 1, "cc", "o", "f", ((5, 5, 12, FR), (8, 8, 12, FR))),
        ("baixa_c2", 1, 0, "cc", "o", "f", ((5, 5, 12, FR), (8, 8, 12, FR))),
        ("f2", 1, 0, "cc", "o", "f", ((5, 5, 12, FR), (8, 9, 12, FR))),
        ("meia2", 1, 0, "c", "esforco", "f", ((5, 4, 12, FR), (8, 9, 12, FR))),
        ("alta3", 1, 0, "c", "esforco", "a", ((5, 4, 12, FR), (8, 8, 12, FR))),
        ("tras2", 0, 0, "n", "o", "a", ((5, 4, 13, FR), (8, 8, 12, FR))),
        ("baixa", 0, 0, "n", "o", "m", ((5, 5, 13, FR), (8, 8, 13, FR))),
        ("baixa2", 0, 0, "c", "o", "f", ((5, 5, 13, FR), (8, 8, 13, FR))),
        ("f3", 0, 0, "c", "o", "f", ((5, 4, 13, FR), (8, 8, 13, FR))),
        ("meia", 0, 0, "cc", "o", "f", ((5, 4, 13, FR), (8, 8, 13, FR))),
        ("meia2", 0, 0, "c", "o", "f", ((5, 4, 13, FR), (8, 8, 13, FR))),
    ]
    return [P(asa=a, by=b, hy=h, cauda=ca, olho=o, bico=bi, pt=pp[0], pf=pp[1])
            for a, b, h, ca, o, bi, pp in seq]


def pousando():
    # impacto em pixels inteiros: achata 2 px e alarga, asas abrem, a cabeca chega atrasada
    # (desce 1 px a mais que o corpo: o "overshoot") e tudo volta ao pato parado.
    seq = [
        # by sq larg hy asa cauda olho pernas
        (1, 0, 0, 0, "alta", "c", "o", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (2, 0, 1, 0, "alta2", "cc", "fechado", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (2, 1, 1, 0, "tras2", "cc", "fechado", ((5, 4, 14, FR), (8, 10, 14, FR))),
        (2, 1, 1, 1, "tras", "c", "fechado", ((5, 4, 14, FR), (8, 10, 14, FR))),
        (2, 0, 1, 1, "meia", "c", "meio", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (2, 0, 0, 1, "meia2", "n", "o", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (1, 0, 0, 1, "f3", "n", "o", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (1, 0, 0, 0, "f2", "b", "o", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (0, 0, 0, 1, "f2", "b", "o", ((5, 5, 14, FR), (8, 9, 14, FR))),
        (0, 0, 0, 1, "f1", "n", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f1", "cc", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f3", "c", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f4", "n", "meio", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f2", "b", "p", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f4", "c", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f0", "n", "o", ((5, 5, 14, FR), (8, 8, 14, FR))),
    ]
    return [P(by=b, sq=s, larg=l, hy=h, asa=a, cauda=ca, olho=o, pt=pp[0], pf=pp[1])
            for b, s, l, h, a, ca, o, pp in seq]


# ---- carregando a caixa (asa em pe atras da cabeca, ponta na linha 0)
# a asa erguida tremendo: a beirada de tras alarga 1 px (a asa fica encostada na cabeca,
# sem abrir um vao de contorno duplo entre as duas)
ASAS["cima_e"] = {-6: (4, "BB"), -5: (4, "BBB"), -4: (4, "BBB"), -3: (4, "BBB"), -2: (4, "BBB"),
                  -1: (4, "BBB"), 0: (3, "BBBB"), 1: (7, "G"), 2: (7, "G")}
ASAS["cima_e2"] = {-6: (4, "B"), -5: (4, "BBB"), -4: (4, "BBB"), -3: (4, "BBB"), -2: (4, "BBB"),
                   -1: (4, "BBB"), 0: (3, "BBBB"), 1: (6, "G"), 2: (6, "G")}


def _ponta_na_caixa(asa, by):
    """Com o corpo 1 px mais baixo, a ponta da asa estica 1 px para continuar na caixa (linha 0)."""
    if not by:
        return []
    x0, s = ASAS[asa][-6]
    return [(x0 + k, 0, B) for k, ch in enumerate(s) if ch == "B"]


def carregando_parado():
    # a caixa pesa: os joelhos dobram (o corpo desce 1 px num periodo de 8, pernas mais curtas);
    # as asas erguidas tremem 1 px de um lado para o outro num periodo de 4 (fora de fase com
    # os joelhos), a cauda sobe e desce num periodo de 16 e ha uma piscada em 10-11.
    joel = [0, 0, 1, 1, 1, 1, 0, 0] * 2
    asas = ["cima", "cima2", "cima_e", "cima_e2"] * 4
    cau = ["n", "c", "cc", "cc", "cc", "cc", "cc", "cc", "cc", "cc", "c", "n", "b", "b", "b", "b"]
    olh = ["o"] * 16
    olh[10], olh[11] = "meio", "p"
    out = []
    for i in range(N):
        out.append(P(by=joel[i], asa=asas[i], cauda=cau[i], olho=olh[i], pt=(5, 5, 14, FR),
                     pf=(8, 8, 14, FR), pre=_ponta_na_caixa(asas[i], joel[i])))
    return out


def carregando_correndo():
    bob = [0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0]
    caud = ["n", "b", "b", "n", "c", "c", "n", "n", "n", "b", "b", "n", "c", "cc", "c", "n"]
    out = []
    for i in range(N):
        pt, pf = pernas_ciclo(CORRIDA, i)
        a = "cima" if (i // 2) % 2 == 0 else "cima2"
        p = P(by=bob[i], pt=pt, pf=pf, asa=a, cauda=caud[i])
        if bob[i]:
            p["pre"] = [(5, 0, B), (6, 0, B)] if a == "cima" else [(6, 0, B)]
        out.append(p)
    return out


def empurrando():
    # inclinado: corpo 1 px para a frente, cabeca baixa e a frente, asa esticada encostada na caixa
    # (x=15); passos curtos e lentos, olho apertado, a cauda sobe a cada empurrao.
    ciclo = [(1, 14, FR), (1, 14, FR), (0, 14, FR), (0, 14, FR), (-1, 14, FR), (-1, 14, FR),
             (-2, 14, FR), (-2, 13, TR), (-1, 13, TR), (-1, 13, FR), (0, 13, FR), (1, 13, FR),
             (2, 13, FR), (2, 14, FR), (2, 14, FR), (2, 14, FR)]
    bob = [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0]
    caud = ["c", "cc", "cc", "c", "n", "n", "c", "c", "c", "cc", "cc", "c", "n", "n", "c", "c"]
    olh = ["esforco"] * 16
    olh[7] = olh[15] = "fechado"
    out = []
    for i in range(N):
        a = ciclo[i]
        b = ciclo[(i + 8) % 16]
        pt = (6, 6 + a[0], a[1], a[2])
        pf = (9, 9 + b[0], b[1], b[2])
        wing = {2: (7, "GGGGGBBB"), 3: (9, "GGBBBB")} if bob[i] == 0 else {2: (8, "GGGGBBB"), 3: (9, "GGBBB")}
        ASAS["_emp%d" % i] = wing
        out.append(P(bx=1, by=bob[i], hx=0, hy=2 - bob[i] + (1 if i in (4, 12) else 0), asa="_emp%d" % i,
                     pt=pt, pf=pf, cauda=caud[i], olho=olh[i], bico="f" if i % 8 else "m"))
    return out


# ---- dano e morte
def dano():
    # encolhe, joga a cabeca para tras com o olho fechado e o bico aberto, recua e se recupera.
    # O flash (vermelho/rosa) fica so no miolo e so em 3 quadros; o contorno e sempre #262b44.
    seq = [
        # hx hy by sq asa cauda olho bico bx pernas
        (-1, 0, 1, 0, "alta", "cc", "dor", "a", 0, ((5, 4, 14, FR), (8, 8, 14, FR))),
        (-2, 0, 1, 1, "alta2", "cc", "dor", "a", 0, ((5, 4, 14, FR), (8, 8, 14, FR))),
        (-2, 1, 2, 0, "alta3", "c", "dor", "a", 0, ((5, 4, 14, FR), (8, 7, 14, FR))),
        (-2, 1, 2, 0, "alta2", "c", "dor", "m", 0, ((5, 4, 14, FR), (8, 7, 14, FR))),
        (-1, 1, 2, 0, "meia2", "n", "fechado", "m", 0, ((5, 4, 14, FR), (8, 7, 14, FR))),
        (-1, 0, 2, 0, "meia", "n", "fechado", "f", 0, ((5, 4, 14, FR), (8, 7, 14, FR))),
        (-1, 0, 1, 0, "tras", "b", "fechado", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 1, 0, "tras2", "b", "fechado", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 1, 1, 0, "baixa", "n", "meio", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 1, 0, 0, "baixa2", "n", "meio", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f3", "c", "o", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f2", "c", "o", "m", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f1", "n", "p", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f4", "n", "o", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 1, 0, 0, "f4", "b", "o", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, 0, 0, "f0", "c", "o", "f", 0, ((5, 5, 14, FR), (8, 8, 14, FR))),
    ]
    flash = {0: {B: VERM, G: VERM_ESC}, 1: {B: ROSA, G: VERM}, 3: {B: ROSA, G: VERM}}
    out = []
    for i, (hx, hy, by, sq, a, ca, o, bi, bx, pp) in enumerate(seq):
        g = pato(P(hx=hx, hy=hy, by=by, sq=sq, asa=a, cauda=ca, olho=o, bico=bi, bx=bx, pt=pp[0], pf=pp[1]))
        if i in flash:
            g = tinge(g, flash[i])
        out.append(g)
    return out


def deitado(a, b, cinza, quica=0, asa_solta=False):
    """Pato caido de costas, na horizontal: barriga para cima, cabeca encostada no chao a
    direita (olho em X, bico entreaberto), pes para o alto; a e b = altura de cada perna (0-2)."""
    g = [[None] * S for _ in range(S)]

    def put(x, y, cor=B):
        if 0 <= x < S and 0 <= y < S:
            g[y][x] = cor
    for y, (x0, x1) in ((10, (3, 9)), (11, (1, 10)), (12, (1, 10)), (13, (1, 10)), (14, (2, 9))):
        for x in range(x0, x1 + 1):
            put(x, y - quica)
    for y in range(11, 15):
        for x in range(10, 14):
            put(x, y - quica)
    for x in range(4, 9):
        put(x, 10 - quica, G)          # a barriga (agora em cima) na sombra
    for x in range(3, 8):
        put(x, 12 - quica, G)          # dobra da asa
    put(2, 11 - quica, G)
    if asa_solta:                      # ainda no ar: a asa de cima solta, abanando para o alto
        for x, y in ((2, 10), (2, 9), (1, 9), (1, 8)):
            put(x, y - quica)
    pts = set()
    for hip, alto, cor in ((4, a, F), (7, b, E)):
        topo = 8 - alto - quica
        for y in range(topo, 10 - quica):
            put(hip, y, cor)
            pts.add((hip, y))
        put(hip + 1, topo, cor)
    contorna(g, A)
    if 0 <= 12 - quica < S:
        g[12 - quica][0] = A           # ponta da cauda
    bico(g, 14, 8 - quica, "m")
    olho(g, 12, 12 - quica, "x")
    return tinge(g, cinza)


GIRO_A = [  # rodopio (a), desenhado a mao: tombado 45 graus para tras
    "................",
    "...........DDD..",
    "......AAAAADYYD.",
    ".....AWWWWWYYFD.",
    ".....AWAWAWFFD..",
    ".....AWWAWWAD...",
    "....AWWAWAWA....",
    "...AWWWWWWGA....",
    "..AWWGGWWWWGA...",
    "..AWGGWWWWWGA...",
    ".AWWWGWWWWGA....",
    ".AWWWWWWGGAEA...",
    ".AWWWWGGAEEEEA..",
    "AWWWGAAOOOAAA...",
    ".AAAA.AOOOOA....",
    "......AAAAA.....",
]


def _giro_inclinado():
    """Rodopio (a): o pato de lado, tombado 45 graus para tras, desenhado a mao (nao e a matriz
    rodada): cabeca no alto com o olho em X, bico apontando para cima e para a frente, corpo em
    diagonal com a cauda embaixo a esquerda e os pes chutados para a frente."""
    cores = {"A": A, "W": B, "G": G, "Y": E, "F": F, "D": D, "E": E, "O": F}
    g = [[None] * S for _ in range(S)]
    for y, linha_txt in enumerate(GIRO_A):
        for x, ch in enumerate(linha_txt):
            if ch != ".":
                g[y][x] = cores[ch]
    return g


def _giro_de_ponta_cabeca():
    """Rodopio (b): de ponta-cabeca (espelhado na vertical, nao rodado), pes para cima, cabeca
    embaixo a direita com o bico visivel; a luz continua vindo de cima (a sombra vai para as
    costas, que agora ficam embaixo)."""
    g = pato(P(olho="x", bico="a", cauda="c", asa="f2", pt=(5, 4, 14, FR), pf=(8, 9, 14, FR),
               sombra=False))
    g = [list(r) for r in g[::-1]]
    for y in range(S):
        for x in range(S):
            if g[y][x] == E and x >= 12:
                g[y][x] = F
            elif g[y][x] == F and x >= 12:
                g[y][x] = E
    # sombra nas costas (embaixo) e no queixo
    for y in range(S):
        for x in range(S):
            if g[y][x] == B and y + 1 < S and g[y + 1][x] == A:
                g[y][x] = G
    return g


def morte():
    # susto (olho arregalado, penas arrepiadas), encolhe e salta, rodopia em 3 poses desenhadas
    # a mao (tombado 45 graus, de ponta-cabeca, caindo de costas), cai de costas quicando,
    # pedala e para (os 2 ultimos quadros iguais). O cinza entra aos poucos e so no miolo:
    # branco ate o quadro de ponta-cabeca, cinza claro ao cair de costas, cinza depois.
    cinza1 = {B: G, G: CINZA}
    cinza2 = {B: CINZA, G: CINZA_ESC}
    out = []
    out.append(pato(base(olho="arregalado", bico="a", cauda="cc", asa="alta")))
    out.append(_arrepia(pato(base(olho="arregalado", bico="a", cauda="cc", asa="alta2")), 2, 0))
    out.append(pato(base(olho="arregalado", bico="m", cauda="c", asa="alta3", by=1,
                         pt=(5, 4, 14, FR), pf=(8, 9, 14, FR))))
    out.append(pato(P(olho="fechado", bico="a", cauda="cc", asa="tras2", by=1,
                      pt=(5, 4, 13, BX), pf=(8, 8, 13, BX))))
    out.append(_giro_inclinado())
    out.append(_giro_de_ponta_cabeca())
    out.append(deitado(2, 1, cinza1, quica=3, asa_solta=True))
    out.append(deitado(2, 2, cinza1, quica=1))
    for k, (a, b) in enumerate([(2, 0), (1, 2), (0, 2), (2, 1), (1, 0), (0, 1), (1, 1)]):
        out.append(deitado(a, b, cinza1 if k < 2 else cinza2))
    out.append(copia(out[-1]))
    return out


def mergulhando():
    return [_mergulho(i) for i in range(N)]


# mergulhado: deitado na horizontal, cabeca erguida a frente, pes batendo atras (pernada).
# Pecas: cabeca 4x4, corpo comprido, cauda em ponta; a asa e so a dobra (#c0cbdc) remando nas
# costas; cada pe passa por 4 posicoes, o de tras defasado 2 (pernada continua).
MERG_PES = [
    ((0, 0), (-1, 0), (-2, 0)),            # esticado para tras
    ((0, 0), (-1, 1), (-2, 1)),            # descendo
    ((0, 0), (0, 1), (-1, 2), (0, 2)),     # embaixo (empurrao)
    ((0, 0), (1, 0), (1, 1)),              # recolhido para a frente
]
MERG_ASA = [
    {4: (4, "GGGGG")},
    {3: (5, "GGG"), 4: (4, "G")},
    {2: (5, "BB"), 3: (4, "GGGG")},
    {3: (4, "GG"), 4: (6, "GGG")},
    {5: (4, "GGGG"), 6: (3, "G")},
    {4: (3, "G"), 5: (4, "GGGG")},
    {4: (4, "GGGG"), 5: (8, "G")},
    {4: (3, "GGGGG")},
]


def _mergulho(i):
    g = [[None] * S for _ in range(S)]
    ond = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0][i]   # corpo ondulando 1 px
    cab = [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0][i]   # cabeca puxa para cima
    y0 = 4 + ond

    def put(x, y, cor=B):
        if 0 <= x < S and 0 <= y < S:
            g[y][x] = cor
    # corpo
    for y, (x0, x1) in ((3, (3, 9)), (4, (1, 12)), (5, (1, 12)), (6, (1, 11)), (7, (2, 10))):
        for x in range(x0, x1 + 1):
            put(x, y0 + y)
    # cauda em ponta (sobe e desce a cada 4 quadros)
    cauda_alta = [1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1][i]
    if cauda_alta:
        put(1, y0 + 3)
    # cabeca e pescoco
    hy = y0 + 1 - cab
    for y in range(hy, hy + 4):
        for x in range(10, 14):
            put(x, y)
    for y in range(hy + 4, y0 + 4):
        for x in range(10, 13):
            put(x, y)
    # sombras: barriga e debaixo do queixo
    for x in range(3, 9):
        put(x, y0 + 7, G)
    put(11, y0 + 4, G)
    # asa remando (8 posicoes: uma por quadro, duas remadas por laco)
    for ry, (x0, s) in MERG_ASA[i % 8].items():
        for k, ch in enumerate(s):
            x, y = x0 + k, y0 + ry
            if ch == "G" and g[y][x] is not None:
                g[y][x] = G
            else:
                put(x, y, B if ch == "B" else G)
    # pes (de tras primeiro)
    f1 = (i // 2) % 4
    f2 = (f1 + 2) % 4
    for cor, fase, hip in ((F, f2, 3), (E, f1, 6)):
        for dx, dy in MERG_PES[fase]:
            put(hip + dx, y0 + 8 + dy, cor)
    contorna(g, A)
    if not cauda_alta:
        g[y0 + 3][0] = A  # cauda baixa: so a ponta do contorno
    bico(g, 14, hy - 3, "f" if i % 8 != 5 else "m")
    olho(g, 12, hy + 1, "o" if i != 12 else "p")
    return g


def nadando():
    return [_boia(i, nadando=True) for i in range(N)]


def boiando():
    return [_boia(i, nadando=False) for i in range(N)]


AGUA_Y = 10  # primeira linha debaixo d'agua


def _boia(i, nadando):
    """Pato boiando: corpo ate a linha d'agua; embaixo dela so os pes remando."""
    if nadando:
        # fases defasadas de verdade em 16 passos: o corpo ondula 1 px num periodo de 16 (no alto
        # nos quadros 0-7, embaixo nos 8-15), a cabeca acompanha 2 quadros atrasada, os pes remam
        # em 4 posicoes (2 quadros cada, periodo 8) e a asa rema em 4 posicoes fora de fase com
        # os pes (periodo 4); a cauda sacode num periodo de 8 defasado. O quadro i+8 tem sempre
        # o corpo em outra altura.
        bob = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1][i]
        hb = [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1][i]
        asa = ["f0", "f3", "f2", "f4"] * 4
        cau = ["c", "cc", "c", "n", "b", "b", "n", "c", "c", "n", "b", "c", "cc", "cc", "c", "n"]
        olh = ["o"] * 16
    else:
        bob = [0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0][i]
        hb = [0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0][i]
        asa = ["f0", "f0", "f1", "f1", "f2", "f2", "f3", "f3", "f2", "f2", "f1", "f1", "f0", "f4", "f4", "f0"]
        cau = ["n", "n", "c", "c", "cc", "c", "n", "n", "b", "b", "n", "n", "c", "c", "n", "n"]
        olh = ["o"] * 16
        olh[10], olh[11] = "meio", "p"
    p = P(by=bob, hy=(hb - bob) if nadando else max(0, hb - bob), asa=asa[i], cauda=cau[i], olho=olh[i], pt=None, pf=None)
    g = pato(p)
    # corta o corpo na linha d'agua: a linha AGUA_Y vira contorno e o resto some
    corte = AGUA_Y
    for y in range(corte, S):
        for x in range(S):
            g[y][x] = None
    for x in range(S):
        if g[corte - 1][x] is not None:
            if g[corte - 1][x] in (B, G):
                g[corte][x] = A
    # pes remando debaixo d'agua (4 posicoes, defasados)
    if nadando:
        ph = [(i // 2 + k) % 4 for k in (0, 2)]
    else:
        ph = [(i + k) % 4 for k in (0, 2)]
    PES = [((0, 0), (0, 1), (1, 1), (2, 1)), ((0, 0), (-1, 1), (-2, 1), (-3, 2)),
           ((0, 0), (-1, 1), (-2, 2), (-2, 3)), ((0, 0), (0, 1), (1, 2), (2, 2))]
    cheio = set()
    for cor, k, hx in ((F, ph[0], 4), (E, ph[1], 8)):
        for dx, dy in PES[k]:
            x, y = hx + dx, corte + 1 + dy
            if 0 <= x < S and 0 <= y < S:
                g[y][x] = cor
                cheio.add((x, y))
    for x, y in cheio:
        for dx, dy in V4:
            nx, ny = x + dx, y + dy
            if 0 <= nx < S and corte < ny < S and g[ny][nx] is None:
                g[ny][nx] = A
    # ondinha na linha d'agua (atras e na frente do corpo)
    if not nadando:
        rip = [0, 0, 1, 1][(i // 4) % 4]
        xs = [x for x in range(S) if g[corte][x] == A]
        if xs:
            xa, xb = min(xs) - 1 - rip, max(xs) + 1 + rip
            for x in (xa, xb):
                if 0 <= x < S and g[corte][x] is None:
                    g[corte][x] = B
    else:
        xs = [x for x in range(S) if g[corte][x] == A]
        if xs:
            k = i % 4
            for x in (min(xs) - 1 - (k % 2), min(xs) - 2 - (k % 2)):
                if 0 <= x < S and g[corte][x] is None and (k < 2):
                    g[corte][x] = B
            xb = max(xs) + 1
            if xb < S and k in (1, 2):
                g[corte][xb] = B
    return g


# ---- escalando: de costas, agarrado ao cipo (o cipo passa no meio, x=7-8)
# Cabeca redonda em cima (nuca), corpo, cauda em leque embaixo; as asas saem dos ombros para os
# lados e sobem alternadas ate o alto; os pes laranja empurram embaixo, alternados.
COSTAS = {  # linha: (x0, x1) do miolo
    1: (6, 9), 2: (5, 10), 3: (5, 10), 4: (6, 9), 5: (7, 8),
    6: (5, 10), 7: (4, 11), 8: (4, 11), 9: (4, 11), 10: (4, 11), 11: (5, 10), 12: (6, 9),
}


def escalando():
    out = []
    # altura da ponta de cada asa (0 = encolhida no ombro, 5 = esticada la no alto)
    alt = [2, 3, 4, 5, 5, 4, 3, 2, 1, 0, 0, 1, 1, 2, 2, 2]
    bob = [0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0]
    # pe esquerdo: 0 embaixo, 1 subindo, 2 alto (encostado no corpo), 3 empurrando
    pe = [0, 0, 1, 1, 2, 2, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0]
    for i in range(N):
        g = [[None] * S for _ in range(S)]
        y0 = bob[i]

        def put(x, y, cor=B):
            if 0 <= x < S and 0 <= y < S:
                g[y][x] = cor
        for y, (x0, x1) in COSTAS.items():
            for x in range(x0, x1 + 1):
                put(x, y + y0)
        # cauda em leque, balancando em 4 posicoes
        cx = [7, 7, 8, 6][(i // 4) % 4]
        put(cx, 13 + y0)
        put(cx + 1, 13 + y0)
        if (i // 4) % 4 in (2, 3):
            put(cx + (1 if cx == 8 else 0), 14 + y0)
        # sombras: lado direito do corpo e da cabeca, base da nuca
        for y in (2, 3, 4):
            put(COSTAS[y][1], y + y0, G)
        for y in range(8, 12):
            put(COSTAS[y][1], y + y0, G)
        for x in range(6, 10):
            put(x, 12 + y0, G)
        put(7, 5 + y0, G)
        put(8, 5 + y0, G)
        # asas: tira de 2 px saindo do ombro (linha 7) e subindo ate a ponta
        for lado, a in ((-1, alt[i]), (1, alt[(i + 8) % 16])):
            xs = (1, 2) if lado < 0 else (13, 14)
            ombro = 8 + y0
            ponta = ombro - 1 - a
            for y in range(ponta, ombro + 1):
                for x in xs:
                    put(x, y, B)
            put(3 if lado < 0 else 12, ombro, B)   # liga o ombro ao corpo
            put(xs[1] if lado < 0 else xs[0], ombro, G)
            if a >= 4:  # bem no alto, a ponta dobra para dentro e agarra o cipo
                put(3 if lado < 0 else 12, ponta, B)
        # pes
        for lado, k in ((-1, pe[i]), (1, pe[(i + 8) % 16])):
            px = 6 if lado < 0 else 9
            py = [14, 13, 12, 14][k] + y0
            cor = F if lado < 0 else E
            put(px, py, cor)
            put(px + lado, py + (0 if k != 3 else -1), cor)
        contorna(g, A)
        out.append(g)
    return out

# ---- coragem (cutscene inicial): agacha, estufa o peito, ergue a asa, segura e pisca
def coragem():
    seq = [
        # by sq hx hy asa cauda olho bico peito
        (0, 0, 0, 0, "f0", "n", "o", "f", 0),
        (1, 0, 0, 0, "f2", "n", "o", "f", 0),
        (1, 1, 0, 0, "f3", "b", "bravo", "f", 0),
        (2, 0, 0, 1, "f4", "b", "bravo", "f", 0),
        (2, 1, 0, 1, "f2", "b", "fechado", "f", 0),
        (1, 0, 0, 0, "meia", "n", "bravo", "f", 1),
        (0, 0, 0, -0, "meia2", "c", "bravo", "m", 1),
        (0, 0, 0, 0, "alta", "c", "bravo", "a", 1),
        (0, 0, 0, 0, "alta2", "cc", "bravo", "a", 1),
        (0, 0, 0, 0, "viva", "cc", "bravo", "m", 1),
        (0, 0, -1, 0, "viva", "cc", "bravo", "f", 1),
        (0, 0, -1, 0, "alta3", "c", "bravo", "f", 1),
        (0, 0, -1, 0, "viva", "c", "meio", "f", 1),
        (0, 0, -1, 0, "viva", "n", "p", "f", 1),
        (0, 0, -1, 0, "viva", "b", "bravo", "f", 1),
        (0, 0, -1, 0, "alta3", "cc", "bravo", "f", 1),
    ]
    out = []
    for i, (by, sq, hx, hy, a, ca, o, bi, pe) in enumerate(seq):
        out.append(P(by=by, sq=sq, hx=hx, hy=hy, asa=a, cauda=ca, olho=o, bico=bi, peito=pe,
                     pt=(5, 5, 14, FR), pf=(8, 8, 14, FR)))
    return out


# ---- poses de cutscene / tela de resultado (integradas pelos lotes 8 e 10)
FLOR_CORES = {"r": ROSA, "v": VERM, "y": AMAR, "g": VERDE, "k": VERDE_ESC, "c": FOLHA_CONT,
              "o": c("3e2731"), "w": B, "l": AMAR_CL}
FLOR = ["oro", "ryr", "oro"]   # cabeca da flor (3x3) com contorno escuro nos cantos


def flor_pts(x, y, haste=2, cor="r"):
    """Flor pequena: cabeca 3x3 em (x, y) (canto de cima) e haste verde de 'haste' px."""
    linhas = [s.replace("r", cor) for s in FLOR]
    pts = mapa_pts(x, y, linhas, FLOR_CORES)
    for k in range(haste):
        pts.append((x + 1, y + 3 + k, VERDE_ESC))
    return pts


def susto():
    # pula para tras com as penas arrepiadas, olho arregalado, bico aberto; volta tremendo
    seq = [
        # bx by hy asa cauda olho bico pernas arrepio
        (0, 0, 0, "f0", "n", "o", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (0, 1, 0, "f2", "n", "arregalado", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (0, 0, -1, "alta", "cc", "arregalado", "a", ((5, 4, 14, BX), (8, 8, 14, BX)), 1),
        (-1, 0, -1, "alta3", "cc", "arregalado", "a", ((5, 4, 13, BX), (8, 7, 13, BX)), 1),
        (-1, 0, -1, "alta2", "cc", "arregalado", "a", ((5, 4, 13, BX), (8, 8, 13, BX)), 2),
        (-1, 1, 0, "alta", "cc", "arregalado", "a", ((5, 4, 14, FR), (8, 8, 14, FR)), 2),
        (-1, 2, 0, "meia2", "c", "arregalado", "m", ((5, 4, 14, FR), (8, 9, 14, FR)), 1),
        (-1, 1, 0, "meia", "c", "arregalado", "m", ((5, 5, 14, FR), (8, 8, 14, FR)), 1),
        (-1, 1, 0, "alta", "cc", "arregalado", "a", ((5, 5, 14, FR), (8, 8, 14, FR)), 2),
        (-1, 1, 0, "alta2", "cc", "arregalado", "a", ((5, 5, 14, FR), (8, 8, 14, FR)), 1),
        (-1, 0, 0, "meia2", "c", "arregalado", "m", ((5, 5, 14, FR), (8, 8, 14, FR)), 1),
        (-1, 0, 0, "meia", "c", "o", "m", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (-1, 0, 0, "f3", "n", "o", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (-1, 0, 0, "f2", "n", "p", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (-1, 0, 0, "f1", "b", "o", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
        (-1, 0, 0, "f4", "n", "o", "f", ((5, 5, 14, FR), (8, 8, 14, FR)), 0),
    ]
    out = []
    for bx, by, hy, a, ca, o, bi, pp, arr in seq:
        bx = bx + 1  # sobra 1 px a esquerda para recuar
        pts = []
        if arr:
            # penas arrepiadas: pontinhas no alto da cabeca e nas costas
            topo = 0 + by + hy
            pts = [(bx + 9, topo - 1 + 1, A), (bx + 11, topo - 1 + 1, A)] if arr == 1 else \
                  [(bx + 8, topo, A), (bx + 10, topo, A), (bx + 2, 6 + by - 1, A)]
        g = pato(P(bx=bx, by=by, hy=hy, asa=a, cauda=ca, olho=o,
                   bico=bi, pt=pp[0], pf=pp[1]))
        out.append(g if not pts else _arrepia(g, arr, by + hy))
    return out


def _arrepia(g, nivel, dy):
    """Penas arrepiadas: o contorno ganha pontas de 1 px no alto da cabeca e nas costas."""
    out = copia(g)
    topo = min(y for y in range(S) if any(out[y][x] is not None for x in range(S)))
    cols = [x for x in range(S) if out[topo][x] is not None]
    if topo > 0 and cols:
        for x in (cols[0] + 1, cols[-1] - 1)[:nivel]:
            out[topo][x] = B          # tufo de pena: o contorno sobe 1 px nesse ponto
            out[topo - 1][x] = A
    return out


def flor_deitada(x, y, haste=2, cor="r"):
    """Flor na horizontal (segurada pela asa): cabeca 3x3 em (x, y), haste para a esquerda."""
    linhas = [s.replace("r", cor) for s in FLOR]
    pts = mapa_pts(x, y, linhas, FLOR_CORES)
    for k in range(1, haste + 1):
        pts.append((x - k, y + 1, VERDE_ESC))
    return pts


def flor_pendurada(x, y, cor="r"):
    """Flor presa no bico: haste de 1 px em (x+1, y) e a cabeca 3x3 embaixo."""
    linhas = [s.replace("r", cor) for s in FLOR]
    return [(x + 1, y, VERDE_ESC)] + mapa_pts(x, y + 1, linhas, FLOR_CORES)


OFERECE = dict(
    ext=[0, 1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4],
    tremor=[0, 1, 0, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 0],
    olh=["o", "o", "o", "o", "o", "o", "meio", "p", "meio", "o", "o", "o", "o", "o", "meio", "o"],
    cau=["n", "c", "c", "n", "c", "cc", "cc", "c", "cc", "cc", "cc", "c", "n", "b", "b", "b"],
    hy=[0, 0, 0, 1, 2, 2, 2, 1, 0, 1, 1, 0, 0, 1, 2, 2],
)


def oferece_flor(par=None):
    # estende a asa para a frente com a flor na ponta (a flor fica embaixo do bico), olha, pisca
    # timido e segura com a asa tremendo de leve; enquanto segura, a cabeca inclina devagar, a
    # cauda abana e a flor treme, sempre com alguma parte em outra posicao.
    par = par or OFERECE
    ext, tremor, olh, cau, hy = par["ext"], par["tremor"], par["olh"], par["cau"], par["hy"]
    out = []
    for i in range(N):
        e = ext[i]
        wing = {3: (6, "G" * (3 + e // 2) + "B" * (1 + (e + 1) // 2)), 4: (8, "GG" + "B" * (1 + e // 2))}
        ASAS["_of%d" % i] = wing
        ponta = 6 + 3 + e // 2 + 1 + (e + 1) // 2      # primeira coluna depois da asa
        g = pato(P(asa="_of%d" % i, cauda=cau[i], olho=olh[i], hy=hy[i], pt=(5, 5, 14, FR),
                   pf=(8, 8, 14, FR), bico="f"))
        fx = min(ponta + 1, 13)
        flor = flor_deitada(fx, 8 + tremor[i], haste=max(1, fx - ponta + 1))
        out.append(pinta(g, flor))
    return out


def pega_flor():
    # abaixa a cabeca na frente do peito ate a flor no chao, pega pela haste, ergue com a flor
    # pendurada no bico e a recolhe junto ao peito com a asa (fecha os olhos, feliz)
    seq = [
        # by hx hy bico flor
        (0, 0, 0, "f", "chao"), (0, 0, 1, "f", "chao"), (1, 1, 2, "f", "chao"), (1, 1, 3, "m", "chao"),
        (1, 1, 4, "a", "chao"), (1, 1, 4, "f", "bico"), (1, 1, 3, "f", "bico"), (1, 1, 2, "f", "bico"),
        (0, 0, 1, "f", "bico"), (0, 0, 0, "f", "bico"), (0, 0, 0, "f", "bico2"), (0, 0, 0, "f", "peito"),
        (0, 0, 0, "f", "peito2"), (0, 0, 0, "f", "peito3"), (0, 0, 0, "f", "peito4"), (0, 0, 0, "f", "peito5"),
    ]
    olh = ["o"] * 16
    olh[4] = "meio"
    olh[13] = olh[14] = "feliz"
    cau = ["n", "c", "c", "cc", "cc", "c", "c", "n", "n", "b", "n", "c", "c", "n", "b", "n"]
    out = []
    for i, (by, hx, hy, bi, fl) in enumerate(seq):
        asa = "frente_baixa" if fl.startswith("peito") else ("f0" if i % 2 else "f2")
        g = pato(P(by=by, hx=hx, hy=hy, bico=bi, asa=asa, cauda=cau[i], olho=olh[i],
                   pt=(5, 5, 14, FR), pf=(8, 8, 14, FR)))
        hxo = 8 + hx + 4
        by_ = by + hy + 4             # linha de cima do bico
        if fl == "chao":
            pts = flor_pts(13, 11, haste=2)
        elif fl in ("bico", "bico2"):
            pts = flor_pendurada(hxo, by_ + 2 + (1 if fl == "bico2" else 0))
        else:
            k = int(fl[-1]) if fl[-1].isdigit() else 1
            pts = flor_pts(12 - (k >= 3), 7 + (k % 2), haste=3)
        out.append(pinta(g, pts))
    return out


BUQUE = [
    ".ovo.",
    "orvyo",
    "vyroy",
    ".ogo.",
    "..k..",
    "..k..",
]


ENTREGA = dict(
    ext=[0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3],
    inc=[0, 1, 2, 2, 1, 2, 2, 1, 0, 0, 1, 1, 0, 0, 1, 2],
    olh=["o", "o", "o", "o", "fechado", "feliz", "feliz", "feliz", "o", "o", "meio", "p", "o", "feliz",
         "feliz", "o"],
    cau=["n", "c", "c", "cc", "cc", "cc", "c", "cc", "cc", "c", "n", "b", "n", "c", "c", "n"],
    trem=[0, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 1],
)


def entrega(par=None):
    # estende o buque com as asas, inclina a cabeca, espera e sorri (^^); na espera a cabeca,
    # a cauda, o olhar e o buque mudam a cada quadro.
    par = par or ENTREGA
    ext, inc, olh, cau, trem = par["ext"], par["inc"], par["olh"], par["cau"], par["trem"]
    out = []
    for i in range(N):
        e = ext[i]
        wing = {3: (6, "G" * (2 + e) + "B" * (1 + e // 2)), 4: (8, "GG" + "B" * (1 + e // 2))}
        ASAS["_en%d" % i] = wing
        g = pato(P(asa="_en%d" % i, hy=inc[i], hx=0, cauda=cau[i], olho=olh[i],
                   pt=(5, 5, 14, FR), pf=(8, 8, 14, FR)))
        bxq = min(9 + e, 11)
        byq = 7 + (1 if e < 2 else 0) + trem[i]
        out.append(pinta(g, mapa_pts(bxq, byq, BUQUE, FLOR_CORES)))
    return out

def comemora():
    # pulinhos com as asas para cima (laco): agacha, sobe, asas no alto batendo, desce
    seq = [
        # by sq asa cauda olho bico pernas (subida = pernas mais curtas)
        (1, 0, "meia", "n", "feliz", "f", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (1, 0, "meia2", "b", "feliz", "f", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (0, 0, "alta", "c", "feliz", "a", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, "alta3", "cc", "feliz", "a", ((5, 5, 13, FR), (8, 8, 13, FR))),
        (0, 0, "viva", "cc", "feliz", "a", ((5, 5, 14, BX), (8, 8, 14, BX))),
        (0, 0, "alta2", "cc", "feliz", "a", ((5, 4, 14, BX), (8, 8, 14, BX))),
        (0, 0, "viva", "c", "feliz", "m", ((5, 4, 13, FR), (8, 8, 13, FR))),
        (0, 0, "alta3", "c", "feliz", "f", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, "alta", "n", "feliz", "f", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (1, 0, "meia2", "b", "o", "f", ((5, 4, 14, FR), (8, 9, 14, FR))),
        (0, 0, "alta2", "c", "o", "a", ((5, 5, 14, FR), (8, 8, 14, FR))),
        (0, 0, "viva", "cc", "o", "a", ((5, 5, 13, FR), (8, 8, 13, FR))),
        (0, 0, "alta3", "cc", "feliz", "a", ((5, 4, 14, BX), (8, 8, 14, BX))),
        (0, 0, "viva", "cc", "feliz", "m", ((5, 5, 14, BX), (8, 9, 14, BX))),
        (0, 0, "alta2", "c", "feliz", "m", ((5, 5, 13, FR), (8, 8, 13, FR))),
        (0, 0, "meia2", "n", "feliz", "f", ((5, 5, 14, FR), (8, 8, 14, FR))),
    ]
    # no ar o pato sobe 1-2 px: desloca o quadro todo para cima (os pes saem do chao)
    sobe = [0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0]
    out = []
    for i, (by, sq, a, ca, o, bi, pp) in enumerate(seq):
        g = pato(P(by=by + 1, sq=sq, asa=a, cauda=ca, olho=o, bico=bi, pt=pp[0], pf=pp[1]))
        out.append(desloca(g, 0, -sobe[i]) if sobe[i] else g)
    return out


ESTRELA = [".y.", "yly", ".y."]


def tonto():
    # cambaleia para frente e para tras, olho rodando, estrelinhas girando em volta da cabeca
    out = []
    bal = [0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 1, 1, 0, -1]
    hy = [0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0]
    cau = ["n", "c", "cc", "c", "n", "b", "b", "n", "n", "c", "cc", "c", "n", "b", "n", "n"]
    for i in range(N):
        bx = bal[i]
        pt = (5, 5 - bx, 14, FR)
        pf = (8, 8 - bx + (1 if i % 8 < 4 else 0), 14, FR)
        g = pato(P(bx=bx, by=2, hy=hy[i], cauda=cau[i], olho="roda", fase_olho=i, asa="f%d" % (i % 5),
                   bico="m" if i % 4 == 2 else "f", pt=(pt[0] + bx * 0, pt[1], pt[2], pt[3]),
                   pf=(pf[0], pf[1], pf[2], pf[3])))
        # estrelas: 3 pontos girando numa elipse em volta da cabeca (linhas 0-2)
        pts = []
        import math
        for k in range(3):
            ang = (i / 16.0 + k / 3.0) * 2 * math.pi
            x = int(round(9 + bx + 5 * math.cos(ang)))
            y = int(round(1 + 1.2 * math.sin(ang)))
            frente = math.sin(ang) > 0
            if frente:   # estrela da frente: cruz de 3x3 (miolo claro)
                pts += [(x, y, AMAR_CL), (x - 1, y, AMAR), (x + 1, y, AMAR), (x, y - 1, AMAR),
                        (x, y + 1, AMAR)]
            else:        # a de tras, menor, passa atras da cabeca
                pts.append((x, y, AMAR))
        pts = [(x, y, cor) for x, y, cor in pts if 0 <= x < S and 0 <= y < S and g[y][x] is None]
        out.append(pinta(g, pts))
    return out


# ------------------------------------------------------------------ tiras e previa
def quadro(q):
    return q if isinstance(q[0], list) else None


def grade(qs):
    return [pato(q) if isinstance(q, dict) else q for q in qs]


PECAS = [
    # nome do arquivo, funcao, fps da previa
    ("pato_parado", parado, 8),
    ("pato_andando", andando, 12),
    ("pato_correndo", correndo, 32),
    ("pato_pulando", pulando, 32),
    ("pato_apice", apice, 48),
    ("pato_caindo", caindo, 21),
    ("pato_pulo_duplo", pulo_duplo, 32),
    ("pato_pousando", pousando, 48),
    ("pato_nadando", nadando, 16),
    ("pato_boiando", boiando, 8),
    ("pato_mergulhando", mergulhando, 16),
    ("pato_escalando", escalando, 12),
    ("pato_carregando_parado", carregando_parado, 8),
    ("pato_carregando_correndo", carregando_correndo, 24),
    ("pato_empurrando", empurrando, 10),
    ("pato_dano", dano, 32),
    ("pato_morte", morte, 16),
    ("pato_coragem", coragem, 12),
    ("pato_susto", susto, 16),
    ("pato_oferece_flor", oferece_flor, 12),
    ("pato_pega_flor", pega_flor, 12),
    ("pato_entrega", entrega, 12),
    ("pato_comemora", comemora, 16),
    ("pato_tonto", tonto, 12),
]
SEM_LACO = {"pato_pulando", "pato_apice", "pato_pulo_duplo", "pato_pousando", "pato_dano",
            "pato_morte", "pato_coragem", "pato_susto", "pato_oferece_flor", "pato_pega_flor",
            "pato_entrega"}


def para_img(qs):
    im = Image.new("RGBA", (S * len(qs), S), (0, 0, 0, 0))
    px = im.load()
    for i, q in enumerate(qs):
        for y in range(S):
            for x in range(S):
                if q[y][x] is not None:
                    px[i * S + x, y] = q[y][x]
    return im


def confere(nome, qs):
    """Paleta, alfa e desenhos distintos (iguais e so deslocados)."""
    prob = []
    for q in qs:
        for r in q:
            for p in r:
                if p is not None and p not in PAL:
                    prob.append("fora da paleta %s" % (p,))
    chaves = [tuple(tuple(r) for r in q) for q in qs]
    dist = len(set(chaves))

    def forma(q):
        ys = [y for y in range(S) if any(q[y][x] is not None for x in range(S))]
        xs = [x for x in range(S) if any(q[y][x] is not None for y in range(S))]
        return tuple(tuple(q[y][min(xs):max(xs) + 1]) for y in range(min(ys), max(ys) + 1))
    formas = len({forma(q) for q in qs})
    # beirada
    tot = na = 0
    for q in qs:
        for y in range(S):
            for x in range(S):
                if q[y][x] is None:
                    continue
                if any(not (0 <= x + dx < S and 0 <= y + dy < S) or q[y + dy][x + dx] is None for dx, dy in V4):
                    tot += 1
                    na += q[y][x] == A
    return dist, formas, (100 * na // max(1, tot)), sorted(set(prob))[:3]


def main():
    os.makedirs(OUT, exist_ok=True)
    tiras = []
    ok = True
    for nome, fn, fps in PECAS:
        qs = grade(fn())
        assert len(qs) == N, (nome, len(qs))
        dist, formas, beir, prob = confere(nome, qs)
        flag = "" if dist >= 15 and formas >= 15 and beir >= 60 and not prob else "  <-- REVER"
        if flag:
            ok = False
        print("%-26s %2d quadros, %2d distintos, %2d sem deslocamento, contorno %d%% %s%s" % (
            nome, len(qs), dist, formas, beir, " ".join(prob), flag))
        im = para_img(qs)
        tiras.append((nome, im))
        # GIF ampliado sobre o azul do ceu
        frames = []
        for i in range(N):
            f = Image.new("RGBA", (S, S), (118, 194, 246, 255))
            f.alpha_composite(im.crop((i * S, 0, i * S + S, S)))
            if nome in ("pato_nadando", "pato_boiando"):
                ff = f.load()
                for y in range(AGUA_Y, S):
                    for x in range(S):
                        if im.getpixel((i * S + x, y))[3] == 0:
                            ff[x, y] = (0, 153, 219, 255)
            frames.append(f.resize((S * 8, S * 8), Image.NEAREST).convert("P", palette=Image.ADAPTIVE))
        dur = int(round(1000.0 / fps))
        frames[0].save(os.path.join(OUT, "revisao_01_%s.gif" % nome), save_all=True,
                       append_images=frames[1:], duration=dur, loop=0)
    # folha de previa: uma tira por linha, ampliada 6x
    esc = 6
    W = S * N + 4
    H = len(tiras) * (S + 2) + 2
    folha = Image.new("RGBA", (W, H), (118, 194, 246, 255))
    for i, (nome, im) in enumerate(tiras):
        folha.alpha_composite(im, (2, 2 + i * (S + 2)))
    folha = folha.resize((W * esc, H * esc), Image.NEAREST)
    folha.save(os.path.join(OUT, "revisao_01.png"))
    print("previa: tools/arte/saida/revisao_01.png" + ("" if ok else "  (ha tiras a rever)"))
    if "--salvar" in sys.argv:
        for nome, im in tiras:
            im.save(os.path.join(ARTE, nome + ".png"))
        print("salvo: %d tiras em assets/sprites/arte/" % len(tiras))


if __name__ == "__main__":
    main()
