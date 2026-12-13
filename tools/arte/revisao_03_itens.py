"""Revisao de arte, lote 3: itens e coletaveis (1:1, Endesga 32, contorno da familia).

Pecas (todas desenhadas pixel a pixel em 1:1; 1 px do arquivo = 1 px do jogo):
  chave          256x16  16 quadros: chave comum de prata em pe girando no eixo vertical (frente,
                         perfil fino, verso; a espessura aparece do lado que gira para longe) e
                         cintilar nos quadros 1-2. Quadro 0 = pose de frente do HUD.
  chave_dourada  256x16  16 quadros: a chave do Rei (cabeca com rubi) no mesmo giro, 16 poses
                         unicas, rubi pulsando, brilho nos quadros 1-2. Quadro 0 = pose do HUD.
  vida           256x16  16 quadros: coracao de vida extra, batida dupla (cresce 1 px por vez) e
                         pausa com um reflexo passando. Laco.
  flor           256x16  16 quadros: rosa plantada (base do caule fixa em y=15), cabeca e folhas
                         balancando com fases proprias e uma estrelinha girando em volta.
  brilho         256x16  16 quadros (sem laco): ponto que abre em cruz, vira anel e solta faiscas
                         que caem e somem. Sem contorno (efeito).
  brilho_mini    128x8   16 fases da estrelinha de item: ponto, cruz, xis, cruz, ponto, some.
  coracao_hud    256x48  3 linhas de 16 quadros: 0 ganhar (enche de baixo para cima), 1 perder
                         (racha, as metades caem, fica o vazio), 2 pulsar (ultima vida, laco).
                         Comeca/termina nos desenhos do coracao.png (cheio = quadro 0, vazio = 1).
  estrela_ganha  256x16  16 quadros (sem laco): estrela vazia enchendo, flash, faiscas e assenta
                         no desenho de estrela.png quadro 0.
  estrela        32x16   cheia e vazia, agora com contorno 3e2731 nas duas.
  feno           16x16   o mesmo fardo, contorno externo 3e2731 (como a caixa); 733e39 so dentro.

Uso: python tools/arte/revisao_03_itens.py [--salvar]
  previa em tools/arte/saida/revisao_03.png e GIFs revisao_03_<peca>.gif; --salvar grava os PNG
  1:1 em assets/sprites/arte/ com PIL (sem passar pelo reduz2 do pixelkit)."""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from torre_rei import (c, PAL, vazio, pinta, borda_fora, relevo, mapa, tira_img, canvas,  # noqa: E402
                       CHAVE as CHAVE_REI, RUBI)

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
N = 16

# ---------------------------------------------------------------- cores (Endesga 32)
CONT = c(CONTORNO)              # 3e2731: itens e objetos
CONT_F = c(CONTORNO_FOLHA)      # 193c3e: caule e folhas
BRANCO = c("ffffff")
AMAR, AMAR_S, LARANJA = c("fee761"), c("feae34"), c("f77622")
PRATA = (c("c0cbdc"), c("8b9bb4"), c("5a6988"))          # luz, meio, sombra
PRATA_C = (c("8b9bb4"), c("8b9bb4"), c("5a6988"))        # o verso (sem a luz forte)
OURO = (c("fee761"), c("feae34"), c("f77622"))
OURO_C = (c("feae34"), c("f77622"), c("be4a2f"))
VERM_L, VERM, VERM_S, VERM_V = c("f6757a"), c("e43b44"), c("a22633"), c("ff0044")
VERDE_L, VERDE, VERDE_E = c("63c74d"), c("3e8948"), c("265c42")
CINZA_L, CINZA, CINZA_S = c("c0cbdc"), c("8b9bb4"), c("5a6988")
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def copia(qd):
    return [row[:] for row in qd]


def lado(qd):
    return len(qd[0]), len(qd)


def contorno(qd, cor, sem_baixo=False):
    """Anel de 1 px (4 vizinhos) em volta de tudo que esta pintado."""
    w, h = lado(qd)
    cheio = {(x, y) for y in range(h) for x in range(w) if qd[y][x] is not None}
    pinta(qd, [p for p in borda_fora(cheio, sem_baixo) if 0 <= p[0] < w and 0 <= p[1] < h], cor)


def cruz(qd, x, y, braco, miolo=BRANCO, cor=AMAR, ponta=None, so_vazio=False):
    """Estrelinha em cruz: miolo, bracos de 'braco' px (o ultimo na cor 'ponta')."""
    w, h = lado(qd)

    def put(px, py, cc):
        if 0 <= px < w and 0 <= py < h and (not so_vazio or qd[py][px] is None):
            qd[py][px] = cc
    put(x, y, miolo)
    for i in range(1, braco + 1):
        cc = ponta if (ponta is not None and i == braco and braco > 1) else cor
        for dx, dy in V4:
            put(x + dx * i, y + dy * i, cc)


def distintos(nome, qs):
    vistos = {}
    for i, q in enumerate(qs):
        k = tuple(tuple(r) for r in q)
        vistos.setdefault(k, []).append(i)
    rep = [v for v in vistos.values() if len(v) > 1]
    if rep:
        print("AVISO %s: quadros repetidos %s" % (nome, rep))
    return len(vistos)


# ================================================================= giro das chaves
CHAVE_COMUM = [          # 12 de largura (eixo no meio, u = 6), 14 de altura
    "...KKKKKK...",
    "..KKKKKKKK..",
    ".KKKK..KKKK.",
    ".KKK....KKK.",
    ".KKK....KKK.",
    ".KKKK..KKKK.",
    "..KKKKKKKK..",
    "...KKKKKK...",
    ".....KK.....",
    "....KKKK....",
    ".....KK.....",
    ".....KKKKK..",
    ".....KKK....",
    ".....KKKKK..",
]


def giro(linhas, f, frente, costas, detalhe=None, brilho_q=(), estrela_q=None):
    """Uma chave chata girando no eixo vertical, quadro f de 16 (angulo 360*f/16).
    De frente (cos > 0) o mapa aparece direito; de costas, espelhado e no tom 'costas'. A
    espessura (1 px) aparece do lado que esta indo para longe, entao f e 16-f nao sao iguais
    (a borda fica de lados opostos). Perto de 90 graus vira um perfil de 2 px."""
    base = mapa(linhas, 0, 0)
    mw = len(linhas[0])
    u0 = mw / 2.0
    ang = 2 * math.pi * f / N
    co, si = math.cos(ang), math.sin(ang)
    qd = vazio(16, 16)
    cel = {}
    borda = {}
    if abs(co) < 0.2:                           # perfil: a chapa de lado
        ys = sorted({y for (_, y) in base})
        claro, escuro = (frente[0], frente[1]) if si > 0 else (frente[1], frente[2])
        for y in ys:
            cel[(7, y + 1)] = "K"
            borda[(8, y + 1)] = escuro
            qd[y + 1][7] = claro
        for y in ys:
            qd[y + 1][8] = escuro
        tudo = set(cel) | set(borda)
        pinta(qd, [p for p in borda_fora(tudo)], CONT)
        for (x, y) in cel:
            qd[y][x] = claro
        for (x, y), cc in borda.items():
            qd[y][x] = cc
        qd[ys[0] + 1][7] = frente[0]
    else:
        for sx in range(16):
            u = u0 + (sx + 0.5 - 8.0) / co
            ui = int(math.floor(u))
            if not 0 <= ui < mw:
                continue
            for y in range(len(linhas)):
                ch = base.get((ui, y))
                if ch is not None:
                    cel[(sx, y + 1)] = ch
        dx = 0
        if abs(si) > 0.3:
            dx = (-1 if si > 0 else 1) if co > 0 else (1 if si > 0 else -1)
            for (x, y) in list(cel):
                n = (x + dx, y)
                if n not in cel and 0 <= n[0] < 16:
                    borda[n] = 1
        tudo = set(cel) | set(borda)
        pinta(qd, borda_fora(tudo), CONT)
        rampa = frente if co > 0 else costas
        if abs(co) < 0.6:                      # meio de lado: a face fica um tom abaixo
            rampa = (rampa[1], rampa[1], rampa[2])
        relevo(qd, set(cel), rampa, todo=tudo)
        for (x, y) in borda:                   # a espessura: clara a esquerda, escura a direita
            qd[y][x] = rampa[1] if dx < 0 else rampa[2]
        if detalhe:
            detalhe(qd, cel, co, f)
        if co > 0.85:                          # ponto de luz no alto/esquerda da argola
            topo = min(y for (_, y) in cel)
            xs = sorted(x for (x, y) in cel if y == topo + 1)
            if xs:
                qd[topo + 1][xs[0] + 1] = BRANCO
    face = set(cel)
    if f in brilho_q:                          # faixa de brilho diagonal passando pela face
        pos = {brilho_q[0]: 9, brilho_q[-1]: 15}[f] if len(brilho_q) > 1 else 12
        for (x, y) in face:
            if pos <= x + y <= pos + 1:
                qd[y][x] = BRANCO
    if estrela_q is not None and f == estrela_q[0]:
        cruz(qd, estrela_q[1], estrela_q[2], 1, BRANCO, AMAR)
    return qd


def chave():
    return [giro(CHAVE_COMUM, f, PRATA, PRATA_C, brilho_q=(1, 2), estrela_q=(2, 4, 3))
            for f in range(N)]


def _rubi(qd, cel, co, f):
    """Rubi da chave do Rei: so na frente, pulsando em 3 niveis com o seno do giro."""
    nivel = 1 + round(1.2 * math.sin(2 * math.pi * f / N))
    for (x, y), ch in cel.items():
        if ch in "RES":
            if co > 0:
                i = {"E": 2, "R": 1, "S": 0}[ch] + nivel - 1
                qd[y][x] = RUBI[max(0, min(3, i))]
            else:
                qd[y][x] = OURO_C[1]


def chave_dourada():
    return [giro(CHAVE_REI, f, OURO, OURO_C, detalhe=_rubi, brilho_q=(1, 2), estrela_q=(1, 3, 2))
            for f in range(N)]


# ================================================================= coracoes
def coracao_mask(W, H):
    """Silhueta (com o anel do contorno) de um coracao de W x H px: dois lobos redondos e a
    ponta embaixo. Devolve (miolo, contorno) como conjuntos de (x, y) dentro de W x H."""
    w, h = W - 2, H - 2
    r = w / 4.0
    miolo = set()
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            dentro = False
            for cx in (w / 4.0, 3 * w / 4.0):
                if (px - cx) ** 2 + (py - r) ** 2 <= (r + 0.25) ** 2:
                    dentro = True
            if py >= r:
                meia = (w / 2.0) * (1 - (py - r) / (h - r + 0.1))
                if abs(px - w / 2.0) <= meia + 0.3:
                    dentro = True
            if py < r - 0.4 and abs(px - w / 2.0) < 1.0:
                dentro = False                  # o vao entre os lobos
            if dentro:
                miolo.add((x + 1, y + 1))
    anel = borda_fora(miolo)
    return miolo, anel


def coracao_pinta(W, H, ox, oy, variante=0, cores=(VERM_L, VERM, VERM_S), reflexo=None):
    """Coracao W x H com o canto em (ox, oy) num quadro 16x16: luz no lobo esquerdo,
    sombra na beirada de baixo/direita, contorno 3e2731. variante muda o brilho de cima."""
    qd = vazio(16, 16)
    miolo, anel = coracao_mask(W, H)
    L, M, S = cores
    for (x, y) in anel:
        if 0 <= x + ox < 16 and 0 <= y + oy < 16:
            qd[y + oy][x + ox] = CONT
    for (x, y) in miolo:
        cor = M
        if (x + 1, y) not in miolo or ((x, y + 1) not in miolo and x >= W // 2 - 1):
            cor = S
        qd[y + oy][x + ox] = cor
    # brilho no lobo esquerdo (a cor clara) e 1 px branco no alto/esquerda
    lx, ly = 2 + ox, 2 + oy
    blocos = {0: [(0, 0), (1, 0), (0, 1), (1, 1)], 1: [(0, 0), (1, 0), (2, 0), (0, 1)],
              2: [(0, 0), (0, 1), (1, 0)], 3: [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)]}[variante]
    for (dx, dy) in blocos:
        p = (lx + dx - ox, ly + dy - oy)
        if p in miolo:
            qd[ly + dy][lx + dx] = L
    if variante in (0, 3) and (2, 2) in miolo:
        qd[ly][lx] = BRANCO
    if reflexo is not None:                     # faixa de reflexo diagonal (x + y = k)
        for (x, y) in miolo:
            if reflexo <= x + y <= reflexo + 1 and qd[y + oy][x + ox] != S:
                qd[y + oy][x + ox] = VERM_L if (x + y) == reflexo + 1 else BRANCO
    return qd


def _coracao_centro(W, H, **kw):
    return coracao_pinta(W, H, (16 - W) // 2, (16 - H) // 2 + 1, **kw)


def vida():
    """Batida dupla (11 -> 14 px e 11 -> 13 px, 1 px por quadro) e 8 quadros de pausa com um
    reflexo descendo pelo coracao. As alturas acompanham a largura (a subida estica 1 px)."""
    seq = [  # (largura, altura, variante do brilho)
        (11, 10, 0), (12, 11, 1), (13, 12, 1), (14, 12, 3), (13, 11, 0), (12, 10, 2),
        (13, 12, 3), (12, 11, 0)]
    qs = [_coracao_centro(W, H, variante=v) for (W, H, v) in seq]
    for i in range(8):                          # pausa: reflexo atravessando de cima/esq.
        qs.append(_coracao_centro(11, 10, variante=2 if i < 4 else 0, reflexo=(3, 4, 6, 7, 8, 10, 11, 12)[i]))
    return qs


def _png_quadros(nome, fw=16):
    im = Image.open(os.path.join(ARTE, nome + ".png")).convert("RGBA")
    out = []
    for q in range(im.width // fw):
        qd = vazio(fw, im.height)
        for y in range(im.height):
            for x in range(fw):
                p = im.getpixel((q * fw + x, y))
                if p[3]:
                    qd[y][x] = p
        out.append(qd)
    return out


def _coracao_base():
    """O coracao do HUD (coracao.png: 0 cheio, 1 vazio), o estado parado."""
    cheio, oco = _png_quadros("coracao")[:2]
    miolo = {(x, y) for y in range(16) for x in range(16) if cheio[y][x] not in (None, CONT)}
    return cheio, oco, miolo


def coracao_ganhar():
    cheio, oco, miolo = _coracao_base()
    ys = sorted({y for (_, y) in miolo})
    y0, y1 = ys[0], ys[-1]
    qs = [copia(oco)]
    for i in range(1, 12):                     # 11 niveis, de baixo para cima
        nivel = y1 + 1 - round(i * (y1 - y0 + 1) / 11.0)
        qd = copia(oco)
        for (x, y) in miolo:
            if y >= nivel:
                qd[y][x] = cheio[y][x]
        if True:                               # superficie com onda andando
            for (x, y) in miolo:
                if y == nivel:
                    qd[y][x] = VERM_L if (x + i) % 4 else BRANCO
        qs.append(qd)
    qd = copia(cheio)                          # flash
    for (x, y) in miolo:
        qd[y][x] = BRANCO if (x + y) % 5 else VERM_L
    qs.append(qd)
    qd = copia(cheio)                          # flash apagando de fora para dentro
    for (x, y) in miolo:
        if all((x + dx, y + dy) in miolo for dx, dy in V4):
            qd[y][x] = VERM_L
    qs.append(qd)
    qd = copia(cheio)                          # faisca no vao de cima
    cruz(qd, 7, 1, 1, BRANCO, AMAR, so_vazio=True)
    cruz(qd, 2, 1, 0, BRANCO, so_vazio=True)
    qs.append(qd)
    qs.append(copia(cheio))
    return qs


# rachadura em zigue-zague (x da coluna onde a metade direita comeca, por linha)
def _racha_x(y):
    return 8 if y % 4 in (0, 1) else 7


def coracao_perder():
    cheio, oco, miolo = _coracao_base()
    ys = sorted({y for (_, y) in miolo})
    y0, y1 = ys[0], ys[-1]
    qs = []
    qd = copia(cheio)                          # pancada: miolo branco
    for (x, y) in miolo:
        qd[y][x] = BRANCO if (x, y + 1) in miolo else VERM_L
    qs.append(qd)
    for fim in (y0 + 3, y0 + 7, y1):          # a rachadura descendo
        qd = copia(cheio)
        for y in range(y0 - 1, fim + 1):
            x = _racha_x(y)
            if qd[y][x] is not None:
                qd[y][x] = CONT
        qs.append(qd)
    # as duas metades (cada uma com contorno no corte) se afastam 1-2 px e caem pelo fundo
    esq, dir_ = {}, {}
    for y in range(16):
        for x in range(16):
            p = cheio[y][x]
            if p is None:
                continue
            (esq if x < _racha_x(y) else dir_)[(x, y)] = p
    for k, (sx, sy) in enumerate(((1, 0), (1, 1), (1, 2), (2, 4), (2, 6), (2, 8), (2, 10), (2, 12))):
        qd = copia(oco)
        for metade, s in ((esq, -1), (dir_, 1)):
            pts = {}
            for (x, y), p in metade.items():
                pts[(x + s * sx, y + sy)] = p
            corte = borda_fora(set(pts))
            for (x, y) in corte:
                if 0 <= x < 16 and 0 <= y < 16 and (x, y) not in pts and \
                        any((x + dx, y) in pts for dx in (-1, 1)):
                    qd[y][x] = CONT
            for (x, y), p in pts.items():
                if 0 <= x < 16 and 0 <= y < 16:
                    qd[y][x] = p
        qs.append(qd)
    for migalhas in (((3, 13), (12, 14), (6, 15)), ((4, 15), (11, 15)), ((9, 15),)):
        qd = copia(oco)
        for (x, y) in migalhas:
            qd[y][x] = VERM_S
        qs.append(qd)
    qs.append(copia(oco))
    return qs


def coracao_pulsar():
    """Ultima vida: batida dupla (encolhe 1 px por quadro ate 12 px e volta) com o miolo
    acendendo, e a pausa com um reflexo descendo. Comeca e termina no coracao cheio."""
    cheio, oco, miolo = _coracao_base()
    qs = [copia(cheio)]
    acende = (VERM_L, VERM_V, VERM)
    for (W, H, var, cores) in ((14, 12, 0, None), (12, 11, 2, acende), (14, 13, 1, acende)):
        qs.append(coracao_pinta(W, H, (16 - W) // 2, 15 - H - (1 if W < 14 else 0) + 1,
                                variante=var, cores=cores or (VERM_L, VERM, VERM_S)))
    qd = copia(cheio)                          # volta cheio, ainda aceso
    for (x, y) in miolo:
        if qd[y][x] == VERM:
            qd[y][x] = VERM_V
    qs.append(qd)
    for (W, H, var, cores) in ((14, 12, 3, acende), (13, 11, 1, acende)):
        qs.append(coracao_pinta(W, H, (16 - W) // 2, 15 - H, variante=var, cores=cores))
    qd = copia(cheio)                          # assentando: so a borda de cima ainda acesa
    for (x, y) in miolo:
        if qd[y][x] == VERM and (x, y - 1) not in miolo:
            qd[y][x] = VERM_L
    qs.append(qd)
    for i in range(8):                         # pausa: reflexo atravessando
        qd = copia(cheio)
        k = 5 + i * 2
        for (x, y) in miolo:
            if k <= x + y <= k + 1 and qd[y][x] == VERM:
                qd[y][x] = VERM_L if x + y == k + 1 else BRANCO
        qs.append(qd)
    return qs


# ================================================================= flor
CABECA = [".LLR.",       # botao de rosa 5x4 (o contorno 3e2731 entra em volta)
          "LRRRS",
          "RRSSS",
          ".SSS."]


def flor():
    """Rosa plantada: a base do caule fica em (7, 15) em todos os quadros. A cabeca balanca
    (x de -1 a +1 e sobe 1 px nos extremos), o caule curva junto, as duas folhas abanam com
    fases proprias e uma estrelinha gira em volta da cabeca (passa por tras no alto)."""
    qs = []
    for q in range(N):
        p = 2 * math.pi * q / N
        s = math.sin(p)
        hx = int(round(1.3 * s))
        hy = -1 if abs(s) > 0.8 else 0
        topo = 8 + hy                       # linha do calice
        qd = vazio(16, 16)
        verde = {}
        # caule (curva: a parte de cima acompanha a cabeca)
        for y in range(topo, 16):
            t = (15 - y) / float(15 - topo)
            x = 7 + int(round(hx * t * t))
            verde[(x, y)] = VERDE
        def caule_x(y):
            return [x for (x, yy) in verde if yy == y][0]
        # folhas: tres pixels cada, a ponta subindo/descendo com fase propria
        fe = int(round(math.sin(p - 1.3)))
        fd = int(round(math.sin(p - 2.6)))
        xe = caule_x(11)
        verde[(xe - 1, 11)] = VERDE
        verde[(xe - 2, 11 if fe >= 0 else 10)] = VERDE_L
        verde[(xe - 3, 10 + (1 if fe > 0 else 0) - (1 if fe < 0 else 0))] = VERDE_L
        xd = caule_x(12)
        verde[(xd + 1, 12)] = VERDE
        verde[(xd + 2, 12 if fd >= 0 else 11)] = VERDE_L
        verde[(xd + 3, 11 + (1 if fd > 0 else 0) - (1 if fd < 0 else 0))] = VERDE
        # calice (3 px, verde escuro nas pontas)
        cx = 7 + hx
        verde[(cx - 1, topo)] = VERDE_E
        verde[(cx, topo)] = VERDE
        verde[(cx + 1, topo)] = VERDE_E
        for (x, y), cc in verde.items():
            qd[y][x] = cc
        # luz no caule: um px claro na curva
        contorno(qd, CONT_F, sem_baixo=True)
        for (x, y), cc in verde.items():
            qd[y][x] = cc
        # cabeca: 5x4 com contorno proprio; a luz troca de lado com o balanco
        ox, oy = cx - 2, topo - 4
        cab = {}
        for j, linha in enumerate(CABECA):
            for i, ch in enumerate(linha):
                if ch != ".":
                    cab[(ox + i, oy + j)] = {"L": VERM_L, "R": VERM_V, "S": VERM_S}[ch]
        if s < -0.3:                         # inclinada para a esquerda: a luz pega mais em cima
            cab[(ox + 3, oy)] = VERM_L
        elif s > 0.3:
            cab[(ox + 1, oy + 1)] = VERM_L
        if math.cos(p) > 0.5:                # abrindo: o miolo aparece
            cab[(ox + 2, oy + 1)] = VERM
        elif math.cos(p) < -0.5:
            cab[(ox + 2, oy + 2)] = VERM
        anel = borda_fora(set(cab))
        estrela = None
        th = 2 * math.pi * q / N + 0.6
        ex, ey = cx + int(round(5.2 * math.cos(th))), oy + 2 + int(round(3.4 * math.sin(th)))
        tam = (0, 1, 1, 0)[q % 4]
        atras = math.sin(th) < -0.2
        if atras:
            cruz(qd, ex, ey, tam, BRANCO, AMAR)
        for (x, y) in anel:
            if 0 <= x < 16 and 0 <= y < 16 and (qd[y][x] is None or (x, y) not in verde or
                                                 y < topo):
                # metade de baixo do botao: as sepalas (contorno verde-escuro da vegetacao)
                qd[y][x] = CONT_F if y >= oy + 3 else CONT
        for (x, y), cc in cab.items():
            qd[y][x] = cc
        if not atras:
            cruz(qd, ex, ey, tam, BRANCO if tam else AMAR, AMAR)
        qs.append(qd)
    return qs


# ================================================================= brilhos
def _anel(qd, cx, cy, r, cor, passo=1):
    pts = []
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, y - cy)
            if abs(d - r) < 0.5:
                pts.append((x, y))
    pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    for i, (x, y) in enumerate(pts):
        if i % passo == 0:
            qd[y][x] = cor


DIRS8 = [(math.cos(2 * math.pi * k / 8 - math.pi / 2), math.sin(2 * math.pi * k / 8 - math.pi / 2))
         for k in range(8)]


def _faiscas(qd, r, cai, cor, cauda=None, quais=range(8)):
    for k in quais:
        dx, dy = DIRS8[k]
        x, y = 8 + int(round(dx * r)), 8 + int(round(dy * r)) + cai
        if 0 <= x < 16 and 0 <= y < 16:
            qd[y][x] = cor
        if cauda is not None:
            tx, ty = 8 + int(round(dx * (r - 1))), 8 + int(round(dy * (r - 1))) + max(0, cai - 1)
            if 0 <= tx < 16 and 0 <= ty < 16 and qd[ty][tx] is None:
                qd[ty][tx] = cauda


def brilho():
    qs = []
    X, Y = 8, 8
    q = vazio(16, 16); q[Y][X] = BRANCO; qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 1, BRANCO, AMAR); qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 2, BRANCO, AMAR); cruz(q, X, Y, 1, BRANCO, BRANCO); qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 3, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 1, BRANCO, BRANCO)
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        q[Y + dy][X + dx] = AMAR
    qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 5, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 2, BRANCO, BRANCO)
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        q[Y + dy][X + dx] = BRANCO
    qs.append(q)
    q = vazio(16, 16); cruz(q, X, Y, 6, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 1, BRANCO, BRANCO)
    for dx, dy in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
        q[Y + dy][X + dx] = AMAR
    qs.append(q)
    q = vazio(16, 16); _anel(q, X, Y, 3, AMAR); cruz(q, X, Y, 6, BRANCO, AMAR_S); q[Y][X] = AMAR
    qs.append(q)
    q = vazio(16, 16); _anel(q, X, Y, 4, AMAR)
    for dx, dy in V4:
        q[Y + dy * 4][X + dx * 4] = BRANCO
    cruz(q, X, Y, 1, BRANCO, AMAR_S)
    qs.append(q)
    q = vazio(16, 16); _anel(q, X, Y, 5, AMAR); q[Y][X] = AMAR_S
    for dx, dy in V4:
        q[Y + dy * 5][X + dx * 5] = BRANCO
    qs.append(q)
    q = vazio(16, 16); _anel(q, X, Y, 6, AMAR_S, passo=2); _faiscas(q, 6, 0, BRANCO, AMAR)
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 0, AMAR, AMAR_S); q[Y][X] = AMAR_S
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 1, AMAR, AMAR_S)
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 2, AMAR_S, None)
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 3, AMAR_S, None, quais=(1, 3, 5, 6, 7))
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 4, AMAR_S, None, quais=(2, 5, 7))
    qs.append(q)
    q = vazio(16, 16); _faiscas(q, 7, 5, LARANJA, None, quais=(3, 6))
    qs.append(q)
    return qs


def brilho_mini():
    """Estrelinha de item 8x8 (centro em 4,4): acende, abre em cruz, gira para xis, volta a
    cruz, fecha e some. Os 16 quadros sao todos diferentes (o ultimo e vazio)."""
    qs = []
    X = Y = 4

    def q8():
        return vazio(8, 8)

    def xis(qd, b, miolo, cor, ponta=None):
        qd[Y][X] = miolo
        for i in range(1, b + 1):
            cc = ponta if (ponta is not None and i == b and b > 1) else cor
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                qd[Y + dy * i][X + dx * i] = cc
    q = q8(); q[Y][X] = AMAR_S; qs.append(q)
    q = q8(); q[Y][X] = AMAR; qs.append(q)
    q = q8(); q[Y][X] = BRANCO; qs.append(q)
    q = q8(); cruz(q, X, Y, 1, BRANCO, AMAR_S); qs.append(q)
    q = q8(); cruz(q, X, Y, 1, BRANCO, AMAR); qs.append(q)
    q = q8(); cruz(q, X, Y, 2, BRANCO, AMAR, AMAR_S); qs.append(q)
    q = q8(); cruz(q, X, Y, 3, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 1, BRANCO, BRANCO); qs.append(q)
    q = q8(); cruz(q, X, Y, 2, BRANCO, AMAR); xis(q, 1, BRANCO, AMAR_S); qs.append(q)
    q = q8(); xis(q, 2, BRANCO, AMAR, AMAR_S); cruz(q, X, Y, 1, BRANCO, AMAR_S); qs.append(q)
    q = q8(); xis(q, 2, BRANCO, AMAR, AMAR_S); qs.append(q)
    q = q8(); xis(q, 1, BRANCO, AMAR); cruz(q, X, Y, 1, BRANCO, AMAR_S); qs.append(q)
    q = q8(); cruz(q, X, Y, 2, BRANCO, AMAR_S, LARANJA); qs.append(q)
    q = q8(); cruz(q, X, Y, 1, AMAR, AMAR_S); qs.append(q)
    q = q8(); xis(q, 1, AMAR, AMAR_S); qs.append(q)
    q = q8(); q[Y][X] = AMAR_S; q[Y - 1][X] = LARANJA; qs.append(q)
    qs.append(q8())
    return qs


# ================================================================= estrelas
FORMA_ESTRELA = ["................",
                 ".......OO.......",
                 "......OYYO......",
                 "......OYYO......",
                 ".....OYYYYO.....",
                 "OOOOOOYYYYOOOOOO",
                 "OYYYYYYYYYYYYYYO",
                 ".OYYYYYYYYYYYYO.",
                 "..OYYYYYYYYYYO..",
                 "...OYYYYYYYYO...",
                 "...OYYYYYYYYO...",
                 "..OYYYYOOYYYYO..",
                 "..OYYYO..OYYYO..",
                 ".OYYYO....OYYYO.",
                 ".OOOO......OOOO.",
                 "................"]
MIOLO_E = {(x, y) for y, l in enumerate(FORMA_ESTRELA) for x, ch in enumerate(l) if ch == "Y"}
ANEL_E = {(x, y) for y, l in enumerate(FORMA_ESTRELA) for x, ch in enumerate(l) if ch == "O"}


def _sombra_estrela(x, y):
    f = FORMA_ESTRELA
    if y < 7 or (x, y) in ((3, 13), (12, 13)):
        return False
    return f[y][x + 1] == "O" or (f[y + 1][x] == "O" and (x >= 7 or y >= 13))


def estrela(cheia=True):
    """A estrela de resultado (o mesmo desenho de antes), contorno 3e2731 nas duas versoes."""
    if cheia:
        cor, luz, sombra = AMAR, BRANCO, AMAR_S
    else:
        cor, luz, sombra = CINZA, CINZA, CINZA_S
    qd = vazio(16, 16)
    pinta(qd, ANEL_E, CONT)
    for (x, y) in MIOLO_E:
        qd[y][x] = sombra if _sombra_estrela(x, y) else cor
    pinta(qd, ((7, 2), (7, 3), (6, 6)), luz)
    return qd


def estrela_ganha():
    cheia, oca = estrela(True), estrela(False)
    qs = [copia(oca)]
    ys = sorted({y for (_, y) in MIOLO_E})
    y0, y1 = ys[0], ys[-1]
    for i in range(1, 9):                      # enche de baixo para cima em 8 passos
        nivel = y1 + 1 - round(i * (y1 - y0 + 1) / 8.0)
        qd = copia(oca)
        for (x, y) in MIOLO_E:
            if y >= nivel:
                qd[y][x] = cheia[y][x]
            if y == nivel or (i == 8 and y < nivel + 3):
                qd[y][x] = BRANCO if (x + i) % 3 == 0 or i == 8 else AMAR
        qs.append(qd)
    qd = copia(cheia)                          # flash
    for (x, y) in MIOLO_E:
        qd[y][x] = BRANCO
    pinta(qd, ((0, 0), (15, 0)), AMAR)
    qs.append(qd)
    qd = copia(cheia)                          # o flash recolhe para o meio
    for (x, y) in MIOLO_E:
        if all((x + dx, y + dy) in MIOLO_E for dx, dy in V4) and abs(x - 7.5) + abs(y - 8) < 4:
            qd[y][x] = BRANCO
    cruz(qd, 2, 2, 1, BRANCO, AMAR, so_vazio=True)
    cruz(qd, 13, 2, 1, BRANCO, AMAR, so_vazio=True)
    qs.append(qd)
    qd = copia(cheia)                          # faiscas indo para os cantos
    cruz(qd, 1, 1, 1, BRANCO, AMAR_S, so_vazio=True)
    cruz(qd, 14, 1, 1, BRANCO, AMAR_S, so_vazio=True)
    cruz(qd, 7, 14, 1, AMAR, AMAR_S, so_vazio=True)
    qs.append(qd)
    qd = copia(cheia)
    pinta(qd, ((0, 0), (15, 0), (7, 15), (8, 15)), AMAR_S)
    pinta(qd, ((8, 4), (9, 5)), BRANCO)
    qs.append(qd)
    qd = copia(cheia)                          # o brilho escorrendo pela ponta direita
    pinta(qd, ((11, 6), (12, 6)), BRANCO)
    qs.append(qd)
    qd = copia(cheia)
    pinta(qd, ((13, 6),), BRANCO)
    qs.append(qd)
    qs.append(copia(cheia))
    return qs


# ================================================================= feno
def feno():
    """O fardo atual (feno.png) com o contorno externo trocado para 3e2731, como a caixa; o
    733e39 que ficar no miolo (pe das cordas) continua como sombra interna."""
    qd = _png_quadros("feno")[0]
    w, h = 16, 16
    for y in range(h):
        for x in range(w):
            if qd[y][x] is None:
                continue
            if any(not (0 <= x + dx < w and 0 <= y + dy < h) or qd[y + dy][x + dx] is None
                   for dx, dy in V4):
                qd[y][x] = CONT
    return qd


# ================================================================= saida
def pecas():
    return {
        "chave": [chave()],
        "chave_dourada": [chave_dourada()],
        "vida": [vida()],
        "flor": [flor()],
        "brilho": [brilho()],
        "brilho_mini": [brilho_mini()],
        "coracao_hud": [coracao_ganhar(), coracao_perder(), coracao_pulsar()],
        "estrela_ganha": [estrela_ganha()],
        "estrela": [[estrela(True), estrela(False)]],
        "feno": [[feno()]],
    }


def grade_img(linhas):
    tiras = [tira_img(qs) for qs in linhas]
    im = Image.new("RGBA", (tiras[0].width, sum(t.height for t in tiras)), (0, 0, 0, 0))
    y = 0
    for t in tiras:
        im.paste(t, (0, y))
        y += t.height
    return im


FUNDOS = [(118, 194, 246), (25, 60, 62), (38, 43, 68)]   # ceu, painel verde, noite


def previa(p, S=5):
    imgs = [(n, grade_img(ls)) for n, ls in p.items()]
    W = max(i.width for _, i in imgs) * 1 + 8
    H = sum(i.height + 6 for _, i in imgs) + 4
    out = Image.new("RGBA", (W * 3, H), (0, 0, 0, 255))
    for k, bg in enumerate(FUNDOS):
        y = 4
        out.paste(bg + (255,), (k * W, 0, (k + 1) * W, H))
        for _, im in imgs:
            out.alpha_composite(im, (k * W + 4, y))
            y += im.height + 6
    out.resize((out.width * S, out.height * S), Image.NEAREST).save(
        os.path.join(OUT, "revisao_03.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    p = pecas()
    for nome, linhas in p.items():
        for li, qs in enumerate(linhas):
            for qd in qs:
                for row in qd:
                    for px in row:
                        assert px is None or px in PAL, (nome, px)
            if len(qs) >= N:
                d = distintos("%s[%d]" % (nome, li), qs)
                print("%-14s linha %d: %2d quadros, %2d distintos" % (nome, li, len(qs), d))
                w, h = lado(qs[0])
                save_gif(os.path.join(OUT, "revisao_03_%s%s.gif" % (nome, "_%d" % li if len(linhas) > 1 else "")),
                         [canvas(q) for q in qs], delay_cs=8, scale=12 if w > 8 else 20,
                         bg=FUNDOS[0])
    previa(p)
    if "--salvar" in sys.argv:
        for nome, linhas in p.items():
            grade_img(linhas).save(os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/:", ", ".join(sorted(p)))
    print("ok")


if __name__ == "__main__":
    main()
