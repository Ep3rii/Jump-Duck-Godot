"""Revisao de arte, lote 30: o PORTAO DO TOPO (fim da fase 9 = fase8.tscn e comeco da fase 10 =
fase_final.tscn).

Peca (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255, luz de cima/esquerda):
  portao_topo.png  768x64  16 quadros de 48x64. Portao grande da torre: moldura de pedra com arco
                   (aduelas, pedra-chave com o rubi, ombreiras em blocos) e duas folhas de
                   madeira com cintas e rebites de ferro, o ESCUDO DE FERRO com o brasao dourado
                   do Rei Gaviao (o mesmo do estandarte, cenario/estandarte.png), a fechadura
                   grande embaixo dele e o FERROLHO (barra de ferro atravessando as folhas,
                   preso em duas argolas). O retangulo inteiro e pedra fora do arco (emenda com
                   a parede de cima). Contorno de 1 px 181425 (familia da pedra) em volta; a
                   madeira tem as linhas 3e2731 da familia dela.
                   Quadros (scripts/objetos/portao_topo.gd):
                     0-3   FECHADO com brilho: um reflexo corre pelo brasao, um brilho gira na
                           borda da fechadura e o rubi pulsa (laco de 4 enquanto espera a chave);
                     4-7   DESTRANCANDO: 4 a chave de prata na fechadura, 5 a chave gira (estalo),
                           6 o ferrolho corre 7 px para dentro da parede e 7 corre o resto, com o
                           brasao acendendo inteiro e a chave virando brilho;
                     8     fechado, destrancado (sem ferrolho): e onde a fase 10 para depois de
                           fechar atras do pato;
                     9-15  ABRINDO: as folhas giram para dentro (ficam estreitas, mais escuras e
                           um pouco mais baixas na ponta solta) e mostram o corredor escuro.
                   Origem no jogo: o meio da soleira (pixel (24, 64) do quadro = pe do portao no
                   chao); o quadro e desenhado em x - 24, y - 64.

Uso: python tools/arte/revisao_30_portao.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_30.png e GIF revisao_30_portao.gif
  --salvar: grava o PNG 1:1 (so se a paleta e os 16 quadros distintos passarem).
"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO, CONTORNO_PEDRA  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

N = 16
W, H = 48, 64
PAL = set(ENDESGA32)
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


ESC = c(CONTORNO_PEDRA)                                # contorno e o escuro do corredor
REJ = c("262b44")                                      # rejunte / ferro na sombra
P_SOMBRA, PEDRA, P_LUZ, P_BRILHO = c("3a4466"), c("5a6988"), c("8b9bb4"), c("c0cbdc")
LINHA_MAD = c(CONTORNO)                                # 3e2731
MAD_LUZ, MAD, MAD_SOMBRA = c("c28569"), c("b86f50"), c("733e39")
OURO = [c("fee761"), c("feae34"), c("f77622"), c("be4a2f")]
BRANCO = c("ffffff")
RUBI, RUBI_LUZ, RUBI_SOMBRA = c("e43b44"), c("ff0044"), c("a22633")

# escurece um tom (folha girando para longe da luz)
ESCURECE = {MAD_LUZ: MAD, MAD: MAD_SOMBRA, MAD_SOMBRA: LINHA_MAD, LINHA_MAD: ESC,
            P_BRILHO: P_LUZ, P_LUZ: PEDRA, PEDRA: P_SOMBRA, P_SOMBRA: REJ, REJ: ESC,
            OURO[0]: OURO[1], OURO[1]: OURO[2], OURO[2]: OURO[3], OURO[3]: MAD_SOMBRA,
            BRANCO: P_BRILHO}

# ------------------------------------------------------------------ geometria
CX, CY = 24.0, 24.0       # centro do arco (em coordenadas de centro de pixel)
RI = 17.6                 # raio de dentro: o vao vai de x 6 a 41 e o topo do arco fica em y 6
VAO_X0, VAO_X1 = 6, 41
SEAM = 24                 # 1a coluna da folha direita (esquerda 6..23, direita 24..41)
CHAO = H - 1              # soleira (linha escura no pe)


def no_vao(x, y):
    if not (VAO_X0 <= x <= VAO_X1) or y >= CHAO:
        return False
    if y + 0.5 >= CY:
        return True
    return math.hypot(x + 0.5 - CX, y + 0.5 - CY) <= RI


VAO = {(x, y) for x in range(W) for y in range(H) if no_vao(x, y)}


# ------------------------------------------------------------------ pedra (moldura)
def _rejunte(x, y):
    """Linhas de rejunte da moldura: aduelas em leque no arco, blocos alternados nas
    ombreiras e nos cantos de cima."""
    if (x, y) in VAO:
        return False
    d = math.hypot(x + 0.5 - CX, y + 0.5 - CY)
    if y + 0.5 < CY and d <= RI + 6.2:
        # aduelas: cortes radiais a cada 20 graus (a pedra-chave, no meio, fica inteira)
        ang = math.degrees(math.atan2(CY - (y + 0.5), x + 0.5 - CX))  # 0 direita, 90 em cima
        for a in (14, 34, 54, 74, 106, 126, 146, 166):
            if abs(ang - a) * math.pi / 180.0 * d < 0.62 and d > RI + 0.5:
                return True
        if abs(d - (RI + 6.2)) < 0.5:
            return True
        return False
    if x in (VAO_X0 - 1, VAO_X1 + 1):
        return False  # contorno de dentro (pintado depois)
    # ombreiras e cantos: fiadas de 7 px, juntas verticais alternadas
    if y % 7 == 0:
        return True
    lado_esq = x < CX
    fiada = y // 7
    if y + 0.5 < CY and d > RI + 6.2:
        junta = 7 if fiada % 2 else 13           # cantos de cima (enjuntas)
    else:
        junta = 3 if fiada % 2 else -9           # ombreiras: bloco longo e bloco curto
    return x == (junta if lado_esq else W - 1 - junta)


def moldura():
    px = {}
    for y in range(H):
        for x in range(W):
            if (x, y) in VAO:
                continue
            px[(x, y)] = REJ if _rejunte(x, y) else PEDRA
    # luz e sombra dos blocos: claro embaixo/direita do rejunte, escuro acima/esquerda dele
    for (x, y), cor in list(px.items()):
        if cor != PEDRA:
            continue
        cima, esq = px.get((x, y - 1)), px.get((x - 1, y))
        baixo, dir_ = px.get((x, y + 1)), px.get((x + 1, y))
        if cima == REJ or esq == REJ or y == 1 or x == 1:
            px[(x, y)] = P_LUZ
        elif baixo == REJ or dir_ == REJ or (x + 1, y) in VAO or (x, y + 1) in VAO:
            px[(x, y)] = P_SOMBRA
    # pedra-chave: mais clara, com o rubi do Rei
    for y in range(0, 8):
        for x in range(20, 28):
            if (x, y) in px and px[(x, y)] != REJ:
                px[(x, y)] = P_LUZ if (x <= 21 or y <= 1) else PEDRA
    for (x, y) in ((23, 2), (24, 2), (22, 3), (23, 3), (24, 3), (25, 3), (23, 4), (24, 4)):
        px[(x, y)] = RUBI
    px[(23, 2)] = RUBI_LUZ
    px[(24, 4)] = RUBI_SOMBRA
    return px


MOLDURA = moldura()


# ------------------------------------------------------------------ folhas (fechadas)
def _brasao():
    """Brasao dourado do estandarte (cenario/estandarte.png, quadro 0): {(dx, dy): cor}."""
    im = Image.open(os.path.join(ARTE, "cenario", "estandarte.png")).convert("RGBA")
    ouro = set(OURO[:3])
    pts = {}
    for y in range(13, 29):
        for x in range(1, 15):
            p = im.getpixel((x, y))
            if p[3] and p in ouro:
                pts[(x, y)] = p
    x0 = min(x for x, _ in pts)
    y0 = min(y for _, y in pts)
    return {(x - x0, y - y0): cor for (x, y), cor in pts.items()}


BRASAO = _brasao()
BR_W = max(x for x, _ in BRASAO) + 1
BR_H = max(y for _, y in BRASAO) + 1
ESCUDO_X0, ESCUDO_X1, ESCUDO_Y0, ESCUDO_Y1 = 16, 31, 17, 33
BR_X = (ESCUDO_X0 + ESCUDO_X1 + 1 - BR_W) // 2
BR_Y = ESCUDO_Y0 + 2
FECH = (19, 35, 28, 43)       # placa da fechadura (x0, y0, x1, y1)
BURACO = [(23, 37), (24, 37), (23, 38), (24, 38), (23, 39), (24, 39), (23, 40), (24, 40)]
BORDA_FECH = []               # aro dourado da fechadura, em volta (para o brilho girar)
FERRO_Y = 45                  # ferrolho: linhas 45..48
CINTAS = (12, 52)             # cintas de ferro (2 linhas cada)


def _no_escudo(x, y):
    if not (ESCUDO_X0 <= x <= ESCUDO_X1 and ESCUDO_Y0 <= y <= ESCUDO_Y1):
        return False
    fundo = ESCUDO_Y1 - 6
    if y <= fundo:
        return True
    # ponta de baixo do escudo
    meia = (ESCUDO_X1 - ESCUDO_X0 + 1) / 2.0 * (1.0 - (y - fundo) / 7.0)
    return abs(x + 0.5 - (ESCUDO_X0 + ESCUDO_X1 + 1) / 2.0) <= meia


def folhas():
    """Textura das duas folhas fechadas, sem ferrolho: {(x, y): cor} para cada pixel do vao."""
    px = {}
    for (x, y) in VAO:
        esq = x < SEAM
        u = x - VAO_X0 if esq else VAO_X1 - x       # 0 = dobradica .. 17 = meio
        if u in (5, 11):
            cor = LINHA_MAD                          # junta entre as tabuas
        elif u in (6, 12, 0):
            cor = MAD_LUZ                            # beira clara da tabua
        elif u in (4, 10, 16):
            cor = MAD_SOMBRA
        else:
            cor = MAD
        # veios: pontinhos escuros que nao se repetem em linha
        if cor == MAD and (x * 7 + y * 13) % 23 == 0:
            cor = MAD_SOMBRA
        if u == 17:
            cor = MAD_SOMBRA if esq else LINHA_MAD    # a fresta entre as folhas
        px[(x, y)] = cor
    # cintas de ferro com rebites
    for cy in CINTAS:
        for (x, y) in VAO:
            if y == cy:
                px[(x, y)] = PEDRA
            elif y == cy + 1:
                px[(x, y)] = P_SOMBRA
            elif y == cy + 2:
                px[(x, y)] = REJ if px.get((x, y)) else None
        for x in range(VAO_X0 + 2, VAO_X1, 5):
            if (x, cy) in VAO:
                px[(x, cy)] = P_BRILHO
                px[(x, cy + 1)] = P_LUZ
    # escudo de ferro
    esc = {(x, y) for x in range(W) for y in range(H) if _no_escudo(x, y)}
    for (x, y) in esc:
        borda = any((x + dx, y + dy) not in esc for dx, dy in V4)
        if borda:
            px[(x, y)] = ESC
        elif (x - 1, y) not in esc or (x, y - 1) not in esc or \
                (x - 2, y) not in esc and y < ESCUDO_Y1 - 4 or (x, y - 2) not in esc:
            px[(x, y)] = P_LUZ
        elif (x + 1, y) not in esc or (x, y + 1) not in esc or (x + 2, y) not in esc:
            px[(x, y)] = REJ
        else:
            px[(x, y)] = P_SOMBRA
    for (dx, dy), cor in BRASAO.items():
        px[(BR_X + dx, BR_Y + dy)] = cor
    # fechadura: placa de ferro com aro dourado e o buraco da chave
    x0, y0, x1, y1 = FECH
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            canto = (x in (x0, x1)) and (y in (y0, y1))
            if canto:
                continue
            if x in (x0, x1) or y in (y0, y1):
                px[(x, y)] = ESC
            elif x == x0 + 1 or y == y0 + 1:
                px[(x, y)] = OURO[0]
            elif x == x1 - 1 or y == y1 - 1:
                px[(x, y)] = OURO[2]
            else:
                px[(x, y)] = P_LUZ if (x == x0 + 2 or y == y0 + 2) else PEDRA
    BORDA_FECH.clear()
    for x in range(x0 + 1, x1):
        BORDA_FECH.append((x, y0 + 1))
    for y in range(y0 + 2, y1):
        BORDA_FECH.append((x1 - 1, y))
    for x in range(x1 - 2, x0, -1):
        BORDA_FECH.append((x, y1 - 1))
    for y in range(y1 - 2, y0 + 1, -1):
        BORDA_FECH.append((x0 + 1, y))
    for q in BURACO:
        px[q] = ESC
    px[(22, 37)] = OURO[1]
    px[(25, 37)] = OURO[1]
    # argolas do ferrolho (ficam nas folhas mesmo sem a barra)
    for ax in (VAO_X0 + 3, VAO_X1 - 3):
        for y in (FERRO_Y - 1, FERRO_Y + 4):
            for x in (ax - 1, ax, ax + 1):
                px[(x, y)] = REJ
        for y in range(FERRO_Y - 1, FERRO_Y + 5):
            px[(ax - 2, y)] = ESC
            px[(ax + 2, y)] = ESC
    return px


FOLHAS = folhas()
BR_PTS = sorted((BR_X + dx, BR_Y + dy) for (dx, dy) in BRASAO)


def ferrolho(px, recuo):
    """Barra de ferro atravessando as folhas, recuada 'recuo' px para dentro da parede esquerda."""
    cores = (P_LUZ, PEDRA, P_SOMBRA, REJ)
    for x in range(VAO_X0, VAO_X1 + 1 - recuo):
        for k, cor in enumerate(cores):
            px[(x, FERRO_Y + k)] = cor
        if (x - VAO_X0 + recuo) % 6 == 2:
            px[(x, FERRO_Y)] = P_BRILHO
    ponta = VAO_X1 - recuo
    if ponta >= VAO_X0:
        for k in range(4):
            px[(ponta, FERRO_Y + k)] = ESC  # a ponta da barra


def brasao_reflexo(px, centro, largura=1.5, forte=False):
    """Reflexo diagonal correndo pelo brasao (x + y perto de 'centro')."""
    for (x, y) in BR_PTS:
        d = abs((x - BR_X) + (y - BR_Y) - centro)
        if d <= largura:
            px[(x, y)] = BRANCO if (forte or d < 0.6) else OURO[0]


# ------------------------------------------------------------------ quadros
def _abre(f):
    """Fracao de abertura (0..1) das folhas: fechadas ate o 8, abrem do 9 ao 15."""
    if f <= 8:
        return 0.0
    t = (f - 8) / 7.0
    return 0.45 * t + 0.55 * (1 - math.cos(math.pi * t)) / 2


# Corredor atras das folhas (lote 35, portao em 1o plano): um tunel com profundidade em vez de
# um retangulo chapado. Ponto de fuga no meio do vao; as paredes de lado (fiadas convergindo e
# pilares cada vez mais juntos) fecham ate a boca do fundo, onde uma portinha distante e
# quente (a escada do topo) fica acesa; no chao o tapete vermelho da torre some na distancia.
FUGA = (23.5, 41.0)               # ponto de fuga (centro de pixel)
FUNDO_X0, FUNDO_X1 = 16, 31       # boca do fundo do corredor
FUNDO_Y0, FUNDO_Y1 = 29, 52       # topo e chao da boca do fundo
MAD_FUNDO = c("3e2731")           # tons quentes apagados da portinha distante
TAP, TAP_SOMBRA, TAP_BEIRA = c("a22633"), c("3e2731"), c("be4a2f")


def _corredor():
    px = {}
    perto = CHAO - 1                     # ultima linha do chao (62)
    for (x, y) in VAO:
        xc = x + 0.5
        # fracao do caminho entre a beira do vao (0) e a boca do fundo (1)
        if xc < FUNDO_X0:
            fl = (FUNDO_X0 - xc) / (FUNDO_X0 - VAO_X0)          # parede esquerda
        elif xc > FUNDO_X1 + 1:
            fl = (xc - FUNDO_X1 - 1) / (VAO_X1 + 1 - FUNDO_X1 - 1)  # parede direita
        else:
            fl = 0.0
        topo = FUNDO_Y0 - fl * (FUNDO_Y0 - 16)       # linha do teto descendo para a boca
        chao = FUNDO_Y1 + fl * (perto - FUNDO_Y1)    # linha do chao subindo para a boca
        if y >= chao - 0.01 and y >= FUNDO_Y1:
            # chao em perspectiva: faixas mais claras perto, tapete no meio
            t = (y - FUNDO_Y1) / float(perto - FUNDO_Y1)   # 0 longe .. 1 perto
            meio = 4.0 + 5.0 * t                            # meia largura do tapete
            dx = abs(xc - 24.0)
            if dx <= meio:
                if dx > meio - 1.0:
                    cor = TAP_BEIRA if t > 0.5 else TAP_SOMBRA   # barra dourada apagada
                else:
                    cor = TAP if t > 0.25 else TAP_SOMBRA
            else:
                cor = P_SOMBRA if t > 0.6 else REJ
            if y in (FUNDO_Y1 + 3, FUNDO_Y1 + 7) and cor in (P_SOMBRA, REJ):
                cor = ESC if cor == REJ else REJ               # juntas transversais
            px[(x, y)] = cor
        elif fl > 0.0 and topo <= y < chao:
            # paredes de lado: fiadas que convergem para o ponto de fuga e pilares
            cor = REJ
            for h in (0.25, 0.5, 0.75):
                yy = topo + h * (chao - topo)
                if abs(y + 0.5 - yy) < 0.5:
                    cor = ESC
            if round(fl * 10) in (10, 6, 3) and abs(fl * 10 - round(fl * 10)) < 0.3:
                cor = P_SOMBRA if xc < 24 else ESC      # quina dos pilares (luz da esquerda)
            if abs(y + 0.5 - topo) < 0.75 or abs(y + 0.5 - chao) < 0.75:
                cor = ESC                               # aresta teto/parede e parede/chao
            px[(x, y)] = cor
        else:
            px[(x, y)] = ESC                            # teto e o fundo escuro
    # a boca do fundo: portinha distante acesa (calor da escada do topo)
    for y in range(FUNDO_Y0 + 9, FUNDO_Y1):
        for x in range(21, 27):
            arco = y == FUNDO_Y0 + 9 and x in (21, 26)
            if arco:
                continue
            borda = x in (21, 26) or y == FUNDO_Y0 + 9 or (y == FUNDO_Y0 + 10 and x in (22, 25))
            px[(x, y)] = MAD_FUNDO if borda else MAD_SOMBRA
    for (x, y) in ((23, FUNDO_Y1 - 4), (24, FUNDO_Y1 - 4), (23, FUNDO_Y1 - 5)):
        px[(x, y)] = OURO[2]                            # a tocha la longe
    px[(24, FUNDO_Y1 - 5)] = OURO[1]
    px[(23, FUNDO_Y1 - 6)] = OURO[0]
    for x in range(21, 27):
        px[(x, FUNDO_Y1 - 1)] = MAD_SOMBRA if 22 <= x <= 25 else MAD_FUNDO  # luz no chao
    return px


def quadro(f):
    px = dict(MOLDURA)
    folha = dict(FOLHAS)
    # ---- estado das pecas sobre as folhas
    if f <= 3:
        ferrolho(folha, 0)
        brasao_reflexo(folha, -2 + f * 5)
        # o brilho gira no aro da fechadura (dois pontos opostos)
        n = len(BORDA_FECH)
        for k in (0, n // 2):
            folha[BORDA_FECH[(f * 4 + k) % n]] = BRANCO
        if f % 2 == 1:
            px[(23, 2)], px[(24, 3)] = BRANCO, RUBI_LUZ  # o rubi pulsa
    elif f == 4:
        ferrolho(folha, 0)
        for q in ((23, 36), (24, 36), (22, 37), (25, 37), (22, 38), (25, 38), (23, 39), (24, 39)):
            folha[q] = P_BRILHO           # argola da chave de prata (em pe)
        folha[(23, 37)], folha[(24, 37)] = P_LUZ, ESC
        folha[(23, 38)], folha[(24, 38)] = ESC, P_LUZ
        folha[(23, 40)], folha[(24, 40)] = PEDRA, P_SOMBRA
    elif f == 5:
        ferrolho(folha, 0)
        for q in ((22, 37), (23, 37), (24, 37), (25, 37), (21, 38), (26, 38), (22, 39),
                  (23, 39), (24, 39), (25, 39)):
            folha[q] = P_BRILHO           # a chave girada (deitada)
        folha[(23, 38)], folha[(24, 38)] = ESC, ESC
        for q in ((20, 35), (27, 35), (19, 41), (28, 41)):
            folha[q] = BRANCO              # estalo
    elif f == 6:
        ferrolho(folha, 7)
        for q in ((22, 38), (23, 38), (24, 38), (25, 38), (23, 37), (24, 39)):
            folha[q] = P_BRILHO
        folha[(23, 37)] = BRANCO
        brasao_reflexo(folha, BR_W * 0.5, largura=3.0)
        for q in ((VAO_X1 - 7, FERRO_Y - 2), (VAO_X1 - 9, FERRO_Y + 5)):
            folha[q] = BRANCO              # faisca da barra correndo
    elif f == 7:
        ferrolho(folha, 26)
        for (x, y) in BR_PTS:
            folha[(x, y)] = OURO[0] if (x + y) % 3 else BRANCO  # o brasao acende inteiro
        for q in ((23, 36), (23, 38), (22, 37), (24, 37), (23, 37)):
            folha[q] = BRANCO              # a chave vira brilho
    # f == 8: fechado e destrancado (sem ferrolho), nada brilha
    # ---- folhas: fechadas (f <= 8) ou girando para dentro
    a = _abre(f)
    if a <= 0.0:
        for q, cor in folha.items():
            if cor is not None:
                px[q] = cor
    else:
        for q, cor in _corredor().items():
            px[q] = cor
        th = a * math.pi / 2
        meia = SEAM - VAO_X0                  # 18 px por folha
        larg = max(2, int(round(meia * math.cos(th))))
        esc = 0 if th < math.radians(30) else (1 if th < math.radians(60) else 2)
        k = 0.2 * math.sin(th)                # a ponta solta fica mais baixa (mais longe)
        cy = 34.0
        for lado_esq in (True, False):
            for i in range(larg):
                u = (i + 0.5) * meia / larg   # 0 = dobradica
                ui = min(meia - 1, int(u))
                xs = VAO_X0 + i if lado_esq else VAO_X1 - i
                xa = VAO_X0 + ui if lado_esq else VAO_X1 - ui
                s = 1.0 - k * (u / meia)
                for y in range(H):
                    ya = int(math.floor(cy + (y + 0.5 - cy) / s))
                    if (xs, y) not in VAO:
                        continue
                    cor = folha.get((xa, ya))
                    if cor is None:
                        continue
                    if i == larg - 1 and larg < meia:
                        cor = MAD_LUZ if lado_esq else MAD_SOMBRA  # a quina da folha
                    for _ in range(esc):
                        cor = ESCURECE.get(cor, cor)
                    px[(xs, y)] = cor
            # a beira de baixo da folha (contorno) para ela nao "flutuar" no corredor
    # ---- contornos: borda do retangulo e a beira de dentro do arco
    for x in range(W):
        px[(x, 0)] = ESC
        px[(x, CHAO)] = ESC
    for y in range(H):
        px[(0, y)] = ESC
        px[(W - 1, y)] = ESC
    for (x, y) in list(px):
        if (x, y) in VAO:
            continue
        if any((x + dx, y + dy) in VAO for dx, dy in V4):
            px[(x, y)] = ESC
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = im.load()
    for (x, y), cor in px.items():
        if cor is not None and 0 <= x < W and 0 <= y < H:
            d[x, y] = cor
    return im


def tira(quadros):
    im = Image.new("RGBA", (W * len(quadros), H), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        im.paste(q, (i * W, 0))
    return im


def distintos(imgs):
    vistos = []
    idx = []
    for im in imgs:
        b = im.tobytes()
        if b not in vistos:
            vistos.append(b)
        idx.append(vistos.index(b))
    return len(vistos), idx


def checa_paleta(im):
    ruins = set()
    for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        if p[3] not in (0, 255) or (p[3] and p[:3] not in PAL):
            ruins.add(p)
    return not ruins


def previa(quadros):
    escuro = (24, 20, 37, 255)
    sep = 2
    lin = Image.new("RGBA", ((W + sep) * 8, (H + sep) * 2), escuro)
    for i, q in enumerate(quadros):
        lin.alpha_composite(q, ((i % 8) * (W + sep), (i // 8) * (H + sep)))
    lin = lin.resize((lin.width * 5, lin.height * 5), Image.NEAREST)
    # na parede da torre, com os blocos de pedra em volta
    parede = Image.open(os.path.join(ARTE, "fundo", "parede.png")).convert("RGBA")
    cena = Image.new("RGBA", (128, 96), escuro)
    for y in range(0, 96, parede.height):
        for x in range(0, 128, parede.width):
            cena.alpha_composite(parede, (x, y))
    cena.alpha_composite(quadros[1], (8, 96 - 16 - H))
    cena.alpha_composite(quadros[13], (72, 96 - 16 - H))
    for x in range(128):
        for y in range(80, 96):
            cena.putpixel((x, y), (0x5a, 0x69, 0x88, 255) if y > 80 else ESC)
    cena = cena.resize((cena.width * 4, cena.height * 4), Image.NEAREST)
    out = Image.new("RGBA", (max(lin.width, cena.width), lin.height + cena.height + 12),
                    (90, 90, 90, 255))
    out.alpha_composite(lin, (0, 0))
    out.alpha_composite(cena, (0, lin.height + 12))
    out.save(os.path.join(OUT, "revisao_30.png"))
    fr = []
    for q in quadros + quadros[::-1][:8]:
        bg = Image.new("RGBA", q.size, escuro)
        bg.alpha_composite(q)
        fr.append(bg.convert("RGB").resize((W * 6, H * 6), Image.NEAREST))
    fr[0].save(os.path.join(OUT, "revisao_30_portao.gif"), save_all=True, append_images=fr[1:],
               duration=110, loop=0, disposal=1)


def main():
    quadros = [quadro(f) for f in range(N)]
    im = tira(quadros)
    n, idx = distintos(quadros)
    ok = checa_paleta(im) and n == N
    print("portao_topo  %dx%d  %d distintos %s%s" % (im.width, im.height, n, idx,
                                                    "" if ok else "  !! reprovada"))
    previa(quadros)
    print("previa: tools/arte/saida/revisao_30.png (+ revisao_30_portao.gif)")
    if "--salvar" in sys.argv:
        if not ok:
            print("NAO gravei: corrija os avisos acima")
            return
        dest = os.path.join(ARTE, "portao_topo.png")
        im.save(dest)
        print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
