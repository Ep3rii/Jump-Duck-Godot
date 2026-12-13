"""Revisao de arte, lote 2: inimigos comuns redesenhados direto em pixels do jogo (1:1),
16 desenhos REALMENTE diferentes em cada animacao, com aviso (grito) e derrota.

Pecas (gravadas com --salvar em assets/sprites/arte/, 1 px do arquivo = 1 px do jogo):
  raposa.png       736x17   quadro 23x17  trote 0-15, derrota 16-31 (achata, quica, gira, de costas, some)
  jacare.png      1536x14   quadro 32x14  nado 0-15, mordida 16-31, derrota 32-47 (vira e afunda)
  gaviaozinho.png 1728x29   quadro 27x29  voo 0-15, rasante 16-31, grito 32-47, derrota 48-63
                                          (PIVO (13,14))
  aguia.png       3552x37   quadro 37x37  voo 0-15, mergulho 16-31, presa no chao 32-47,
                                          grito 48-63, presa na parede 64-79, derrota 80-95
                                          (PIVO (18,18), PIVO_PRESA (27,28), PIVO_PAREDE (33,18))
  As aves sao desenhadas num quadro grande e recortadas com 1 px vazio em volta da uniao de todos
  os quadros (nada cortado); o script FALHA (e nao grava) se algum desenho encostar na borda.
  tontura.png      192x12   quadro 12x12  3 estrelinhas girando (centro (6,6) = topo da cabeca)

Estilo: o das pecas boas recentes (fazenda.py, torre_rei.py, animais.py): cores chapadas da
Endesga 32, luz de cima/esquerda, contorno de 1 px na cor da familia (3e2731 nos bichos; o
jacare segue o verde-escuro 193c3e do jacare chefe), juntas internas em meio-tom.
As aves sao um "boneco" de poligonos (corpo, cabeca, cauda, duas asas de dois segmentos com
penas na borda de tras): cada quadro tem os angulos proprios, entao nada e repetido e da para
girar o boneco inteiro (rasante, mergulho, presa, rodopio da derrota) sem girar pixels.

Uso: python tools/arte/revisao_02_inimigos.py [--salvar]
     previa em tools/arte/saida/revisao_02.png e GIFs revisao_02_*.gif"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.contorno import contorna, CONTORNO, CONTORNO_FOLHA  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from pixelkit.paleta import hexc  # noqa: E402
from estilo import Desenho  # noqa: E402
from inimigos import R_CORPO, R_CAUDA, mapa  # noqa: E402  (mapas aprovados da raposa)

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ paleta (Endesga 32)
PRETO, ESC, MARROM, COBRE = hexc("181425"), hexc(CONTORNO), hexc("733e39"), hexc("b86f50")
PELE, CREME, BRANCO, CINZA = hexc("e4a672"), hexc("ead4aa"), hexc("ffffff"), hexc("8b9bb4")
CINZA_E = hexc("5a6988")
LARANJA, LARANJA_S, VERMELHO = hexc("f77622"), hexc("be4a2f"), hexc("e43b44")
AMARELO, OURO = hexc("fee761"), hexc("feae34")
AREIA = hexc("c28569")
J_COR, J_LONGE, J_ESC, J_LUZ = hexc("3e8948"), hexc("265c42"), hexc(CONTORNO_FOLHA), hexc("63c74d")

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


# ------------------------------------------------------------------ utilidades de grade
def vazio(cv, x, y):
    return not cv.inside(x, y) or cv.px[y][x] is None


def copia(cv):
    out = Canvas(cv.w, cv.h)
    for y in range(cv.h):
        out.px[y] = list(cv.px[y])
        out.part[y] = list(cv.part[y])
    return out


def desloca(cv, dx, dy):
    out = Canvas(cv.w, cv.h)
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.px[y][x] is not None and out.inside(x + dx, y + dy):
                out.px[y + dy][x + dx] = cv.px[y][x]
    return out


def dissolve(cv, frac, semente=0):
    """Some em quadriculado (Bayer 4x4): frac 0 = inteiro, 1 = nada. Alfa sempre 0 ou 255."""
    out = copia(cv)
    lim = frac * 16.0
    for y in range(cv.h):
        for x in range(cv.w):
            if out.px[y][x] is not None and BAYER[(y + semente) % 4][(x + semente) % 4] < lim:
                out.px[y][x] = None
    return out


def tira_contorno(cv, cores):
    """Tira o anel de fora (pixels de 'cores' na beirada da silhueta)."""
    out = copia(cv)
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.px[y][x] in cores and any(vazio(cv, x + dx, y + dy)
                                            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out.px[y][x] = None
    return out


def escala_y(cv, sy, ay, cores_contorno, contorno):
    """Achata/estica na vertical em volta da linha ay (sy < 0 = de cabeca para baixo), pelo
    vizinho mais proximo, refazendo o contorno de 1 px depois (sy = -1 so espelha: pernas
    finas de 2 px nao perdem nada)."""
    if abs(sy + 1.0) < 1e-6:
        out = Canvas(cv.w, cv.h)
        for y in range(cv.h):
            ys = int(math.floor(2 * ay - y - 0.5))
            if 0 <= ys < cv.h:
                out.px[y] = list(cv.px[ys])
        return out
    base = tira_contorno(cv, cores_contorno)
    out = Canvas(cv.w, cv.h)
    if abs(sy) < 1e-3:
        return out
    for y in range(cv.h):
        sy_src = ay + (y + 0.5 - ay) / sy
        ys = int(math.floor(sy_src))
        if 0 <= ys < cv.h:
            for x in range(cv.w):
                out.px[y][x] = base.px[ys][x]
    contorna(out, contorno)
    return out


def borda_escura(cv, clara, escura):
    """Os pixels 'clara' que encostam no vazio viram 'escura' (contorno externo da familia)."""
    troca = [(x, y) for y in range(cv.h) for x in range(cv.w)
             if cv.px[y][x] == clara and any(vazio(cv, x + dx, y + dy)
                                            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for x, y in troca:
        cv.px[y][x] = escura


def assinatura(cv):
    return tuple(tuple(r) for r in cv.px)


def forma(cv):
    ys = [y for y in range(cv.h) if any(p is not None for p in cv.px[y])]
    if not ys:
        return ()
    xs = [x for x in range(cv.w) if any(cv.px[y][x] is not None for y in range(cv.h))]
    return tuple(tuple(cv.px[y][min(xs):max(xs) + 1]) for y in range(min(ys), max(ys) + 1))


def confere(nome, quadros, blocos):
    """Imprime quantos desenhos distintos (descontando deslocamento) cada bloco tem."""
    ok = True
    for ini, rot in blocos:
        bloco = quadros[ini:ini + 16]
        dist = len({assinatura(q) for q in bloco})
        formas = len({forma(q) for q in bloco})
        bom = dist == 16 and formas == 16
        ok &= bom
        print("  %-12s %-14s %2d distintos, %2d formas %s" % (nome, rot, dist, formas, "" if bom else "<<<"))
    return ok


# ------------------------------------------------------------------ boneco de ave
def _rot(p, ang, c=(0.0, 0.0)):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def _oval(cx, cy, rx, ry, n=20):
    return [(cx + math.cos(2 * math.pi * (i + 0.5) / n) * rx, cy + math.sin(2 * math.pi * (i + 0.5) / n) * ry)
            for i in range(n)]


def _dir(ang):
    """Vetor da asa: 0 graus = para tras (-x), positivo = para cima."""
    a = math.radians(ang)
    return (-math.cos(a), -math.sin(a))


def _asa(S, a1, a2, L1, L2, w1, w2, penas):
    """Poligono da asa: braco (S -> cotovelo) e mao (cotovelo -> ponta), borda da frente lisa
    e a de tras em dentes de 1 px (penas)."""
    d1 = _dir(a1)
    E = (S[0] + d1[0] * L1, S[1] + d1[1] * L1)
    d2 = _dir(a1 + a2)
    T = (E[0] + d2[0] * L2, E[1] + d2[1] * L2)
    # normal "da frente" (lado de cima da asa quando ela esta para tras)
    n1 = (d1[1], -d1[0])
    n2 = (d2[1], -d2[0])
    if a1 < -90 or a1 > 90:
        n1, n2 = (-n1[0], -n1[1]), (-n2[0], -n2[1])
    frente = [(S[0] + n1[0] * w1 * 0.5, S[1] + n1[1] * w1 * 0.5),
              (E[0] + (n1[0] + n2[0]) * 0.25 * w2, E[1] + (n1[1] + n2[1]) * 0.25 * w2), T]
    tras = []
    # borda de tras: da ponta volta ao cotovelo e ao ombro, com dentes
    for i in range(1, penas + 1):
        f = i / float(penas + 1)
        bx = T[0] + (E[0] - T[0]) * f - n2[0] * w2 * f
        by = T[1] + (E[1] - T[1]) * f - n2[1] * w2 * f
        dente = 0.9 if i % 2 else 0.0
        tras.append((bx - n2[0] * dente, by - n2[1] * dente))
    tras.append((E[0] - n2[0] * w2 * 0.9, E[1] - n2[1] * w2 * 0.9))
    tras.append((S[0] - n1[0] * w1 * 0.6, S[1] - n1[1] * w1 * 0.6))
    return frente + tras, T


ESP_GAV = dict(
    k=1.0, W=23, H=19, piv=(10, 10), cauda_len=9.2,
    corpo=AREIA, asa=AREIA, asa_longe=COBRE, peito=CREME, cabeca=AREIA, cauda=AREIA,
    luz={AREIA: PELE}, junta=MARROM, ponta=CREME, rosto=PELE, sobrancelha=MARROM,
)
ESP_AGU = dict(
    k=1.4, W=31, H=26, piv=(14, 13), cauda_len=9.6,
    corpo=MARROM, asa=COBRE, asa_longe=MARROM, peito=None, cabeca=BRANCO, cauda=BRANCO,
    luz={COBRE: PELE, MARROM: COBRE}, junta=MARROM, ponta=None, rosto=BRANCO, sobrancelha=CINZA,
)


def ave(esp, a1=40.0, a2=-10.0, env=1.0, giro=0.0, dy=0.0, dx=0.0, bico=0, crista=0,
        pernas=0.0, garra=0, cauda_abre=0.0, olho="bravo", penas_soltas=(), cabeca_dy=0.0,
        far_a1=None, far_a2=None, origem=None, pescoco=0.0, cauda_len=None):
    """Desenha a ave de lado, olhando para a direita, num quadro esp['W'] x esp['H'].
    a1/a2 = angulos do braco e da mao da asa de perto (graus; 0 = para tras, + = para cima);
    env = comprimento da asa; giro = gira o boneco inteiro (graus, + = bico para baixo) em volta
    do meio do corpo; bico 0..2 = abertura; crista 0..2 = penas da cabeca arrepiadas;
    pernas 0..1 = esticadas para a frente/baixo; garra 0..2 = dedos abertos; olho: bravo/x.
    origem = onde o meio do corpo cai no quadro (padrao esp['piv'])."""
    k = esp["k"]
    W, H = esp["W"], esp["H"]
    ox, oy = origem if origem is not None else esp["piv"]
    ox, oy = ox + dx + 0.5, oy + dy + 0.5
    d = Desenho(W, H)

    def T(p):
        q = _rot((p[0] * k, p[1] * k), giro)
        return (q[0] + ox, q[1] + oy)

    def P(pts):
        return [T(p) for p in pts]

    def px(x, y, cor, parte=None):
        q = T((x, y))
        d.cv.set(int(math.floor(q[0])), int(math.floor(q[1])), cor, parte)

    fa1 = a1 if far_a1 is None else far_a1
    fa2 = a2 if far_a2 is None else far_a2
    # asa de longe (atras do corpo), um pouco a frente e acima, mais escura
    poli, _ = _asa((0.8, -2.6), fa1 + 6, fa2, 4.6 * env, 5.4 * env, 3.6, 2.6, 5)
    d.poli(P(poli), esp["asa_longe"], "asa_longe")
    # cauda em leque (abre mais no freio), com um corte entre duas penas na ponta
    ab = 1.0 + cauda_abre
    cl = esp["cauda_len"] if cauda_len is None else cauda_len
    d.poli(P([(-4.0, -1.6), (-cl + 0.5, -3.0 * ab), (-cl, 0.2), (-cl + 0.6, 2.2 * ab), (-4.0, 2.0)]),
           esp["cauda"], "cauda")
    # corpo
    d.poli(P(_oval(0.0, 0.0, 6.4, 3.1)), esp["corpo"], "corpo")
    if esp["peito"] is not None:
        d.poli(P(_oval(2.6, 1.6, 3.6, 1.4)), esp["peito"], None, so=["corpo"])
    # cabeca (sobe/abaixa com cabeca_dy; pescoco estica para a frente)
    hx, hy = 6.4 + pescoco, -2.6 + cabeca_dy
    d.poli(P(_oval(hx, hy, 2.9, 2.7, 16)), esp["cabeca"], "cabeca")
    # crista arrepiada (grito): 1-2 penas em cima da cabeca, para tras
    for i in range(crista):
        d.poli(P([(hx - 1.6 - i * 1.1, hy - 2.0), (hx - 2.6 - i * 1.3, hy - 3.8 - 0.4 * i),
                  (hx - 0.6 - i * 1.1, hy - 2.4)]), esp["cabeca"], "cabeca")
    # pernas: recolhidas (traco laranja) ou esticadas com os dedos abertos
    pts_pernas = []
    if pernas > 0.05:
        for i, bx in enumerate((0.8, 3.0)):
            comp = 1.0 + 3.2 * pernas
            for s in range(int(comp) + 1):
                pts_pernas.append((bx + 0.35 * s, 2.6 + s, LARANJA))
            fy = 2.6 + int(comp) + 1
            fx = bx + 0.35 * (int(comp) + 1)
            pts_pernas.append((fx, fy, AMARELO))
            if garra >= 1:
                pts_pernas.append((fx + 1, fy, AMARELO))
            if garra >= 2:
                pts_pernas.append((fx - 1, fy, AMARELO))
                pts_pernas.append((fx + 1.6, fy + 0.9, ESC))
    else:
        for bx in (0.0, 1.0, 2.0)[:2 if k < 1.2 else 3]:
            pts_pernas.append((bx, 3.0, LARANJA))
    for x, y, cor in pts_pernas:
        px(x, y, cor, "pata")
    # asa de perto por cima de tudo
    poli, ponta = _asa((-0.6, -1.6), a1, a2, 4.8 * env, 5.8 * env, 4.2, 3.0, 6)
    d.poli(P(poli), esp["asa"], "asa")
    # penas soltas (derrota): pedacinhos de 1x2 que voam
    for (fx, fy) in penas_soltas:
        q = (fx + ox, fy + oy)
        for j in range(2):
            d.cv.set(int(q[0]), int(q[1]) + j, esp["asa"] if esp["asa"] != BRANCO else CREME, "pena")
    cv = d.cv
    # bico em gancho (amarelo, ponta laranja) encostado na frente da cabeca
    bx0, by0 = hx + 2.6, hy - 0.8
    cor_bico = AMARELO
    if bico == 0:
        bpx = [(0, 0, cor_bico), (1, 0, cor_bico), (0, 1, cor_bico), (1, 1, OURO), (2, 1, LARANJA)]
        if k > 1.2:
            bpx += [(2, 0, cor_bico), (2, 2, LARANJA), (1, 2, OURO)]
    else:
        abre = bico
        bpx = [(0, 0, cor_bico), (1, 0, cor_bico), (2, 0, cor_bico), (2, 1, LARANJA)]
        for j in range(abre):
            bpx.append((0, 1 + j, VERMELHO))
        bpx += [(0, 1 + abre, cor_bico), (1, 1 + abre, OURO)]
        if k > 1.2:
            bpx += [(3, 1, LARANJA), (1, 1, VERMELHO) if abre >= 2 else (1, 1, AMARELO)]
    for bx, by, c in bpx:
        px(bx0 + bx / k, by0 + by / k, c, "bico")
    # olho (1 px quase preto) e sobrancelha brava
    ex, ey = hx + 0.7, hy - 0.4
    if olho == "x":
        for (a, b) in ((-1, -1), (0, 0), (1, 1), (-1, 1), (1, -1)):
            px(ex + a / k, ey + b / k, PRETO, "olho")
    elif olho == "fechado":
        for a in (-1, 0, 1):
            px(ex + a / k, ey, PRETO, "olho")
    else:
        px(ex - 1.0 / k, ey - 1.0 / k, esp["sobrancelha"], "olho")
        px(ex, ey - 1.0 / k, esp["sobrancelha"], "olho")
        px(ex, ey, PRETO, "olho")
    # juntas internas em meio-tom (o escuro fica so na silhueta)
    juntas = [("asa", "corpo"), ("asa", "cabeca"), ("asa", "cauda"), ("asa", "asa_longe"),
              ("cabeca", "corpo"), ("corpo", "cauda"), ("corpo", "asa_longe"), ("cabeca", "asa_longe"),
              ("asa", "pata")]
    marca = []
    for y in range(H):
        for x in range(W):
            a = cv.part[y][x]
            if a is None or cv.px[y][x] is None:
                continue
            for b_ in [b for (aa, b) in juntas if aa == a]:
                if any(cv.inside(x + ddx, y + ddy) and cv.part[y + ddy][x + ddx] == b_
                       and cv.px[y + ddy][x + ddx] is not None
                       for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    marca.append((x, y))
                    break
    junta = esp["junta"]
    for x, y in marca:
        if cv.part[y][x] == "cabeca" and esp["cabeca"] == BRANCO:
            cv.px[y][x] = CINZA
        elif cv.part[y][x] == "asa" and esp["asa"] == MARROM:
            cv.px[y][x] = ESC
        else:
            cv.px[y][x] = junta
    # luz de cima: 1 px mais claro na primeira linha de cada parte que tem luz
    luz = esp["luz"]
    acende = []
    for y in range(H):
        for x in range(W):
            c = cv.px[y][x]
            if c in luz and (vazio(cv, x, y - 1) or cv.part[y - 1][x] != cv.part[y][x]):
                acende.append((x, y, luz[c]))
    for x, y, c in acende:
        cv.px[y][x] = c
    # ponta clara da cauda (gaviaozinho)
    if esp["ponta"] is not None:
        for y in range(H):
            for x in range(W):
                if cv.part[y][x] == "cauda" and cv.px[y][x] in (esp["cauda"], luz.get(esp["cauda"])) \
                        and vazio(cv, x - 1, y):
                    cv.px[y][x] = esp["ponta"]
    contorna(cv, ESC)
    return cv


# ------------------------------------------------------------------ gaviaozinho
def _voo(i, n=16):
    """Angulos da batida de asa: descida rapida (asa esticada), subida lenta (mao dobrada)."""
    f = i / float(n)
    if f < 0.4375:  # 7 quadros descendo
        t = f / 0.4375
        e = 0.5 - 0.5 * math.cos(math.pi * t)
        a1 = 72 - 128 * e
        a2 = -6 - 10 * math.sin(math.pi * t)
        env = 1.0 + 0.06 * math.sin(math.pi * t)
        dy = -1.0 * math.sin(math.pi * t)
    else:           # 9 quadros subindo
        t = (f - 0.4375) / 0.5625
        e = 0.5 - 0.5 * math.cos(math.pi * t)
        a1 = -56 + 128 * e
        a2 = -58 + 40 * e
        env = 0.84 + 0.12 * e
        dy = 0.9 * math.sin(math.pi * t)
    return a1, a2, env, dy


def gav_voo(i, esp=ESP_GAV):
    a1, a2, env, dy = _voo(i)
    cauda = 0.15 * math.sin(2 * math.pi * (i - 3) / 16.0)
    return ave(esp, a1=a1, a2=a2, env=env, dy=round(dy), cauda_abre=cauda,
               far_a1=a1 - 8 * math.sin(2 * math.pi * i / 16.0))


def gav_rasante(i, esp=ESP_GAV):
    """Arco do rasante (i/15 = fase t do arco): desce de bico para baixo com as asas fechadas,
    abre as garras e freia no ponto mais baixo, sobe batendo as asas de volta."""
    t = i / 15.0
    giro = 34 * math.cos(math.pi * t) if t < 0.5 else 22 * math.cos(math.pi * t)                    # + = bico para baixo
    perto = math.exp(-((t - 0.5) / 0.17) ** 2)           # 1 no ponto mais baixo
    if t < 0.5:
        a1 = 14 + 50 * perto + 4 * math.sin(i * 2.1)
        a2 = -14 - 6 * perto
        env = 0.78 + 0.2 * perto
    else:
        s = (t - 0.5) / 0.5
        a1 = 64 - 90 * math.sin(math.pi * s * 1.5) * (1 - 0.3 * perto)
        a2 = -12 - 30 * max(0.0, math.sin(math.pi * s * 1.5 + 1.0))
        env = 0.98 - 0.08 * s
    return ave(esp, a1=a1, a2=a2, env=env, giro=giro, pernas=perto, garra=int(round(2 * perto)),
               cauda_abre=0.35 * perto, cabeca_dy=0.6 * perto, far_a1=a1 - 6)


def gav_grito(i, esp=ESP_GAV, abre_max=2):
    """Aviso: para no ar, ergue as asas aos poucos batendo curto, arrepia a crista e abre e
    fecha o bico gritando (16 quadros, laco)."""
    f = i / 16.0
    sobe = 0.5 - 0.5 * math.cos(2 * math.pi * f)          # asas sobem e voltam no laco
    a1 = 38 + 28 * sobe + 8 * math.sin(4 * math.pi * f + 0.6)
    a2 = -26 - 14 * sobe + 7 * math.cos(4 * math.pi * f)
    bico = (0, 1, 2, 2, 1, 2, 2, 1, 0, 0, 1, 2, 2, 2, 1, 0)[i]
    bico = min(bico, abre_max)
    crista = (0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 1, 1, 1, 0, 0, 0)[i]
    dy = round(-0.8 * math.sin(4 * math.pi * f))
    return ave(esp, a1=a1, a2=a2, env=0.92 + 0.08 * sobe, dy=dy, bico=bico, crista=crista,
               cauda_abre=0.25 * sobe, cabeca_dy=-0.4 * sobe, far_a1=a1 + 4)


def _penas(i, n, seed, alcance):
    out = []
    if i < 2:
        return out
    for j in range(n):
        ang = seed * 1.7 + j * 2.4
        r = (i - 1) * alcance / 14.0 * (0.6 + 0.4 * ((j * 37 + seed) % 5) / 4.0)
        out.append((math.cos(ang) * r, math.sin(ang) * r * 0.7 - (i - 1) * 0.25 + 2))
    return out


def ave_derrota(i, esp):
    """Rodopio: o boneco gira (cada quadro um angulo), asas moles, olhos em X, penas soltando;
    os ultimos quadros somem em quadriculado (o jogo faz a queda)."""
    giro = -(i * 34 + 4 * i * i / 15.0)
    a1 = 30 + 40 * math.sin(i * 1.3)
    a2 = -40 + 25 * math.cos(i * 0.9)
    cv = ave(esp, a1=a1, a2=a2, env=0.72, giro=giro, olho="x", bico=1, pernas=0.6, garra=1, cauda_len=7.6,
             penas_soltas=_penas(i, 4, 3, 9 * esp["k"]))
    if i >= 12:
        cv = dissolve(cv, (i - 11) / 5.0, i)
    return cv


# ------------------------------------------------------------------ aguia
def agu_voo(i, esp=ESP_AGU):
    return gav_voo(i, esp)


def agu_mergulho(i, esp=ESP_AGU):
    """Mergulho em diagonal (laco de 16), com desenho novo em cada quadro: as asas recolhem e
    abrem um pouco num ciclo (2-3 px na ponta), as penas da ponta vibram em 4 estados, a cauda
    abre e fecha, as garras se ajeitam (recolhidas -> abertas -> fechando) e a cabeca estica."""
    f = 2 * math.pi * i / 16.0
    vib = (0, 1, -1, 1)[i % 4]                          # penas da ponta vibrando ao vento
    a1 = 12 + 14 * math.sin(f) + 3 * vib
    a2 = -14 + 12 * math.cos(f) - 5 * vib
    env = 0.80 + 0.13 * math.sin(f + 0.8)               # asa recolhe e abre
    pernas = 0.55 + 0.45 * math.cos(f)
    garra = (2, 2, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 2, 2, 2)[i]
    return ave(esp, a1=a1, a2=a2, env=env, giro=38 + 4 * math.sin(f + 2.0),
               pernas=pernas, garra=garra, cauda_abre=0.45 * math.sin(f + 1.2) + 0.1,
               pescoco=0.7 * math.sin(f - 1.0), cabeca_dy=0.5 * math.cos(f),
               far_a1=a1 - 10 + 8 * math.cos(2 * f), far_a2=a2 + 6 * vib)




def _ponta_bico(esp, giro, origem, pescoco=0.0, cabeca_dy=0.0, lado=False):
    """Onde cai a ponta do bico para um giro e origem dados: o pixel de bico mais baixo (chao)
    ou o mais a direita (lado = parede). Conta o anel de contorno em volta do bico."""
    cv = ave(esp, giro=giro, origem=origem, pescoco=pescoco, cabeca_dy=cabeca_dy)
    alvo = None
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.part[y][x] == "bico" and cv.px[y][x] not in (ESC, None):
                chave = (x, y) if lado else (y, x)
                if alvo is None or chave > alvo[0]:
                    alvo = (chave, (x, y))
    return alvo[1]


def agu_presa(i, esp=ESP_AGU, alvo=(20, 23)):
    """Bico preso no chao: corpo de bico para baixo, ponta do bico FIXA em 'alvo' (o PIVO_PRESA
    do jogo sai da montagem); puxa para tras, bate as asas desesperada e a cauda abana."""
    f = 2 * math.pi * i / 16.0
    giro = 50 + 6 * math.sin(f)
    a1 = 60 + 34 * math.sin(2 * f + 0.4) + 10 * math.sin(f)
    a2 = -20 - 25 * max(0.0, math.cos(2 * f))
    pesc = -0.6 * (0.5 - 0.5 * math.cos(f))
    # acha a origem que poe a ponta do bico (laranja mais baixo) em PIVO_PRESA
    org = (alvo[0] - 12.0, alvo[1] - 17.0)
    for _ in range(5):
        p = _ponta_bico(esp, giro, org, pescoco=pesc)
        org = (org[0] + alvo[0] - p[0], org[1] + alvo[1] - p[1])
    assert _ponta_bico(esp, giro, org, pescoco=pesc) == tuple(alvo)
    cv = ave(esp, a1=a1, a2=a2, env=0.95, giro=giro, origem=org, pescoco=pesc, cauda_len=8.0, olho="fechado"
             if i in (5, 6) else "bravo", cauda_abre=0.3 * math.sin(f * 2 + 1), pernas=0.5 + 0.4 * math.sin(f),
             garra=1 + (i % 2), far_a1=a1 - 12 * math.cos(f))
    return cv


def agu_parede(i, esp=ESP_AGU, alvo=(29, 12)):
    """Bico preso na parede: corpo deitado, bico enfiado de lado (ponta FIXA em 'alvo', o
    PIVO_PAREDE do jogo), asas batendo e o corpo puxando para tras."""
    f = 2 * math.pi * i / 16.0
    a1, a2, env, _ = _voo((i * 2) % 16)
    a1 += 6 * math.sin(f)
    puxa = 0.5 - 0.5 * math.cos(f)
    giro = -6 * math.sin(f + 0.5)
    org = (alvo[0] - 15.0, alvo[1])
    for _ in range(5):
        p = _ponta_bico(esp, giro, org, pescoco=0.6 * puxa, lado=True)
        org = (org[0] + alvo[0] - p[0], org[1] + alvo[1] - p[1])
    assert _ponta_bico(esp, giro, org, pescoco=0.6 * puxa, lado=True) == tuple(alvo)
    return ave(esp, a1=a1, a2=a2, env=env, giro=giro, origem=org, pescoco=0.6 * puxa,
               pernas=0.4 + 0.5 * puxa, garra=2 if puxa > 0.5 else 1, cauda_abre=0.3 * puxa,
               olho="fechado" if i in (9, 10) else "bravo", far_a1=a1 + 10 * math.cos(f))


# ------------------------------------------------------------------ raposa
R_W, R_H = 23, 17
R_LEG = {"o": MARROM, "O": LARANJA, "s": LARANJA_S, "w": BRANCO, "k": PRETO}


def _perna(cv, hx, hy, fx, fy, perto):
    """Perna de 2 px do quadril (hx, hy) ate o pe (fx, fy), com o pe escuro."""
    n = max(1, fy - hy)
    for s in range(n + 1):
        x = int(round(hx + (fx - hx) * s / float(n)))
        y = hy + s
        cor = ESC if s == n else (MARROM if perto else ESC)
        cv.set(x, y, cor)
        cv.set(x + 1, y, ESC if not perto or s == n else MARROM)


def raposa_trote(i, pernas=None, olho=None):
    cv = Canvas(R_W, R_H)
    fase = 2 * math.pi * i / 16.0
    bob = 1 if math.sin(2 * fase + 0.6) > 0.55 else 0        # o corpo afunda 1 px no apoio
    rabo = int(round(1.4 * math.sin(fase - 0.9)))             # cauda: 3 alturas
    # quatro pernas, trote em diagonal (perto-tras com longe-frente)
    sets = pernas if pernas is not None else [
        (6, fase + math.pi, True), (14, fase, True), (10, fase + 0.35, False), (18, fase + math.pi + 0.35, False)]
    for hx, f, perto in sorted(sets, key=lambda s: s[2]):     # as de longe primeiro
        dx = 2.0 * math.cos(f)
        lift = 0
        if math.sin(f) < -0.2:
            lift = 1
        if math.sin(f) < -0.75:
            lift = 2
        _perna(cv, hx, 13 + bob, int(round(hx + dx)), 16 - lift, perto)
    mapa(cv, R_CAUDA, R_LEG, 0, 6 + bob - rabo)
    mapa(cv, R_CORPO, R_LEG, 0, 1 + bob)
    # orelha de tras mexe de vez em quando
    if i in (5, 6, 7):
        cv.set(15, 1 + bob, None)
        cv.set(15, 2 + bob, MARROM)
    if olho == "x":
        y = 5 + bob
        for (a, b) in ((17, y - 1), (18, y), (19, y - 1), (17, y + 1), (19, y + 1)):
            cv.set(a, b, PRETO)
    borda_escura(cv, MARROM, ESC)
    return cv


# Raposa de barriga para cima (linhas 10..16 do quadro, a mesma altura de corpo do trote):
# tronco deitado com a barriga clara em cima, cabeca de ponta-cabeca (queixo branco em cima,
# orelhas para baixo) com o olho em X; as pernas curtas (2 px) sao pintadas por cima, esperneando.
R_COSTAS = [
    "..............ooooooo..",
    "...ooooooooooowwwwwwOo.",
    "..oOOOOOOOOOOoOOOOOOOOk",
    "..oOOOOOOOOOOoOOOOkOOo.",
    "..oOOOOOOOOOOoOOOOOOo..",
    "..ossssssssssooOOoOOo..",
    "...ooooooooooo.oo.oo...",
]  # linhas 10..16
R_CAUDA_V = list(reversed(R_CAUDA))  # cauda de cabeca para baixo (ponta branca embaixo)
for _ln in R_COSTAS:
    assert len(_ln) == R_W, _ln


def raposa_costas(i, oy=0, rabo=0):
    """Barriga para cima, esperneando: cada quadro i tem as 4 pernas num ponto diferente do
    chute (pata sobe/desce 1 px e vai para tras/frente) e a cauda abana fraquinho."""
    cv = Canvas(R_W, R_H)
    mapa(cv, R_CAUDA_V, R_LEG, 0, 7 + oy + rabo)
    mapa(cv, R_COSTAS, R_LEG, 0, 10 + oy)
    borda_escura(cv, MARROM, ESC)
    # pernas por cima: as de longe primeiro (quase-preto do contorno), as de perto em marrom com
    # a pata escura
    for j, (hx, perto) in sorted(enumerate(((5, False), (3, True), (11, False), (9, True))),
                                 key=lambda t: t[1][1]):
        f = 2 * math.pi * i / 7.0 + j * 1.9
        comp = 3 if math.sin(f) > 0.2 else 2           # perna esticada (3) ou dobrada (2)
        dx = int(round(math.cos(f)))
        for s_ in range(comp):
            y = 10 + oy - s_
            x = hx + (dx if s_ == comp - 1 else 0)
            pata = s_ == comp - 1
            cor = ESC if (pata or not perto) else MARROM
            cv.set(x, y, cor)
            cv.set(x + 1, y, cor)
    return cv


def raposa_derrota(i):
    """Pisao: achata (2 quadros), quica no ar encolhendo as pernas, gira de lado (perfil fino,
    depois meio virada mostrando a barriga), cai de barriga para cima, esperneia e some."""
    cores = (ESC, MARROM)
    if i <= 2:                      # achata e volta
        sy = (0.62, 0.46, 0.8)[i]
        cv = escala_y(raposa_trote(3, olho="x"), sy, 16.5, cores, ESC)
    elif i <= 4:                    # quica: no ar (sobe 1 px e encolhe as pernas ate 2 px)
        pern = [(6, -1.5 - 0.3 * i, True), (14, -1.6 + 0.2 * i, True), (10, -1.4, False),
                (18, -1.7 + 0.3 * i, False)]
        cv = desloca(raposa_trote(3 + i, pernas=pern, olho="x"), 0, -1)
    elif i == 5:                    # girando: de lado, achatada pelo giro, ainda no ar
        cv = desloca(escala_y(raposa_trote(9, olho="x"), 0.5, 16.5, cores, ESC), 0, -2)
    elif i == 6:                    # perfil fino (de quina)
        cv = desloca(escala_y(raposa_costas(2), 0.34, 16.5, cores, ESC), 0, -1)
    elif i == 7:                    # meio virada: aparece a barriga
        cv = escala_y(raposa_costas(4), 0.68, 16.5, cores, ESC)
    elif i == 8:                    # cai de costas e amassa um pouco
        cv = escala_y(raposa_costas(5), 0.86, 16.5, cores, ESC)
    else:                           # esperneia; a cauda abana e o corpo treme 1 px
        cv = raposa_costas(i, oy=-1 if i in (10, 13) else 0, rabo=(0, -1, 0, 1)[i % 4])
    if i >= 11:
        cv = dissolve(cv, (i - 10) / 6.0, i)
    return cv


# ------------------------------------------------------------------ jacare
J_W, J_H = 32, 14
J_PERNAS = ((8, "perna"), (12, "perna_longe"), (16, "perna"), (20, "perna_longe"))
J_ABRE_MAX = 5


def jacare_q(fase=0.0, nivel=0.0, pisca=0, cauda_ergue=0.0, pernas=None, olho="normal"):
    """Jacare 32x14 de lado (mesma silhueta e pivo do jacare de antes): cauda em onda que
    corre da base para a ponta, quatro pernas remando, maxila que sobe 'nivel' px na ponta."""
    d = Desenho(J_W, J_H)
    tops = {}
    for x in range(0, 10):
        alt = 3 if x < 3 else (4 if x < 6 else 5)
        onda = math.sin(fase - x * 0.62) * (1.25 - x * 0.1)
        off = int(round(onda - cauda_ergue * (10 - x) / 10.0 * 2.0))
        top = 10 - alt + off
        tops[x] = top
        d.rect(x, top, 1, alt, J_COR, "corpo")
    d.rect(9, 5, 13, 5, J_COR, "corpo")
    for x in (10, 14, 18):
        d.rect(x, 4, 2, 1, J_COR, "corpo")
    d.rect(5, tops[5] - 1, 2, 1, J_COR, "corpo")
    d.rect(20, 8, 11, 2, J_COR, "corpo")

    def sobe(x):
        return int(round(nivel * (min(x, 29) - 21) / 8.0)) if x > 21 else 0
    aberta = sobe(29) > 0
    for x in range(20, 32 if not aberta else 31):
        top = (5 if (x <= 28 or aberta) else 6) - sobe(x)
        fundo = 8 - sobe(x)
        d.rect(x, top, 1, fundo - top, J_COR, "maxila")
        if sobe(x):
            d.rect(x, 7, 1, 1, J_COR, "corpo")
            if fundo < 7 and x <= 30:
                d.rect(x, fundo, 1, 7 - fundo, VERMELHO, "boca")
    ex, ey = 21, 2 - sobe(23)
    d.rect(ex, ey, 5, 4, J_COR, "maxila")
    d.apaga([(ex, ey), (ex + 4, ey)])
    d.rect(9, 8, 21, 1, CREME, None, so=["corpo"])
    ps = pernas if pernas is not None else [0, 0, 0, 0]
    for (x, parte), lev in zip(J_PERNAS, ps):
        # lev: 0 = pe embaixo, 1 = remando (sobe 1), -1 = esticada para tras (pe 1 px atras)
        h = 3 if lev == 1 else 4
        xx = x - 1 if lev == -1 else (x + 1 if lev == 2 else x)
        d.rect(x, 9, 3, 2, J_COR if parte == "perna" else J_LONGE, parte)
        d.rect(xx, 11, 3, h - 2, J_COR if parte == "perna" else J_LONGE, parte)
    d.contorno({"corpo": J_ESC, "maxila": J_ESC, "perna": J_ESC, "perna_longe": J_ESC, "boca": J_ESC},
               juntas=[("maxila", "corpo"), ("perna", "corpo"), ("perna_longe", "corpo"),
                       ("maxila", "boca"), ("corpo", "boca")])
    cv = d.cv
    part = cv.part
    if aberta:
        for x in range(20, 31):
            if sobe(x):
                cv.px[7][x] = J_ESC
                if x < 30:
                    cv.px[8][x] = CREME
    for x in range(1, 30):
        for y in range(1, J_H - 1):
            if cv.px[y][x] == J_ESC and part[y][x] in ("corpo", "maxila"):
                if cv.px[y + 1][x] == J_COR and cv.px[y - 1][x] is None:
                    cv.px[y + 1][x] = J_LUZ
                break
    # olho: amarelo em L com a pupila; pisca (1 = meio, 2 = fechado); x = derrotado
    if olho == "x":
        for (a, b) in ((1, 1), (3, 1), (2, 2), (1, 3), (3, 3)):
            cv.px[ey + b - 1 + 1][ex + a] = PRETO if (a + b) % 2 == 0 else cv.px[ey + b][ex + a]
        cv.px[ey + 1][ex + 1] = PRETO
        cv.px[ey + 1][ex + 3] = PRETO
        cv.px[ey + 2][ex + 2] = PRETO
        cv.px[ey + 2][ex + 1] = J_COR
        cv.px[ey + 2][ex + 3] = J_COR
    elif pisca == 2:
        for a in (1, 2, 3):
            cv.px[ey + 1][ex + a] = J_LUZ
            cv.px[ey + 2][ex + a] = J_ESC
    elif pisca == 1:
        cv.px[ey + 1][ex + 1] = J_ESC
        cv.px[ey + 1][ex + 2] = J_ESC
        cv.px[ey + 2][ex + 1] = AMARELO
        cv.px[ey + 2][ex + 2] = PRETO
        cv.px[ey + 1][ex + 3] = J_LUZ
        cv.px[ey + 2][ex + 3] = J_COR
    else:
        cv.px[ey + 1][ex + 1] = AMARELO
        cv.px[ey + 1][ex + 2] = AMARELO
        cv.px[ey + 2][ex + 1] = AMARELO
        cv.px[ey + 2][ex + 2] = PRETO
        cv.px[ey + 1][ex + 3] = J_LUZ
        cv.px[ey + 2][ex + 3] = J_COR
    dentes = []

    def poe(x, y):
        if any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in dentes):
            return
        cv.px[y][x] = BRANCO
        dentes.append((x, y))
    if not aberta:
        for tx in (23, 26):
            for y in range(J_H - 1, 0, -1):
                if part[y][tx] == "maxila":
                    poe(tx, y)
                    break
    else:
        for tx in (26, 29):
            if sobe(tx) - 1 >= 2:
                poe(tx, 8 - sobe(tx))
        for tx in (28, 25):
            if sobe(tx) >= 4:
                poe(tx, 6)
    return cv


def _remada(fase):
    """Pernas em fase oposta (diagonais juntas), 4 estados cada: embaixo, para tras, remando
    (no alto), voltando para a frente."""
    out = []
    for j, off in enumerate((0.0, math.pi, math.pi, 0.0)):
        f = (fase + off + j * 0.4) % (2 * math.pi)
        out.append((0, -1, 1, 2)[int(f / (math.pi / 2)) % 4])
    return out


def jacare_nado(i):
    fase = 2 * math.pi * i / 16.0
    return jacare_q(fase=fase, pernas=_remada(fase), pisca={9: 1, 10: 2, 11: 1}.get(i, 0))


def jacare_mordida(i):
    """i = 0..15 pela abertura da boca (o jogo escolhe por _mouth): a maxila abre de pouco em
    pouco, a cauda vai se erguendo de raiva e as pernas firmam."""
    k = i / 15.0
    return jacare_q(fase=1.2 + 0.5 * i, nivel=J_ABRE_MAX * k, cauda_ergue=0.6 * k,
                    pernas=_remada(0.9 * i), pisca=1 if i >= 13 else 0)


def jacare_derrota(i):
    """Leva o pisao (olhos em X, boca aberta), rola de barriga para cima, esperneia e afunda."""
    abre = (3, 4, 4, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1)[i]
    pern = [(2, 0, -1, 1), (1, 2, 0, -1), (-1, 1, 2, 0), (0, -1, 1, 2)][i % 4]
    base = jacare_q(fase=i * 0.9, nivel=abre, olho="x", pernas=list(pern), cauda_ergue=0.5 if i < 2 else 0.0)
    seq = [1.0, 1.0, 0.82, 0.5, 0.18, -0.42, -0.78, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0]
    cv = base if seq[i] == 1.0 else escala_y(base, seq[i], 7.5, (J_ESC,), J_ESC)
    if seq[i] < 0:  # de barriga para cima: a luz das costas (agora embaixo) volta ao verde
        for y in range(cv.h):
            cv.px[y] = [J_COR if c == J_LUZ else c for c in cv.px[y]]
    afunda = (0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 4, 6, 8, 10, 12)[i]
    if i == 1:
        cv = desloca(cv, 0, -1)
    cv = desloca(cv, 0, afunda)
    if i >= 13:
        cv = dissolve(cv, (i - 12) / 5.0, i)
    return cv


# ------------------------------------------------------------------ tontura
def tontura(i):
    """3 estrelinhas amarelas girando numa elipse em volta de (6,6); a da frente maior."""
    cv = Canvas(12, 12)
    estrelas = []
    for j in range(3):
        a = 2 * math.pi * (i / 16.0 + j / 3.0)
        x = 5.5 + math.cos(a) * 3.6
        y = 5.5 + math.sin(a) * 1.6
        estrelas.append((math.sin(a), x, y))
    for frente, x, y in sorted(estrelas):
        cx, cy = int(round(x)), int(round(y))
        if frente > 0.35:      # na frente: cruz de 5 px com miolo branco
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                cv.set(cx + dx, cy + dy, AMARELO)
            cv.set(cx, cy, BRANCO)
        elif frente > -0.5:    # no meio: 2 px
            cv.set(cx, cy, AMARELO)
            cv.set(cx + (1 if (i + j) % 2 else 0), cy + (0 if (i + j) % 2 else 1), AMARELO)
        else:                  # atras: 1 px
            cv.set(cx, cy, OURO)
    contorna(cv, ESC)
    return cv


# ------------------------------------------------------------------ montagem
# Aves: tudo e desenhado num quadro GRANDE (sem cortar nada, nem o contorno que cresce 1 px para
# fora) e depois recortado numa janela comum com MARGEM px vazios em volta da uniao de todos os
# quadros. Cada grupo de pivo (corpo; bico no chao; bico na parede) e centralizado na janela.
GRANDE = 80
MARGEM = 1


def _esp_grande(esp):
    e = dict(esp)
    e["W"] = e["H"] = GRANDE
    e["piv"] = (GRANDE // 2, GRANDE // 2)
    return e


def _caixa(quadros):
    xs, ys = [], []
    for q in quadros:
        for y in range(q.h):
            for x in range(q.w):
                if q.px[y][x] is not None:
                    xs.append(x)
                    ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def monta_ave(grupos):
    """grupos: lista de (nome_do_pivo, quadros no quadro grande, ancora no quadro grande).
    Devolve (quadros recortados na ordem, (W, H), {nome_do_pivo: pivo no quadro final})."""
    caixas = []
    for nome, qs, anc in grupos:
        x0, y0, x1, y1 = _caixa(qs)
        caixas.append((x0 - anc[0], y0 - anc[1], x1 - x0 + 1, y1 - y0 + 1))
    W = max(c[2] for c in caixas) + 2 * MARGEM
    H = max(c[3] for c in caixas) + 2 * MARGEM
    out, pivos = [], {}
    for (nome, qs, anc), (rx, ry, bw, bh) in zip(grupos, caixas):
        # ancora final: a caixa do grupo centralizada na janela
        ax = MARGEM + (W - 2 * MARGEM - bw) // 2 - rx
        ay = MARGEM + (H - 2 * MARGEM - bh) // 2 - ry
        pivos[nome] = (ax, ay)
        for q in qs:
            cv = Canvas(W, H)
            for y in range(H):
                for x in range(W):
                    sx, sy = x - ax + anc[0], y - ay + anc[1]
                    if 0 <= sx < q.w and 0 <= sy < q.h:
                        cv.px[y][x] = q.px[sy][sx]
            out.append(cv)
    return out, (W, H), pivos


def gaviaozinho_tira():
    e = _esp_grande(ESP_GAV)
    qs = ([gav_voo(i, e) for i in range(16)] + [gav_rasante(i, e) for i in range(16)]
          + [gav_grito(i, e) for i in range(16)] + [ave_derrota(i, e) for i in range(16)])
    return monta_ave([("PIVO", qs, e["piv"])])


def aguia_tira():
    """Ordem final: voo 0-15, mergulho 16-31, presa 32-47, grito 48-63, parede 64-79,
    derrota 80-95 (corpo = voo/mergulho/grito/derrota, mesmo PIVO)."""
    e = _esp_grande(ESP_AGU)
    voo = [agu_voo(i, e) for i in range(16)]
    merg = [agu_mergulho(i, e) for i in range(16)]
    grito = [gav_grito(i, e) for i in range(16)]
    derr = [ave_derrota(i, e) for i in range(16)]
    alvo = (GRANDE // 2, GRANDE // 2)
    presa = [agu_presa(i, e, alvo) for i in range(16)]
    parede = [agu_parede(i, e, alvo) for i in range(16)]
    qs, tam, pivos = monta_ave([("PIVO", voo + merg + grito + derr, e["piv"]),
                                ("PIVO_PRESA", presa, alvo), ("PIVO_PAREDE", parede, alvo)])
    corpo, presa_f, parede_f = qs[:64], qs[64:80], qs[80:96]
    ordem = corpo[0:16] + corpo[16:32] + presa_f + corpo[32:48] + parede_f + corpo[48:64]
    return ordem, tam, pivos


def pecas():
    gav, gtam, gpiv = gaviaozinho_tira()
    agu, atam, apiv = aguia_tira()
    print("  gaviaozinho: quadro %dx%d, %s" % (gtam + (gpiv,)))
    print("  aguia:       quadro %dx%d, %s" % (atam + (apiv,)))
    return {
        "raposa": [raposa_trote(i) for i in range(16)] + [raposa_derrota(i) for i in range(16)],
        "jacare": ([jacare_nado(i) for i in range(16)] + [jacare_mordida(i) for i in range(16)]
                   + [jacare_derrota(i) for i in range(16)]),
        "gaviaozinho": gav,
        "aguia": agu,
        "tontura": [tontura(i) for i in range(16)],
    }


# Cores que podem encostar na borda do quadro (contorno das familias e o quase-preto do nariz).
BORDA_OK = {ESC, J_ESC, PRETO}
# Aves: a borda tem de ficar VAZIA (ha margem); jacare derrota: afunda saindo por baixo (o jogo
# recorta acima da agua), entao a linha de baixo dele nao conta.
BORDA_VAZIA = {"gaviaozinho", "aguia"}


def confere_borda(nome, quadros):
    """Falha se algum pixel que nao e contorno encosta na borda do quadro (desenho cortado)."""
    ruins = []
    for i, q in enumerate(quadros):
        borda = set()
        for x in range(q.w):
            borda.add((x, 0))
            if not (nome == "jacare" and i >= 32):
                borda.add((x, q.h - 1))
        for y in range(q.h):
            borda.add((0, y))
            borda.add((q.w - 1, y))
        for x, y in borda:
            c = q.px[y][x]
            if c is None:
                continue
            if nome in BORDA_VAZIA or c not in BORDA_OK:
                ruins.append(i)
                break
    print("  %-12s borda %s" % (nome, "ok" if not ruins else "CORTADO nos quadros %s <<<" % ruins))
    return not ruins


BLOCOS = {
    "raposa": [(0, "trote"), (16, "derrota")],
    "jacare": [(0, "nado"), (16, "mordida"), (32, "derrota")],
    "gaviaozinho": [(0, "voo"), (16, "rasante"), (32, "grito"), (48, "derrota")],
    "aguia": [(0, "voo"), (16, "mergulho"), (32, "presa"), (48, "grito"), (64, "presa_parede"),
              (80, "derrota")],
    "tontura": [(0, "giro")],
}


def tira(quadros):
    w, h = quadros[0].w, quadros[0].h
    cv = Canvas(w * len(quadros), h)
    for i, q in enumerate(quadros):
        cv.blit(q, i * w, 0)
    return cv


def salva_png(cv, path):
    from PIL import Image
    img = Image.new("RGBA", (cv.w, cv.h), (0, 0, 0, 0))
    px = img.load()
    for y in range(cv.h):
        for x in range(cv.w):
            c = cv.px[y][x]
            if c is not None:
                px[x, y] = (c[0], c[1], c[2], 255)
    img.save(path)


def previa(p):
    """Folha com cada bloco numa linha (16 quadros), ampliada 4x, fundo do ceu."""
    S, M = 4, 3
    CEU = hexc("76c2f6")
    linhas = []
    for nome, blocos in BLOCOS.items():
        for ini, _ in blocos:
            linhas.append(p[nome][ini:ini + 16])
    W = max(sum(q.w + M for q in ln) for ln in linhas) + M
    H = sum(ln[0].h + M for ln in linhas) + M
    cv = Canvas(W, H)
    for y in range(H):
        for x in range(W):
            cv.px[y][x] = CEU if (y // 4) % 2 else hexc("8bd0f8")
    y = M
    for ln in linhas:
        x = M
        for q in ln:
            cv.blit(q, x, y)
            x += q.w + M
        y += ln[0].h + M
    big = Canvas(W * S, H * S)
    big.blit(cv, 0, 0, S)
    salva_png(big, os.path.join(OUT, "revisao_02.png"))
    bg = (118, 194, 246)
    for nome, blocos in BLOCOS.items():
        for ini, rot in blocos:
            save_gif(os.path.join(OUT, "revisao_02_%s_%s.gif" % (nome, rot)), p[nome][ini:ini + 16],
                     delay_cs=6, scale=6, bg=bg)


def main():
    p = pecas()
    ok = True
    for nome, blocos in BLOCOS.items():
        ok &= confere(nome, p[nome], blocos)
        ok &= confere_borda(nome, p[nome])
    previa(p)
    if "--salvar" in sys.argv and ok:
        for nome, quadros in p.items():
            salva_png(tira(quadros), os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/:", ", ".join(sorted(p)))
    print("ok" if ok else "ATENCAO: bloco com quadro repetido ou desenho cortado na borda")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
