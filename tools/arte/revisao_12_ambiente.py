"""Revisao de arte, lote 12: ambiente e particulas (bichinhos, decalques de chao, bolhas, folha/pena).

Tudo 1:1 (1 px do arquivo = 1 px do jogo), so cores da Endesga 32, alfa 0 ou 255, luz de cima/
esquerda e contorno externo de 1 px na cor da familia. Cada animacao tem 16 quadros e cada quadro
e um desenho diferente (o script confere e para se repetir).

Pecas (quadros lado a lado; linhas empilhadas de cima para baixo):
  ambiente/borboleta.png       128x16  quadros 8x8, centro (4,4). Linha 0 amarela, linha 1 laranja.
                                       Batida de asas em 16 fases (descida e subida com a ponta da
                                       asa dobrando diferente), corpo subindo 1 px na batida.
                                       Contorno 3e2731.
  ambiente/libelula.png        128x8   quadros 8x8, centro (4,4), olhando para a DIREITA. Asas da
                                       frente e de tras batendo defasadas (como a libelula de
                                       verdade) e o rabo curvando. Contorno 3e2731 no corpo E nas
                                       asas (miolo c0cbdc, nervura 8b9bb4; nenhum pixel da borda em
                                       c0cbdc/ffffff, que sao as faixas de baixo do ceu de dia).
                                       Olho 262b44 na cabeca, a direita.
  ambiente/decalques_chao.png  128x72  quadros 8x8 (16 por linha):
                                         linha 0  tufo baixo      (base (4,7))  contorno 193c3e
                                         linha 1  tufo alto       (base (4,7))  contorno 193c3e
                                         linha 2  florzinha branca  (base (4,7)) contorno 193c3e
                                         linha 3  florzinha amarela
                                         linha 4  florzinha rosa
                                         linha 5  florzinha roxa
                                         linha 6  musgo pendurado curto (topo (4,0)) contorno 193c3e
                                         linha 7  musgo pendurado longo (topo (4,0))
                                         linha 8  quadros unicos: 0 pedrinha (3e2731), 1 entulho
                                                  da torre (181425), 2 teia de canto (canto em
                                                  (0,0), espelhar para o canto direito; fio de
                                                  1 px sem contorno fechado -- EXCECAO a regra de
                                                  contorno, so para o fundo escuro da torre), 3 musgo de chao
                                                  da torre (193c3e)
                                       Tufo: so as pontas das folhas andam 1 px (mesma silhueta nos
                                       16 quadros, colunas 0 e 7 sempre vazias). Flor balanca 1 px
                                       (a base fica presa); o musgo
                                       pendurado oscila a partir do topo (sem contorno em cima).
  bolhas.png                   256x32  linhas de 8 px: 0 pequena (3x3), 1 media (5x5), 2 grande
                                       (7x7), em quadros 8x8 (so os 128 px da esquerda); 3 domo de
                                       aviso em quadros 16x8 (base = linha da agua na linha 7).
                                       Cada linha e a vida inteira da bolha: 0-1 nasce, 2-11 sobe
                                       oscilando (achata, estica, o brilho anda), 12-15 estoura.
                                       Contorno 124e89, miolo 2ce8f5/ffffff (vazado no meio).
  particulas.png               128x48  quadros 8x8, desenho centrado em (4,4):
                                         linha 0  folha verde (copa)      contorno 193c3e
                                         linha 1  folha amarela (outono)  contorno 193c3e
                                         linha 2  pena b86f50/ead4aa      contorno 3e2731
                                         linha 3  pelo laranja            contorno 3e2731
                                         linha 4  pelo branco (la)        contorno 3e2731
                                         linha 5  pedrinha                contorno 3e2731
                                       16 rotacoes (folha e pena giram e viram de lado; pelo e
                                       pedrinha giram com a luz sempre de cima/esquerda).
                                       Tamanho maximo contando o contorno: folha/pena 6x5, pelo e
                                       pedrinha 4x4 (o script confere).

Uso: python tools/arte/revisao_12_ambiente.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_12.png e GIFs revisao_12_*.gif
  --salvar: grava os PNG acima 1:1 com PIL em assets/sprites/arte/.
"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import contorna, CONTORNO, CONTORNO_FOLHA, CONTORNO_PEDRA  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

N = 16
TAU = 2 * math.pi


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# ------------------------------------------------------------------ cores (Endesga 32)
CONT = c(CONTORNO)            # 3e2731
CONT_F = c(CONTORNO_FOLHA)    # 193c3e
CONT_P = c(CONTORNO_PEDRA)    # 181425
CONT_B = c("124e89")          # contorno da bolha
VERDE_L, VERDE, VERDE_E = c("63c74d"), c("3e8948"), c("265c42")
AMAR_L, AMAR, LARANJA, LARANJA_E = c("fee761"), c("feae34"), c("f77622"), c("be4a2f")
BRANCO, CINZA_L, CINZA, CINZA_E, CINZA_EE = c("ffffff"), c("c0cbdc"), c("8b9bb4"), c("5a6988"), c("3a4466")
ROSA_L, ROSA, ROSA_E = c("f6757a"), c("b55088"), c("68386c")
CIANO, AZUL, AZUL_E = c("2ce8f5"), c("0099db"), c("124e89")
PALHA_L, PALHA, MAD_L, MAD, MAD_E = c("ead4aa"), c("e4a672"), c("c28569"), c("b86f50"), c("733e39")
PELE_L = c("e8b796")

_PAL = set(ENDESGA32)
for _k, _v in list(globals().items()):
    if isinstance(_v, tuple) and len(_v) == 4 and _k.isupper():
        assert _v[:3] in _PAL, _k


# ------------------------------------------------------------------ grade
def vazio(w=8, h=8):
    return [[None] * w for _ in range(h)]


def put(g, x, y, cor):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        g[y][x] = cor


def get(g, x, y):
    if 0 <= y < len(g) and 0 <= x < len(g[0]):
        return g[y][x]
    return None


def contorno(g, cor, sem_baixo=False, sem_cima=False):
    if sem_cima:
        g.reverse()
        contorna(g, cor, sem_baixo=True)
        g.reverse()
        return g
    return contorna(g, cor, sem_baixo=sem_baixo)


def sobrepoe(base, topo):
    for y, linha in enumerate(topo):
        for x, p in enumerate(linha):
            if p is not None:
                base[y][x] = p
    return base


def espelha(g):
    return [list(reversed(l)) for l in g]


def rd(v):
    """Arredonda para o pixel (meio para cima, igual nos dois sentidos)."""
    return int(math.floor(v + 0.5))


def degrau(s, limiares):
    """Deslocamento inteiro em degraus: conta quantos limiares |s| passou, com o sinal de s.
    Ex.: limiar 0.5 -> so a ponta anda 1 px; serve para varios pixels de um caule andarem em
    momentos diferentes (mais desenhos distintos com o mesmo balanco de 1 px)."""
    return (1 if s > 0 else -1) * (1 if abs(s) > limiares else 0)


# ================================================================== borboleta
# Vista de cima: corpo na coluna 4, asas dos dois lados (2 px de asa + 1 px de contorno). A asa
# "abre" (largura 2), "fica de lado" (1) ou "fecha" (0, so a beirada de baixo aparece). Na descida
# a ponta da asa da frente vai para a frente (acima); na subida ela fica para tras. Antenas em 3
# posicoes e o corpo baixa 1 px na subida. Cada quadro e uma combinacao unica (largura, fase,
# antena), entao nenhum desenho se repete nem e so um deslocamento de outro.
#   quadro: (largura, fase 'd'escida/'s'ubida, antena 0-2, corpo desce 0/1)
BORB_QUADROS = [(0, "s", 0, 1), (0, "d", 0, 0), (1, "d", 0, 0), (1, "d", 1, 0),
                (2, "d", 1, 0), (2, "d", 2, 0), (2, "d", 0, 0), (1, "d", 2, 1),
                (1, "s", 2, 1), (2, "s", 2, 1), (2, "s", 1, 1), (2, "s", 0, 1),
                (1, "s", 0, 1), (1, "s", 1, 0), (0, "s", 1, 0), (0, "d", 1, 0)]
# asa direita (colunas 5 e 6), linhas relativas a cabeca: A asa, P ponta, S avesso (asa de lado)
BORB_FRENTE = {(2, "d"): [(-1, ".P"), (0, "AP"), (1, "AA")],
               (2, "s"): [(0, "PP"), (1, "AA")],
               (1, "d"): [(0, "P."), (1, "A."), (2, "A.")],
               (1, "s"): [(0, "S."), (1, "A."), (2, "P.")],
               # asa "fechada" (de perfil): continua aparecendo uma faixa de 2-3 px colorida
               # de cada lado do corpo, como nos quadros de asa de lado, para a borboleta se ler
               (0, "d"): [(0, "A."), (1, "S.")],
               (0, "s"): [(0, "S."), (1, "A.")]}
BORB_TRAS = {(2, "d"): [(2, "AA"), (3, "A.")],
             (2, "s"): [(2, "AA"), (3, "A.")],
             (1, "d"): [(2, "A."), (3, "S.")],
             (1, "s"): [(2, "S."), (3, "A.")],
             (0, "d"): [(2, "A.")],
             (0, "s"): [(2, "S.")]}
BORB_ANTENA = [((3, -1), (3, -2), (5, -1), (5, -2)),    # para cima
               ((3, -1), (2, -2), (5, -1), (6, -2)),    # abertas
               ((3, -1), (2, -1), (5, -1), (6, -1))]    # deitadas para os lados


def borboleta(f, cor_asa, cor_ponta, cor_avesso):
    larg, fase, ant, bob = BORB_QUADROS[f]
    cab = 2 + bob
    asas = vazio()
    cores = {"A": cor_asa, "P": cor_ponta, "S": cor_avesso}
    for dy, linha in BORB_FRENTE[(larg, fase)] + BORB_TRAS[(larg, fase)]:
        for i, ch in enumerate(linha):
            if ch != ".":
                put(asas, 5 + i, cab + dy, cores[ch])
                put(asas, 3 - i, cab + dy, cores[ch])
    # luz de cima/esquerda: o pixel mais alto da asa esquerda fica branco quando a asa abre
    if larg == 2:
        y0 = min(y for y in range(8) if asas[y][3] is not None or asas[y][2] is not None)
        x0 = 2 if asas[y0][2] is not None else 3
        put(asas, x0, y0, BRANCO)
    contorno(asas, CONT)
    g = asas
    for y in range(cab, cab + 4):          # cabeca, torax e abdome (3e2731)
        put(g, 4, y, CONT)
    for (x, dy) in BORB_ANTENA[ant]:
        put(g, x, cab + dy, CONT)
    return g


# ================================================================== libelula
# Vista de lado, olhando para a DIREITA. As asas entram na silhueta e levam o mesmo contorno 3e2731
# do corpo (nenhum pixel da borda fica em c0cbdc ou ffffff, que sao as faixas de baixo do ceu de
# dia): miolo c0cbdc com a nervura 8b9bb4 na raiz. Cabeca de 2 px mais alta na ponta direita com o
# olho 262b44 em cima e o rabo afinando para a esquerda, para a direcao se ler no espelhamento.
# A asa de tras bate atrasada 3 quadros em relacao a da frente e o rabo curva.
LIB_ASA = [  # posicoes da asa: pixels a partir da raiz (do mais perto ao mais longe)
    [(0, 0), (0, -1), (1, -2)],          # 0 erguida para a frente
    [(0, 0), (0, -1), (0, -2)],          # 1 erguida
    [(0, 0), (-1, -1), (-1, -2)],        # 2 para tras e para cima
    [(0, 0), (-1, -1), (-2, -1)],        # 3 aberta para tras
    [(0, 0), (-1, 0), (-2, -1)],         # 4 quase deitada
    [(0, 0), (-1, 0), (-2, 0)],          # 5 deitada (descida maxima)
]
LIB_FASE = [0, 1, 2, 3, 4, 5, 5, 4, 3, 2, 2, 1, 1, 0, 0, 0]   # posicao da asa por quadro
LIB_RABO = [0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, 0, 0, 1]
OLHO = c("262b44")


def libelula(f):
    g = vazio()
    rabo = LIB_RABO[f]
    # silhueta: corpo (linha 5), torax e cabeca mais altos, asas acima
    put(g, 1, 5 + rabo, AZUL_E)                 # ponta do rabo (curva 1 px)
    for x in (2, 3, 4):
        put(g, x, 5, AZUL)
    put(g, 5, 5, AZUL)
    put(g, 5, 4, AZUL)                          # torax
    put(g, 6, 5, AZUL)                          # cabeca (2 px de altura)
    put(g, 6, 4, OLHO)                          # olho
    asas = []
    pos_frente = LIB_FASE[f]
    pos_tras = LIB_FASE[(f - 3) % N]
    for raiz, pos in (((4, 4), pos_tras), ((5, 3), pos_frente)):
        for i, (dx, dy) in enumerate(LIB_ASA[pos]):
            asas.append((raiz[0] + dx, raiz[1] + dy, CINZA if i == 0 else CINZA_L))
    for (x, y, cor) in asas:
        if get(g, x, y) is None:
            put(g, x, y, cor)
    contorno(g, CONT)
    put(g, 3, 5, CIANO)                         # anel claro no abdome (luz)
    return g


# ================================================================== tufo
# Cada folhinha e uma linha reta da raiz (presa no chao) ate a ponta; so o pixel da PONTA anda,
# 1 px para cada lado, num laco esquerda, centro, direita, centro (TUFO_VENTO). A silhueta e a massa
# sao as mesmas nos 16 quadros. As folhinhas da beirada (raiz na coluna 2 ou 5) so balancam para
# dentro, para o contorno nunca encostar nas colunas 0 e 7 (repetido em fila no chao, uma celula nao
# emenda na outra). O atraso de cada folhinha (vento passando em onda) da os 16 desenhos distintos.
#   (x da raiz, altura, cor, atraso em quadros)
TUFO_VENTO = [0, 0, -1, -1, -1, -1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0]
# desenhadas na ordem da lista (as de tras, escuras, primeiro; as curtas claras na frente)
TUFO_ALTO = [(2, 3, VERDE_E, 0), (5, 4, VERDE_E, 0), (4, 6, VERDE, 1), (3, 5, VERDE, 2),
             (3, 2, VERDE_L, 3), (4, 3, VERDE_L, 4)]
TUFO_BAIXO = [(2, 2, VERDE_E, 0), (5, 2, VERDE_E, 0), (3, 4, VERDE, 1), (4, 3, VERDE, 2),
              (3, 2, VERDE_L, 3), (4, 2, VERDE_L, 4)]


def ponta_tufo(x0, w):
    if x0 <= 2:
        return x0 + max(0, w)
    if x0 >= 5:
        return x0 + min(0, w)
    return x0 + w


def tufo(f, alto):
    g = vazio()
    laminas = TUFO_ALTO if alto else TUFO_BAIXO
    # as de tras (escuras) primeiro, a clara da frente por cima
    for (x0, h, cor, atraso) in laminas:
        xp = ponta_tufo(x0, TUFO_VENTO[(f - atraso) % N])
        for k in range(h - 1):
            put(g, x0, 7 - k, cor)
        put(g, xp, 7 - (h - 1), VERDE_L if (h >= 4 and cor != VERDE_L) else
            (AMAR_L if h >= 4 else cor))     # ponta clara nas folhas altas (luz de cima)
    contorno(g, CONT_F, sem_baixo=True)
    return g


# ================================================================== florzinha
FLORES = {  # petala clara, petala sombra, miolo
    "branca": (BRANCO, CINZA_L, AMAR),
    "amarela": (AMAR_L, AMAR, LARANJA),
    "rosa": (ROSA_L, ROSA, AMAR),
    "roxa": (ROSA, ROSA_E, AMAR_L),
}
# balanco da flor por quadro (pendulo de 1 px): cabeca hx, meio do caule mx, cabeca baixa hy no
# pico, folhinha (0 baixa, 1 reta, 2 alta) e inclinacao das petalas (-1, 0, 1).
FLOR_QUADROS = [(0, 0, 0, 1, 0), (0, 0, 0, 2, 1), (1, 0, 0, 2, 1), (1, 0, 0, 1, 1),
                (1, 1, 0, 1, 1), (1, 1, 1, 0, 1), (1, 1, 0, 0, 0), (1, 0, 0, 0, 0),
                (0, 0, 0, 0, -1), (0, 0, 0, 1, -1), (-1, 0, 0, 1, -1), (-1, 0, 0, 2, -1),
                (-1, -1, 0, 2, -1), (-1, -1, 1, 2, 0), (-1, -1, 0, 1, 0), (-1, 0, 0, 1, 0)]


def florzinha(f, nome):
    clara, sombra, miolo = FLORES[nome]
    hx, mx, hy, folha_p, tilt = FLOR_QUADROS[f]
    g = vazio()
    cy = 3 + hy
    put(g, 4, 7, VERDE)
    put(g, 4, 6, VERDE)
    put(g, 4 + mx, 5, VERDE)
    # folhinha presa no caule (lado direito)
    if folha_p == 2:
        put(g, 5, 6, VERDE)
        put(g, 6, 5, VERDE_L)
    elif folha_p == 1:
        put(g, 5, 6, VERDE)
        put(g, 6, 6, VERDE_L)
    else:
        put(g, 5, 7, VERDE)
        put(g, 6, 7, VERDE_L)
    x = 4 + hx
    petalas = [(x, cy - 1, clara), (x - 1, cy + (1 if tilt < 0 else 0), clara),
               (x + 1, cy + (1 if tilt > 0 else 0), sombra), (x, cy + 1, sombra)]
    for (px, py, cor) in petalas:
        put(g, px, py, cor)
    put(g, x, cy, miolo)
    contorno(g, CONT_F, sem_baixo=True)
    return g


# ================================================================== musgo pendurado
# fios (x, comprimento, cor, fase) pendurados do tufo preso no teto
MUSGO_LONGO = [(2, 4, VERDE_E, 0.0), (3, 7, VERDE, 0.13), (5, 6, VERDE_E, 0.26), (6, 3, VERDE, 0.39)]
MUSGO_CURTO = [(2, 3, VERDE, 0.0), (4, 5, VERDE_E, 0.11), (5, 3, VERDE, 0.3)]


def musgo_pendurado(f, longo):
    t = f / N
    g = vazio()
    # tufo preso no teto (linhas 0-1)
    for x in range(1, 7):
        put(g, x, 0, VERDE_E if x in (1, 6) else VERDE)
    for x in range(2, 6):
        put(g, x, 1, VERDE_E)
    put(g, 3, 0, VERDE_L)
    # fios (x, comprimento, cor)
    fios = MUSGO_LONGO if longo else MUSGO_CURTO
    for (x0, n, cor, fase) in fios:
        s = math.sin(TAU * (t - fase)) * (1.0 if n > 3 else 0.75)
        for k in range(1, n):
            frac = k / (n - 1)
            dx = degrau(s, 0.3) if frac >= 0.99 else (degrau(s, 0.85) if frac > 0.55 else 0)
            put(g, x0 + dx, 1 + k, cor)
        # gota de luz na ponta do fio maior
        if n >= 5:
            put(g, x0 + degrau(s, 0.3), n, VERDE_L)
    contorno(g, CONT_F, sem_cima=True)
    return g


# ================================================================== estaticos
def pedrinha_chao():
    g = vazio()
    for (x, y) in [(3, 6), (4, 6), (5, 6), (2, 7), (3, 7), (4, 7), (5, 7), (6, 7), (4, 5)]:
        put(g, x, y, CINZA)
    put(g, 3, 6, CINZA_L)
    put(g, 4, 5, CINZA_L)
    put(g, 2, 7, CINZA_L)
    put(g, 6, 7, CINZA_E)
    put(g, 5, 7, CINZA_E)
    # cabe o contorno embaixo? a pedra encosta no chao: sem contorno embaixo
    contorno(g, CONT, sem_baixo=True)
    return g


def entulho():
    g = vazio()
    for (x, y, cor) in [(2, 6, CINZA_L), (3, 6, CINZA), (2, 7, CINZA), (3, 7, CINZA_E),
                        (5, 7, CINZA), (6, 7, CINZA_E), (5, 6, CINZA_L)]:
        put(g, x, y, cor)
    contorno(g, CONT_P, sem_baixo=True)
    return g


TEIA = [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7),
        (3, 0), (3, 1), (2, 1), (1, 2), (1, 3), (0, 3),
        (6, 0), (6, 1), (5, 2), (5, 3), (3, 5), (2, 5), (1, 6), (0, 6)]


def teia():
    g = vazio()
    for (x, y) in TEIA:
        put(g, x, y, CINZA_L)
    # nos da teia mais claros (onde o fio cruza)
    for (x, y) in [(3, 3), (1, 1), (5, 5)]:
        put(g, x, y, BRANCO)
    return g


def musgo_chao():
    g = vazio()
    for x in range(1, 7):
        put(g, x, 7, VERDE_E if x in (1, 6) else VERDE)
    for x in range(2, 6):
        put(g, x, 6, VERDE)
    put(g, 3, 5, VERDE_L)
    put(g, 2, 6, VERDE_L)
    put(g, 3, 6, VERDE_L)
    contorno(g, CONT_F, sem_baixo=True)
    return g


# ================================================================== bolhas
def forma_bolha(lado, sx=0, sy=0):
    """Pontos de uma bolha de 'lado' px (com o contorno), achatada em sx/sy px."""
    w, h = lado + sx, lado - sy
    if lado == 3 and sx == 0 and sy == 0:
        return {(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)}
    pts = set()
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    rx, ry = w / 2.0, h / 2.0
    for y in range(h):
        for x in range(w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= (1.18 if lado == 5 else 1.0):
                pts.add((x, y))
    return pts


def borda(pts):
    return {(x, y) for (x, y) in pts
            if any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def pinta_bolha(g, pts, ox, oy, brilho_ang, vazada=True):
    """Contorno 124e89 na borda; dentro, anel branco do lado da luz e ciano do outro; o meio da
    bolha grande fica vazado (aparece a agua atras)."""
    b1 = borda(pts)
    dentro = pts - b1
    b2 = borda(dentro) if dentro else set()
    meio = dentro - b2
    xs = [x for x, _ in pts]
    ys = [y for _, y in pts]
    cx, cy = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    for (x, y) in b1:
        put(g, ox + x, oy + y, CONT_B)
    for (x, y) in b2:
        a = math.atan2(y - cy, x - cx)
        luz = math.cos(a - brilho_ang)
        put(g, ox + x, oy + y, BRANCO if luz > 0.35 else CIANO)
    if not vazada:
        for (x, y) in meio:
            put(g, ox + x, oy + y, CIANO)
    elif meio:
        # um brilho solto no miolo, andando com o angulo
        mx, my = min(meio, key=lambda p: math.cos(math.atan2(p[1] - cy, p[0] - cx) - brilho_ang) * -1
                     if p != (cx, cy) else 0)
        put(g, ox + mx, oy + my, BRANCO)


def gotas(g, cx, cy, k, n, raio, cores, queda=0.0, fase=0.35):
    for i in range(n):
        a = TAU * i / n + fase
        x = cx + math.cos(a) * raio
        y = cy + math.sin(a) * raio * 0.9 + queda
        put(g, rd(x), rd(y), cores[i % len(cores)])


def bolha(f, lado):
    """Vida da bolha em 16 quadros (lado = 3, 5 ou 7 px com contorno)."""
    g = vazio()
    t = f / N
    base_x = (8 - lado) // 2
    base_y = (8 - lado) // 2
    if lado == 7:
        base_x = base_y = 0
    if f < 2:  # nascendo: menor que o tamanho final
        menor = {3: 1, 5: 3, 7: 5}[lado] if f == 0 else {3: 2, 5: 4, 7: 6}[lado]
        cx = base_x + lado // 2
        cy = base_y + lado // 2 + 1
        if menor == 1:
            put(g, cx, cy, CIANO)
            put(g, cx, cy + 1, CONT_B)
            return g
        if menor == 2:
            for (x, y) in [(0, 0), (1, 0), (0, 1), (1, 1)]:
                put(g, cx - 1 + x, cy - 1 + y, CONT_B)
            put(g, cx - 1, cy - 1, BRANCO)
            return g
        pts = forma_bolha(menor if menor != 4 else 4)
        if menor == 4:
            pts = {(x, y) for y in range(4) for x in range(4)} - {(0, 0), (3, 0), (0, 3), (3, 3)}
        o = (lado - menor) // 2
        pinta_bolha(g, pts, base_x + o, base_y + o + 1, math.radians(-135 + 40 * f), vazada=lado == 7)
        return g
    if f < 12:  # subindo e oscilando
        k = f - 2                          # 0..9
        u = k / 10.0
        dx = rd(0.95 * math.sin(TAU * u))
        dy = rd(0.6 * math.sin(TAU * u * 2 + 1.0))
        c2 = math.cos(TAU * u * 2 + 0.6)
        sx = sy = 0
        if lado > 3:
            if c2 > 0.55:
                sx, sy = 1, 1               # achata (mais larga e mais baixa)
            elif c2 < -0.55:
                sx, sy = -1, -1             # estica (mais estreita e mais alta)
        pts = forma_bolha(lado, sx, sy)
        ang = math.radians(-135 + 36 * math.sin(TAU * u) + 18 * k)
        ox = max(0, min(8 - (lado + sx), base_x + dx + (0 if sx >= 0 else 1)))
        oy = max(0, min(8 - (lado - sy), base_y + dy + (1 if sy > 0 else 0)))
        if lado == 3:
            # bolha pequena: o brilho troca de lugar e ela vira losango/quadradinho
            if k % 3 == 2:
                pts = {(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)} - {(2, 0), (0, 2)}
            for (x, y) in pts:
                put(g, ox + x, oy + y, CONT_B)
            gx, gy = [(1, 1), (0, 1), (1, 0), (1, 1), (1, 1)][k % 5]
            put(g, ox + gx, oy + gy, BRANCO if k % 2 == 0 else CIANO)
            if k % 4 == 1:
                put(g, ox + 1, oy + 1, BRANCO)
            return g
        pinta_bolha(g, pts, ox, oy, ang, vazada=True)
        return g
    # estouro
    k = f - 12                              # 0..3
    cx, cy = base_x + (lado - 1) / 2.0, base_y + (lado - 1) / 2.0
    if k == 0:
        # a pele estica e clareia: anel todo branco com o contorno abrindo em cima
        pts = forma_bolha(lado, 1 if lado > 3 else 0, 1 if lado > 3 else 0)
        oy = base_y + 1
        for (x, y) in borda(pts):
            put(g, base_x + x, oy + y, CIANO if y > 0 else BRANCO)
        dentro = pts - borda(pts)
        for (x, y) in borda(dentro) if dentro else []:
            put(g, base_x + x, oy + y, BRANCO)
        return g
    n = {3: 4, 5: 6, 7: 8}[lado]
    raio = (lado / 2.0) + (k - 1) * (0.9 if lado > 3 else 0.7)
    if k == 1:
        gotas(g, cx, cy, k, n, raio - 0.4, [BRANCO, CIANO])
        gotas(g, cx, cy, k, n, raio - 1.4, [CIANO], fase=0.35 + math.pi / n) if lado == 7 else None
    elif k == 2:
        gotas(g, cx, cy + 0.3, k, n, raio, [CIANO, CONT_B], fase=0.5)
    else:
        gotas(g, cx, cy + 1.0, k, max(2, n // 2), raio + 0.3, [CONT_B, CIANO], fase=0.8)
    return g


# perfis do domo (larguras das linhas de cima para baixo, a de baixo fica na linha da agua) e
# deslocamento das linhas de cima (inclina): 0-5 brota e cresce, 6-11 respira e balanca.
DOMO_PERFIS = [([1], 0), ([3], 0), ([1, 3], 0), ([3, 5], 0), ([3, 5, 5], 0), ([3, 5, 7, 7], 0),
               ([3, 5, 7, 7], -1), ([5, 7, 9], 0), ([3, 5, 7, 9], 0), ([1, 3, 5, 7, 7], 0),
               ([3, 5, 5, 7], 1), ([3, 5, 7, 7], 1)]


def domo(f):
    """Meia-bolha do aviso do jacare, na linha da agua (linha 7 do quadro 16x8)."""
    g = vazio(16, 8)
    cx = 7
    if f < 12:
        larguras, incl = DOMO_PERFIS[f]
        n = len(larguras)
        pts = set()
        for i, w in enumerate(larguras):
            y = 8 - n + i
            d = incl if i < n - 2 else 0
            for x in range(cx - w // 2 + d, cx + w // 2 + 1 + d):
                pts.add((x, y))
        bd = {(x, y) for (x, y) in pts
              if any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, -1)))}
        topo = min(y for _, y in pts)
        for (x, y) in pts:
            if (x, y) in bd or y == 7:
                # luz de cima/esquerda: a beirada de cima a esquerda e branca, o resto ciano;
                # o brilho anda um pixel por quadro na fase de respirar
                luz = (x - cx) + (y - topo) * 0.8 < (0 if f < 6 else (f - 9) * 0.7)
                put(g, x, y, BRANCO if luz and y < 7 else CIANO)
            # o meio fica vazado (aparece a agua atras da pele da bolha)
        contorno(g, CONT_B, sem_baixo=True)
        return g
    k = f - 12
    if k == 0:
        # o topo se abre: o anel some em cima, sobra a base branca
        for x in range(4, 12):
            put(g, x, 7, BRANCO if x in (5, 10) else CIANO)
        for x in (4, 11):
            put(g, x, 6, BRANCO)
        for x in (5, 10):
            put(g, x, 5, CIANO)
        put(g, 7, 3, BRANCO)
        put(g, 8, 3, BRANCO)
        put(g, 6, 4, CIANO)
        put(g, 9, 4, CIANO)
        contorno(g, CONT_B, sem_baixo=True)
        return g
    # pingos voando para cima e caindo de volta, a roda de espuma na base encolhe
    sobe = [3.6, 4.6, 3.8][k - 1]
    abre = [3.2, 4.6, 5.8][k - 1]
    cores = [[BRANCO, CIANO], [CIANO, BRANCO], [CIANO, CONT_B]][k - 1]
    for i, a in enumerate((-0.9, -0.35, 0.35, 0.9)):
        x = cx + a * abre
        y = 7 - sobe * (1 - abs(a) * 0.45) + (k - 1) * 0.6 * abs(a)
        put(g, rd(x), rd(y), cores[i % 2])
    larg_base = [6, 4, 2][k - 1]
    for x in range(int(cx - larg_base / 2 + 0.5), int(cx + larg_base / 2 + 0.5)):
        put(g, x, 7, CIANO if k < 3 else CONT_B)
    if k < 3:
        put(g, rd(cx - larg_base / 2), 7, CONT_B)
        put(g, rd(cx + larg_base / 2), 7, CONT_B)
    return g


# ================================================================== particulas
def rasteriza(pontos, ang, ox=3.5, oy=3.5, esc_x=1.0):
    """pontos: [(u, v, cor)] em coordenadas da peca (u ao longo do comprimento). Gira por 'ang',
    achata a largura por esc_x (virar de lado) e devolve {(x, y): cor} centrado em (ox, oy)."""
    out = {}
    ca, sa = math.cos(ang), math.sin(ang)
    for (u, v, cor) in pontos:
        v2 = v * esc_x
        x = ox + u * ca - v2 * sa
        y = oy + u * sa + v2 * ca
        p = (rd(x), rd(y))
        if p not in out or cor[3] == 254:
            out[p] = cor
    return out


def amostra_folha(clara, rib, sombra, L=1.4, larg=0.85):
    pts = []
    u = -L
    while u <= L:
        meia = larg * math.sqrt(max(0.0, 1 - (u / L) ** 2)) * (1.0 if u < 0.7 else 0.75)
        v = -meia
        while v <= meia:
            cor = clara if v < -0.2 else (rib if abs(v) <= 0.2 else sombra)
            pts.append((u, v, cor))
            v += 0.1
        u += 0.1
    return pts


def para_grade(pix):
    g = vazio()
    for (x, y), cor in pix.items():
        put(g, x, y, cor)
    return g


# Particulas pequenas (o gaviao solta 12-14 de uma vez): folha e pena cabem em 6x5 contando o
# contorno; pelo e pedrinha em 4x4 contando o contorno (miolo de 2x2 com luz de cima/esquerda).
def folha(f, verde):
    t = f / N
    ang = TAU * t + 0.3
    vira = math.cos(TAU * t * 1.5 + 0.4)        # vira de lado 1,5 vez por volta
    esc = 0.45 + 0.55 * abs(vira)
    if verde:
        frente = (VERDE_L, VERDE, VERDE)
        verso = (VERDE, VERDE_E, VERDE_E)
    else:
        frente = (AMAR_L, AMAR, AMAR)
        verso = (AMAR, LARANJA, LARANJA)
    cores = frente if vira >= 0 else verso
    g = para_grade(rasteriza(amostra_folha(*cores), ang, esc_x=esc))
    contorno(g, CONT_F)
    return g


def pena(f):
    t = f / N
    ang = TAU * t - 0.6
    vira = math.cos(TAU * t * 2 + 0.2)
    esc = 0.5 + 0.5 * abs(vira)
    lado = 1 if vira >= 0 else -1
    pts = []
    u = -1.6
    while u <= 1.6:
        # vexilo de um lado so (pena assimetrica): largo no meio, fino na ponta
        larg = 0.9 * math.sin(math.pi * (u + 1.6) / 3.2) ** 0.8
        v = 0.0
        while v <= larg:
            cor = PALHA_L if (u > 0.9) else (MAD if v > 0.45 else MAD_L)
            pts.append((u, v * lado, cor))
            v += 0.1
        u += 0.1
    pts.append((-1.6, 0.0, MAD_E))             # canhao (raiz escura)
    g = para_grade(rasteriza(pts, ang, esc_x=esc))
    contorno(g, CONT)
    return g


def miudo(cells, cores, extra=None):
    """Particula de miolo 2x2 na celula (x 3-4, y 3-4), contornada: no maximo 4x4."""
    g = vazio()
    for (x, y), cor in zip(cells, cores):
        put(g, 3 + x, 3 + y, cor)
    if extra:
        for (x, y), cor in extra:
            put(g, 3 + x, 3 + y, cor)
    contorno(g, CONT)
    return g


# Pelo: tufinho de 2-3 px (raiz escura, ponta clara) girando. Quadros pares: o tufo de 2 px
# apontando para 8 direcoes (de lado); impares: o tufo de 3 px dobrado em L entre elas.
PELO_TRACOS = [
    [(0, 0), (1, 0)], [(0, 0), (1, 0), (1, 1)],
    [(0, 0), (1, 1)], [(1, 0), (1, 1), (0, 1)],
    [(0, 0), (0, 1)], [(0, 0), (0, 1), (1, 1)],
    [(1, 0), (0, 1)], [(1, 1), (0, 1), (0, 0)],
    [(1, 0), (0, 0)], [(1, 1), (1, 0), (0, 0)],
    [(1, 1), (0, 0)], [(0, 1), (0, 0), (1, 0)],
    [(0, 1), (0, 0)], [(0, 1), (1, 1), (1, 0)],
    [(0, 1), (1, 0)], [(1, 0), (0, 0), (0, 1)],
]


def pelo(f, branco):
    claro, meio, escuro = (BRANCO, CINZA_L, CINZA) if branco else (AMAR, LARANJA, LARANJA_E)
    tr = PELO_TRACOS[f]
    cores = [escuro, claro] if len(tr) == 2 else [escuro, meio, claro]
    return miudo(tr, cores)


# Pedrinha: miolo 2x2 que gira (inteira, de quina e de lado em 2x1) com a lasca escura (5a6988 ou
# 3a4466) dando a volta; a luz fica sempre de cima/esquerda (o pixel mais em cima/esquerda e o claro).
PEDRA_FORMAS = {
    "Q": [(0, 0), (1, 0), (0, 1), (1, 1)],
    "a": [(0, 0), (1, 0), (0, 1)], "b": [(0, 0), (1, 0), (1, 1)],
    "c": [(1, 0), (0, 1), (1, 1)], "d": [(0, 0), (0, 1), (1, 1)],
    "H": [(0, 0), (1, 0)], "V": [(0, 0), (0, 1)],
}
#   (forma, lasca: indice da celula escura ou None)
PEDRA_QUADROS = [("Q", None), ("b", None), ("V", None), ("c", 2), ("Q", 3), ("d", None),
                 ("H", None), ("a", 2), ("Q", 2), ("c", None), ("V", 1), ("b", 2),
                 ("Q", 1), ("a", None), ("H", 1), ("d", 2)]


def pedrinha_voa(f):
    forma, lasca = PEDRA_QUADROS[f]
    cells = PEDRA_FORMAS[forma]
    soma = [x + y for x, y in cells]
    cores = []
    for i, (x, y) in enumerate(cells):
        if x + y == min(soma):
            cor = CINZA_L
        elif x + y == max(soma) and len(cells) > 2:
            cor = CINZA_E
        else:
            cor = CINZA
        if lasca is not None and i == lasca and cor != CINZA_L:
            cor = CINZA_EE if cor == CINZA_E else CINZA_E
        cores.append(cor)
    return miudo(cells, cores)


# ================================================================== montagem
def tira(quadros):
    w = len(quadros[0][0])
    h = len(quadros[0])
    im = Image.new("RGBA", (w * len(quadros), h), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        for y in range(h):
            for x in range(w):
                if q[y][x] is not None:
                    im.putpixel((i * w + x, y), q[y][x])
    return im


def folha_de_linhas(linhas, largura):
    h = sum(l.size[1] for l in linhas)
    im = Image.new("RGBA", (largura, h), (0, 0, 0, 0))
    y = 0
    for l in linhas:
        im.paste(l, (0, y))
        y += l.size[1]
    return im


def pecas():
    """{arquivo relativo: (imagem, {nome da linha: [quadros]})}"""
    borb = {"amarela": [borboleta(f, AMAR_L, AMAR, AMAR) for f in range(N)],
            "laranja": [borboleta(f, AMAR, LARANJA, LARANJA) for f in range(N)]}
    lib = {"libelula": [libelula(f) for f in range(N)]}
    dec = {
        "tufo_baixo": [tufo(f, False) for f in range(N)],
        "tufo_alto": [tufo(f, True) for f in range(N)],
    }
    for nome in FLORES:
        dec["flor_" + nome] = [florzinha(f, nome) for f in range(N)]
    dec["musgo_curto"] = [musgo_pendurado(f, False) for f in range(N)]
    dec["musgo_longo"] = [musgo_pendurado(f, True) for f in range(N)]
    estaticos = [pedrinha_chao(), entulho(), teia(), musgo_chao()]
    bol = {"pequena": [bolha(f, 3) for f in range(N)],
           "media": [bolha(f, 5) for f in range(N)],
           "grande": [bolha(f, 7) for f in range(N)],
           "domo": [domo(f) for f in range(N)]}
    par = {"folha_verde": [folha(f, True) for f in range(N)],
           "folha_amarela": [folha(f, False) for f in range(N)],
           "pena": [pena(f) for f in range(N)],
           "pelo_laranja": [pelo(f, False) for f in range(N)],
           "pelo_branco": [pelo(f, True) for f in range(N)],
           "pedrinha": [pedrinha_voa(f) for f in range(N)]}
    out = {}
    out["ambiente/borboleta.png"] = (folha_de_linhas([tira(v) for v in borb.values()], 128), borb)
    out["ambiente/libelula.png"] = (folha_de_linhas([tira(v) for v in lib.values()], 128), lib)
    linhas = [tira(v) for v in dec.values()] + [tira(estaticos)]
    out["ambiente/decalques_chao.png"] = (folha_de_linhas(linhas, 128), dec)
    out["bolhas.png"] = (folha_de_linhas([tira(v) for v in bol.values()], 256), bol)
    out["particulas.png"] = (folha_de_linhas([tira(v) for v in par.values()], 128), par)
    return out, estaticos


# ================================================================== conferencia
def confere(out):
    ok = True
    for arq, (im, linhas) in out.items():
        px = im.load()
        for y in range(im.size[1]):
            for x in range(im.size[0]):
                p = px[x, y]
                if p[3] not in (0, 255) or (p[3] == 255 and p[:3] not in _PAL):
                    print("  ERRO cor/alfa", arq, x, y, p)
                    ok = False
        for nome, qs in linhas.items():
            chaves = [tuple(tuple(l) for l in q) for q in qs]
            dist = len(set(chaves))
            # desenhos iguais so deslocados
            def norm(q):
                cel = [(x, y, p) for y, l in enumerate(q) for x, p in enumerate(l) if p is not None]
                if not cel:
                    return ()
                mx = min(x for x, _, _ in cel)
                my = min(y for _, y, _ in cel)
                return tuple(sorted((x - mx, y - my, p) for x, y, p in cel))
            dn = len(set(norm(q) for q in qs))
            vazios = sum(1 for q in qs if all(p is None for l in q for p in l))
            marca = "ok" if dist == 16 else "REPETE"
            if dist < 16:
                ok = False
                rep = [i for i, k in enumerate(chaves) if chaves.index(k) != i]
                marca += " (quadros %s)" % rep
            print("  %-28s %-14s %2d distintos, %2d sem deslocamento %s%s" % (
                arq, nome, dist, dn, marca, "  VAZIO x%d" % vazios if vazios else ""))
            # tamanhos maximos (contando o contorno) e margens
            lim = LIMITES.get(nome)
            for i, q in enumerate(qs):
                cel = [(x, y) for y, l in enumerate(q) for x, p in enumerate(l) if p is not None]
                if not cel:
                    continue
                w = max(x for x, _ in cel) - min(x for x, _ in cel) + 1
                h = max(y for _, y in cel) - min(y for _, y in cel) + 1
                if lim and (max(w, h) > lim[0] or min(w, h) > lim[1]):
                    print("  ERRO tamanho", nome, "quadro", i, "%dx%d" % (w, h), "limite", lim)
                    ok = False
                if nome.startswith("tufo") and any(x in (0, 7) for x, _ in cel):
                    print("  ERRO margem", nome, "quadro", i, "encosta na coluna 0/7")
                    ok = False
                if nome == "libelula":
                    # nenhum pixel da borda (vizinho do vazio) pode ser c0cbdc/ffffff (cor do ceu)
                    for (x, y) in cel:
                        viz = [get(q, x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                        if None in viz and q[y][x] in (CINZA_L, BRANCO):
                            print("  ERRO libelula: borda clara no quadro", i, (x, y))
                            ok = False
    return ok


# tamanho maximo de cada particula (lado maior, lado menor), contando o contorno
LIMITES = {"folha_verde": (6, 5), "folha_amarela": (6, 5), "pena": (6, 5),
           "pelo_laranja": (4, 4), "pelo_branco": (4, 4), "pedrinha": (4, 4)}


def previa(out, estaticos, z=8):
    blocos = []
    for arq, (im, _) in out.items():
        blocos.append(im)
    larg = max(b.size[0] for b in blocos) * z + 16
    alt = sum(b.size[1] * z + 12 for b in blocos)
    fundo = Image.new("RGBA", (larg, alt), (90, 105, 136, 255))
    y = 4
    for b in blocos:
        big = b.resize((b.size[0] * z, b.size[1] * z), Image.NEAREST)
        # xadrez para ver o transparente
        xad = Image.new("RGBA", big.size, (0, 0, 0, 0))
        for yy in range(0, big.size[1], z):
            for xx in range(0, big.size[0], z):
                cor = (139, 155, 180, 255) if ((xx // z) + (yy // z)) % 2 else (192, 203, 220, 255)
                xad.paste(cor, (xx, yy, xx + z, yy + z))
        xad.alpha_composite(big)
        fundo.alpha_composite(xad, (8, y))
        y += big.size[1] + 12
    fundo.save(os.path.join(OUT, "revisao_12.png"))
    # uma previa grande por arquivo (para conferir pixel a pixel)
    for arq, (im, _) in out.items():
        nome = os.path.splitext(os.path.basename(arq))[0]
        zz = 14
        big = im.resize((im.size[0] * zz, im.size[1] * zz), Image.NEAREST)
        bg = Image.new("RGBA", big.size, (99, 199, 77, 255) if "decalques" in arq else (44, 232, 245, 255))
        if "bolha" in arq:
            bg = Image.new("RGBA", big.size, (0, 153, 219, 255))
        bg.alpha_composite(big)
        bg.save(os.path.join(OUT, "revisao_12_%s.png" % nome))
    # libelula sobre as duas faixas de baixo do ceu de dia (c0cbdc e ffffff) e sobre o lago
    im = out["ambiente/libelula.png"][0]
    zz = 10
    big = im.resize((im.size[0] * zz, im.size[1] * zz), Image.NEAREST)
    ceu = Image.new("RGBA", (big.size[0], big.size[1] * 3), (0, 0, 0, 0))
    for k, cor in enumerate(((192, 203, 220, 255), (255, 255, 255, 255), (0, 153, 219, 255))):
        faixa = Image.new("RGBA", big.size, cor)
        faixa.alpha_composite(big)
        ceu.alpha_composite(faixa, (0, k * big.size[1]))
    ceu.save(os.path.join(OUT, "revisao_12_libelula_ceu.png"))
    # GIFs (cada linha animada lado a lado, ampliada)
    for arq, (im, linhas) in out.items():
        nome = os.path.splitext(os.path.basename(arq))[0]
        qs_lin = list(linhas.values())
        fw = max(len(q[0][0]) for q in qs_lin)
        fh = max(len(q[0]) for q in qs_lin)
        zz = 10
        frames = []
        for f in range(N):
            fr = Image.new("RGBA", ((fw + 2) * len(qs_lin) * zz, (fh + 2) * zz), (99, 199, 77, 255)
                           if "decalques" in arq else ((0, 153, 219, 255) if "bolha" in arq else (44, 232, 245, 255)))
            for i, qs in enumerate(qs_lin):
                q = qs[f]
                t = tira([q]).resize((len(q[0]) * zz, len(q) * zz), Image.NEAREST)
                fr.alpha_composite(t, ((i * (fw + 2) + 1) * zz, zz))
            frames.append(fr.convert("RGB").convert("P", palette=Image.ADAPTIVE))
        frames[0].save(os.path.join(OUT, "revisao_12_%s.gif" % nome), save_all=True,
                       append_images=frames[1:], duration=70, loop=0)


def main():
    out, estaticos = pecas()
    print("Lote 12 (ambiente e particulas):")
    ok = confere(out)
    previa(out, estaticos)
    print("previa: tools/arte/saida/revisao_12.png (+ GIFs revisao_12_*.gif)")
    if not ok:
        print("ATENCAO: ha quadros repetidos; nada gravado.")
        return 1
    if "--salvar" in sys.argv:
        for arq, (im, _) in out.items():
            caminho = os.path.join(ARTE, *arq.split("/"))
            os.makedirs(os.path.dirname(caminho), exist_ok=True)
            im.save(caminho)
            print("gravado:", os.path.relpath(caminho, ROOT), im.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
