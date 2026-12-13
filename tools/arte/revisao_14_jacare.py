"""Revisao de arte, lote 14: jacare gigante -- dano mais expressivo e desmaio.

Acrescenta 3 blocos de 16 quadros a tira chefe_jacare.png (quadros de 72x32, 5 linhas de dano,
JG_ESTAGIOS). Os quadros 0..95 (tools/arte/revisao_05_chefes.py) ficam EXATAMENTE como estao
(sao copiados pixel a pixel do PNG gravado); a tira passa de 96 para 144 quadros por linha:

   96..111 dano      o pisao novo (tocado 1 vez no estado ferido, HURT_TIME): impacto com a
                     estrela do "POW", corpo esmagado (escala vertical ate 0,62) e boca escancarada,
                     lagrimas espirrando dos olhos apertados, rebote esticado, galo crescendo no
                     alto da cabeca, olhos rodando com 3 estrelinhas em orbita, sacode a cabeca
                     e volta piscando
  112..127 desmaio   tocado 1 vez na derrota: leva o golpe (olhos em X), estica, cambaleia para os
                     dois lados, os olhos reviram, a cabeca tomba na agua com respingo, a lingua
                     cai para fora e as estrelinhas se juntam em cima da cabeca
  128..143 desmaiado laco: boiando de bruços no lugar (o dorso achatado e a plataforma em que o
                     pato anda, scripts/chefes/jacare_chefe.gd), olhos em X, lingua balancando, 3
                     estrelas em orbita, bolhinha saindo da narina e a ponta da cauda boiando.
                     O tronco (colunas 22..50, linhas 16..27) fica parado nos 16 quadros: o pato
                     em cima nao "flutua" com o desenho.

1 px do arquivo = 1 px do jogo, so cores da Endesga 32, alfa 0 ou 255. Contorno do corpo em
193c3e (JV_ESC), a mesma EXCECAO CONSCIENTE do lote 5 (o jacare comum usa o mesmo verde-escuro);
estrelas com contorno 181425 e gotas com 124e89, como nos blocos antigos.

Uso: python tools/arte/revisao_14_jacare.py [--salvar]
  previa: tools/arte/saida/revisao_14_jacare.png (linhas 0 e 4 dos 3 blocos novos, 3x) e GIFs
  revisao_14_jacare_*.gif; --salvar grava assets/sprites/arte/chefe_jacare.png com 144 quadros."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image  # noqa: E402
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.contorno import contorna  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from pixelkit.paleta import hexc  # noqa: E402
import chefes as ch  # noqa: E402
import revisao_05_chefes as r5  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
PNG = os.path.join(ARTE, "chefe_jacare.png")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

JW, JH, JB = r5.JW, r5.JH, r5.JB
JV, JV_L, JV_ESC = r5.JV, r5.JV_L, r5.JV_ESC
H = JW - 19  # x onde comeca a cabeca (o mesmo de jac_pose)
QUADROS_ANTES = 96
BLOCOS_NOVOS = ("dano", "desmaio", "desmaiado")
QUADROS = QUADROS_ANTES + 16 * len(BLOCOS_NOVOS)  # 144 (QUADROS em scripts/chefes/jacare_chefe.gd)
BRANCO, AMARELO, OURO = hexc("ffffff"), hexc("fee761"), hexc("feae34")
CIANO, AZUL, AZUL_ESC = hexc("2ce8f5"), hexc("0099db"), hexc("124e89")
ROSA, ROSA_ESC = ch.BOCHECHA, ch.BOCHECHA_ESC
PRETO = ch.CONT_ESTRELA
EFEITOS = {BRANCO, AMARELO, OURO, CIANO, AZUL, AZUL_ESC, PRETO, ch.PINGO, ch.PINGO_LUZ}


# ----------------------------------------------------------------------------- utilidades
def _vazio(cv, x, y):
    return cv.inside(x, y) and cv.px[y][x] is None


def _topo(cv, x, ignora=EFEITOS):
    for y in range(cv.h):
        c = cv.px[y][x] if 0 <= x < cv.w else None
        if c is not None and c not in ignora:
            return y
    return cv.h


def _escala(cv, sy, ym=JB + 1.5):
    """Escala vertical em volta da linha da barriga (os pes ficam no lugar) e refaz o contorno."""
    if abs(sy - 1.0) < 1e-3:
        return cv
    out = r5._escala_v(cv, ym, sy)
    contorna(out, JV_ESC, modo="dentro")
    return out


def _inclina(cv, s):
    if abs(s) < 1e-3:
        return cv
    return ch._inclina(cv, s, JW // 2)


def _so_cabeca(cv, dy, x0=H - 2):
    """Desloca so as colunas da cabeca (x >= x0) dy px na vertical (cabeca tombando/sacudindo)."""
    if dy == 0:
        return cv
    out = Canvas(cv.w, cv.h)
    for x in range(cv.w):
        d = dy if x >= x0 else (dy // 2 if x >= x0 - 4 else 0)
        for y in range(cv.h):
            c = cv.px[y][x]
            if c is not None and 0 <= y + d < cv.h:
                out.px[y + d][x] = c
    contorna(out, JV_ESC, modo="dentro")
    return out


def _pinta(cv, pts, contorno, por_cima=False):
    """pts = {(x, y): cor}, so dentro do quadro (deixando 1 px de folga para o contorno)."""
    pts = {(x, y): c for (x, y), c in pts.items() if 1 <= x < JW - 1 and 1 <= y < JH - 1}
    if pts:
        ch._remendo(cv, pts, contorno, por_cima=por_cima)


def _estrela(cv, x, y):
    if 1 <= x < JW - 1 and 1 <= y < JH - 1:
        ch._estrela(cv, x, y, contorno=PRETO)


def _orbita(cv, cx, cy, rx, ry, angs):
    for an in angs:
        _estrela(cv, cx + int(round(rx * math.cos(an))), cy + int(round(ry * math.sin(an))))


def _pow(cv, cx, cy, r):
    """Estrela do impacto (o "POW" do pisao): miolo branco, pontas amarelas/ouro em 8 direcoes
    com comprimento r, contorno 181425. So em casas vazias."""
    pts = {(cx, cy): BRANCO}
    for dx, dy in ((0, -1), (1, 0), (-1, 0), (0, 1)):
        pts[(cx + dx, cy + dy)] = BRANCO if r <= 2 else AMARELO
        for t in range(2, r + 1):
            pts[(cx + dx * t, cy + dy * t)] = AMARELO if t < r else OURO
    for dx, dy in ((1, -1), (-1, -1), (1, 1), (-1, 1)):
        for t in range(1, max(1, r - 1)):
            pts[(cx + dx * t, cy + dy * t)] = AMARELO if t < r - 2 else OURO
    _pinta(cv, pts, PRETO)


def _gota(cv, x, y, cai=False):
    """Lagrima/gota de 2x2 (ou 1x2 caindo) com brilho branco e contorno 124e89."""
    if cai:
        pts = {(x, y): BRANCO, (x, y + 1): CIANO}
    else:
        pts = {(x, y): BRANCO, (x + 1, y): CIANO, (x, y + 1): CIANO, (x + 1, y + 1): AZUL}
    _pinta(cv, pts, AZUL_ESC)


def _pingo(cv, x, y):
    """Respingo solto sem contorno (como os pingos do nado e do salto): branco em cima, ciano."""
    if _vazio(cv, x, y) and _vazio(cv, x, y + 1) and 0 <= y < JH - 1:
        cv.set(x, y, ch.PINGO_LUZ)
        cv.set(x, y + 1, ch.PINGO)


def _galo(cv, x, base, alto):
    """Galo rosa crescendo no alto da cabeca (alto 1..3 linhas), com brilho e contorno a22633."""
    if alto <= 0:
        return
    pts = {}
    larg = (2, 4, 4)[min(alto, 3) - 1]
    x0 = x - larg // 2
    for k in range(alto):
        w = larg if k else max(2, larg - 2)
        xs = range(x0 + (larg - w) // 2, x0 + (larg - w) // 2 + w)
        for xx in xs:
            pts[(xx, base - alto + k)] = ROSA
    if alto >= 2:
        pts[(x0 + (larg - 2) // 2, base - alto)] = BRANCO
    for (px, py), c in pts.items():
        cv.set(px, py, c)
    for (px, py) in list(pts):
        for ex, ey in ((1, 0), (-1, 0), (0, -1)):
            nx, ny = px + ex, py + ey
            if (nx, ny) not in pts and cv.inside(nx, ny):
                cv.px[ny][nx] = ROSA_ESC


def _olho_apertado(cv):
    """Olho fechado com forca (dor): troca a iris/pupila por um ">" escuro de 3x3."""
    pos = [(x, y) for y in range(cv.h) for x in range(H, JW) if cv.px[y][x] in (ch.OLHO, ch.PUPILA)]
    if not pos:
        return None
    x0 = min(p[0] for p in pos)
    y0 = min(p[1] for p in pos)
    for x, y in pos:
        cv.px[y][x] = JV
    for x, y in ((x0 - 1, y0 - 1), (x0, y0), (x0 + 1, y0 + 1), (x0, y0 + 1), (x0 - 1, y0 + 2)):
        if cv.inside(x, y) and cv.px[y][x] is not None:
            cv.px[y][x] = JV_ESC
    return x0, y0


def _olho_pos(cv):
    pos = [(x, y) for y in range(cv.h) for x in range(H - 2, JW) if cv.px[y][x] in (ch.OLHO, ch.PUPILA)]
    if not pos:
        return (H + 3, JB - 15)
    return min(p[0] for p in pos), min(p[1] for p in pos)


def _lingua_lado(cv, comp, balanco):
    """Lingua pendurada para fora do canto da boca (desmaio): sai da linha da boca na frente e
    pende 'comp' px, com a ponta indo 'balanco' px para o lado."""
    bx = JW - 7
    linha = None
    for y in range(JB - 12, JB):
        if cv.px[y][bx] == JV_ESC and cv.px[y + 1][bx] not in (None, JV_ESC):
            linha = y
            break
    if linha is None:
        linha = JB - 8
    pts = {}
    for t in range(comp):
        dx = int(round(balanco * t / max(1, comp - 1)))
        pts[(bx + dx, linha + 1 + t)] = ch.BOCA
        pts[(bx + 1 + dx, linha + 1 + t)] = ch.BOCA if t < comp - 1 else ch.BOCA_ESC
    for (x, y), c in pts.items():
        if cv.inside(x, y):
            cv.px[y][x] = c
    for (x, y) in list(pts):
        for ex, ey in ((1, 0), (-1, 0), (0, 1)):
            nx, ny = x + ex, y + ey
            if (nx, ny) not in pts and _vazio(cv, nx, ny):
                cv.px[ny][nx] = ch.BOCA_ESC


def _suor(cv, dano, i):
    if dano >= 4:
        ch._suor(cv, H, i)


# ----------------------------------------------------------------------------- dano (pisao)
# escala vertical, inclinacao, boca (k, j), olho e deslocamento da cabeca por quadro
DANO_SY = (0.7, 0.62, 0.68, 1.06, 1.04, 1.0, 0.97, 1.0, 1.02, 1.0, 0.98, 1.0, 1.0, 1.0, 1.0, 1.0)
DANO_K = (3, 4, 4, 2, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0)
DANO_INC = (0.0, 0.0, 0.0, 0.0, 0.0, 0.03, -0.03, 0.04, -0.04, 0.03, -0.02, 0.0, 0.0, 0.0, 0.0, 0.0)
DANO_CAB = (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 1, -1, 0, 0)  # sacode a cabeca (11..13)
DANO_GALO = (0, 0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2)


def dano_quadro(i, dano):
    f = 2 * math.pi * i / 16.0
    k = DANO_K[i]
    if i < 3:
        olho = "fechado"
    elif i < 5:
        olho = "x"
    elif i < 11:
        olho = "tonto"
    else:
        olho = "fechado" if i == 14 else "normal"
    pt = ((-3, 0) if i < 3 else (-2, 0) if i < 6 else (-1, 0) if i < 10 else (0, 0))
    pf = ((3, 0) if i < 3 else (2, 0) if i < 6 else (1, 0) if i < 10 else (0, 0))
    cauda = ((2, 1, 1, 0), (2, 2, 1, 0), (1, 1, 0, 0), (-2, -1, -1, 0), (-1, -1, 0, 0),
             (1, 0, 0, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (1, 0, 0, 0),
             (0, 0, 0, 0), (-1, 0, 0, 0), (1, 0, 0, 0), (0, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 0))[i]
    cv = r5.jac_pose(dano, cauda=cauda, pt=pt, pf=pf, k=k, j=1 if 1 <= i <= 2 else 0,
                     mordida=k > 0, achata=(3, 3, 3, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0)[i],
                     olho=olho, giro_olho=i)
    if i < 3:
        _olho_apertado(cv)
    cv = _escala(cv, DANO_SY[i])
    cv = _inclina(cv, DANO_INC[i])
    cv = _so_cabeca(cv, DANO_CAB[i])
    ox, oy = _olho_pos(cv)
    topo = _topo(cv, H + 6)
    _galo(cv, H + 6, topo, DANO_GALO[i])
    topo_g = _topo(cv, H + 6, ignora=EFEITOS - {ROSA, ROSA_ESC})
    if i <= 2:  # o POW em cima da cabeca, crescendo, e respingos para os dois lados
        _pow(cv, H + 5, max(4, topo - 4 - i), 2 + i)
        for n, x in enumerate((4, 12, 22, 46, 62, 68)):
            _pingo(cv, x + (i if x > 36 else -i), JB - 4 - 2 * i - (n % 2) * 2)
    if i <= 6:  # lagrimas espirrando do olho: 2 jatos em arco, para cima e para tras
        for n in range(2):
            t = i + 1 - n * 2
            if t <= 0:
                continue
            gx = ox - 2 - t * 3
            gy = oy - 2 - int(round(t * 1.5)) + (t * t) // 4
            _gota(cv, gx, gy, cai=t > 4)
            gx2 = ox + 3 + t * 2
            gy2 = oy - 3 - t + (t * t) // 5
            if gx2 < JW - 2:
                _gota(cv, gx2, gy2, cai=True)
    if 3 <= i <= 4:  # estrelinhas estourando do galo
        _orbita(cv, H + 6, topo_g - 3, 6 + 4 * (i - 3), 2 + (i - 3),
                [math.radians(a) for a in (200, 270, 340)])
    elif 5 <= i <= 12:  # 3 estrelinhas em orbita (2 nos ultimos quadros)
        an = f * 2.0
        n = 3 if i <= 10 else 2
        _orbita(cv, H + 5, topo_g - 3, 9, 2, [an + 2 * math.pi * m / n for m in range(n)])
    if 7 <= i <= 10:  # lagrima escorrendo pela bochecha
        _gota(cv, ox - 1, oy + 3 + (i - 7), cai=True)
    if i == 15:  # suspiro: bolha saindo da narina
        r5._bolha(cv, JW - 3, JB - 16, grande=True)
    if i == 14:
        r5._bolha(cv, JW - 4, JB - 13)
    _suor(cv, dano, i)
    return cv


# ----------------------------------------------------------------------------- desmaio
DESM_SY = (0.66, 0.8, 1.12, 1.05, 1.0, 1.0, 0.97, 0.94, 0.9, 0.88, 0.92, 0.95, 1.0, 1.0, 1.0, 1.0)
DESM_INC = (0.0, 0.0, -0.02, 0.06, -0.06, 0.05, 0.07, 0.08, 0.09, 0.1, 0.09, 0.07, 0.06, 0.06,
            0.06, 0.06)
DESM_CAB = (0, 0, -1, 0, 0, 1, 1, 2, 3, 3, 2, 2, 1, 1, 1, 1)  # cabeca tombando na agua


def _pose_desmaiado(dano, cauda=(0, 0, 0, 0), olho="x", achata=2, k=0, giro=0):
    return r5.jac_pose(dano, cauda=cauda, pt=(1, 1), pf=(-1, 1), achata=achata, olho=olho,
                       giro_olho=giro, k=k, sem_dentes=k == 0)


def desmaio_quadro(i, dano):
    if i <= 1:
        cv = r5.jac_pose(dano, achata=3, olho="x", k=2 + i, mordida=True, pt=(-3, 0), pf=(3, 0),
                         cauda=(2 - i, 1, 0, 0))
    elif i <= 4:
        cv = r5.jac_pose(dano, achata=0, olho="tonto", giro_olho=i, k=1 if i == 2 else 0,
                         mordida=i == 2, pt=(-2 + i - 2, 0), pf=(2 - (i - 2), 0),
                         cauda=((-2, -1, 0, 0), (1, 1, 0, 0), (-1, 0, 0, 0))[i - 2])
    elif i <= 6:  # os olhos reviram (so o branco) e as patas amolecem
        cv = r5.jac_pose(dano, achata=1, olho="tonto", giro_olho=i, pt=(0, 1), pf=(0, 1),
                         cauda=((1, 0, 0, 0), (0, 1, 0, 0))[i - 5], sem_dentes=True)
        for y in range(cv.h):
            for x in range(H, JW):
                if cv.px[y][x] == ch.PUPILA:
                    cv.px[y][x] = ch.OLHO if i == 5 else JV
    else:
        cv = _pose_desmaiado(dano, cauda=((0, 0, 0, 0), (1, 0, 0, 0), (2, 1, 0, 0), (1, 1, 0, 0),
                                          (-1, 0, 0, 0), (0, 0, 0, 0), (1, 0, 0, 0), (0, 0, 0, 0),
                                          (0, 1, 0, 0))[i - 7],
                             olho="fechado" if i == 7 else "x")
    cv = _escala(cv, DESM_SY[i])
    cv = _inclina(cv, DESM_INC[i])
    cv = _so_cabeca(cv, DESM_CAB[i])
    if i >= 9:
        _lingua_lado(cv, min(3, i - 8), 1 if i % 2 else 0)
    topo = _topo(cv, H + 6)
    ox, oy = _olho_pos(cv)
    if i == 0:
        _pow(cv, H + 6, max(4, topo - 5), 3)
    elif i <= 2:  # estrelas estourando para fora
        _orbita(cv, H + 6, topo - 3, 5 + 4 * i, 1 + i, [math.radians(a + 20 * i) for a in (190, 260, 330)])
    if 8 <= i <= 11:  # respingo da cabeca batendo na agua
        s = i - 8
        for n, (dx, alto) in enumerate(((-8, 3), (-4, 5), (2, 6), (7, 4), (11, 2))):
            x = JW - 14 + dx + (s * (1 if dx > 0 else -1))
            y = JB - 10 - alto + s * 2 - (1 if s == 0 else 0)
            if s < 3 or n % 2 == 0:
                _pingo(cv, min(JW - 2, x), y)
    if 3 <= i <= 6:  # gota de suor frio pulando da testa
        _gota(cv, ox - 3 - (i - 3), oy - 3 - (1 if i % 2 else 0), cai=i >= 5)
    if 12 <= i <= 15:  # as estrelinhas se juntam e comecam a orbitar
        n = i - 11 if i < 15 else 3
        an0 = math.radians(180 + (i - 12) * 25)
        _orbita(cv, H + 5, topo - 3, 6 + (i - 12), 2, [an0 + 2 * math.pi * m / 3 for m in range(n)])
    if i == 15:
        r5._bolha(cv, JW - 3, JB - 12)
    _suor(cv, dano, i)
    return cv


# ----------------------------------------------------------------------------- desmaiado
def desmaiado_quadro(i, dano):
    f = 2 * math.pi * i / 16.0
    # so a ponta da cauda e a cabeca mexem: o tronco (plataforma) fica parado
    cauda = (int(round(1.2 * math.sin(f))), int(round(0.6 * math.sin(f - 0.8))), 0, 0)
    cv = _pose_desmaiado(dano, cauda=cauda, olho="x")
    cv = _inclina(cv, 0.06)
    cv = _so_cabeca(cv, 1)
    _lingua_lado(cv, 3 if i % 8 < 5 else 2, 1 if (i // 2) % 4 in (1, 2) else 0)
    topo = _topo(cv, H + 6)
    an = f
    _orbita(cv, H + 5, topo - 3, 9, 2, [an + 2 * math.pi * m / 3 for m in range(3)])
    # bolhinha saindo da narina e subindo (nasce a cada 8 quadros)
    s = i % 8
    if s < 6:
        r5._bolha(cv, JW - 3 - (s // 3), JB - 12 - s, grande=s >= 3)
    _suor(cv, dano, i)
    return cv


# ----------------------------------------------------------------------------- tira
def blocos_novos(dano):
    return ([dano_quadro(i, dano) for i in range(16)]
            + [desmaio_quadro(i, dano) for i in range(16)]
            + [desmaiado_quadro(i, dano) for i in range(16)])


def _canvas_de(im, x0, y0):
    cv = Canvas(JW, JH)
    p = im.load()
    for y in range(JH):
        for x in range(JW):
            c = p[x0 + x, y0 + y]
            if c[3]:
                cv.px[y][x] = (c[0], c[1], c[2], 255)
    return cv


def _tronco(cv):
    return tuple(tuple(cv.px[y][x] for x in range(22, 51)) for y in range(16, 28))


def main():
    salvar = "--salvar" in sys.argv
    antigo = Image.open(PNG).convert("RGBA")
    n_antes = antigo.width // JW
    if n_antes < QUADROS_ANTES or antigo.height != JH * ch.JG_ESTAGIOS:
        print("chefe_jacare.png inesperado: %dx%d" % antigo.size)
        return 1
    novos = [blocos_novos(d) for d in range(ch.JG_ESTAGIOS)]
    probs = r5.confere("chefe_jacare+", novos, BLOCOS_NOVOS)
    # o tronco do laco desmaiado (onde o pato pisa) e o mesmo nos 16 quadros
    for d in range(ch.JG_ESTAGIOS):
        if len({_tronco(c) for c in novos[d][32:48]}) != 1:
            probs.append("linha %d: o tronco do desmaiado mexe (a plataforma tem de ficar parada)" % d)
    # previa: linhas 0 e 4 dos blocos novos, mais o ultimo quadro antigo de referencia
    blocos = []
    for li in (0, 4):
        ref = [_canvas_de(antigo, q * JW, li * JH) for q in (0, 48)]
        for b, nome in enumerate(BLOCOS_NOVOS):
            blocos.append(("%s %d" % (nome, li), novos[li][b * 16:(b + 1) * 16]))
        blocos.append(("ref %d" % li, ref))
    r5._previa(blocos, os.path.join(OUT, "revisao_14_jacare.png"), 3)
    bg = (90, 110, 140)
    for b, nome in enumerate(BLOCOS_NOVOS):
        for li in (0, 4):
            save_gif(os.path.join(OUT, "revisao_14_jacare_%s_%d.gif" % (nome, li)),
                     novos[li][b * 16:(b + 1) * 16], delay_cs=7, scale=3, bg=bg)
    if probs:
        print("PROBLEMAS:")
        for p in probs:
            print("  -", p)
    else:
        print("conferencia: 16 desenhos distintos por bloco, na paleta, tronco do desmaiado parado")
    if salvar:
        if probs:
            print("nao salvo: corrija os problemas acima")
            return 1
        im = Image.new("RGBA", (JW * QUADROS, JH * ch.JG_ESTAGIOS), (0, 0, 0, 0))
        im.paste(antigo.crop((0, 0, JW * QUADROS_ANTES, antigo.height)), (0, 0))
        pix = im.load()
        for li in range(ch.JG_ESTAGIOS):
            for qi, cv in enumerate(novos[li]):
                x0 = (QUADROS_ANTES + qi) * JW
                for y in range(JH):
                    for x in range(JW):
                        c = cv.px[y][x]
                        if c is not None:
                            pix[x0 + x, li * JH + y] = (c[0], c[1], c[2], 255)
        im.save(PNG)
        print("salvo: chefe_jacare.png (%d quadros por linha)" % QUADROS)
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
