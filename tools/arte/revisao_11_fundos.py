"""Revisao de arte, lote 11: fundos e tiles (sol, tocha, bandeira, passaros, vista da janela e
escadas do tileset de grama).

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255):
  fundo/sol.png          768x48   16 quadros de 48x48. Disco e paleta iguais ao anterior; 8 raios
                                  longos (fee761) e 8 curtos (feae34) que GIRAM 45 graus no laco
                                  (simetria de 8: o quadro 15 emenda no 0) e pulsam o comprimento.
                                  Origem: centro (24,24).
  fundo/tocha.png        256x32   16 quadros de 16x32. Cabo e aro iguais; chama com 16 desenhos
                                  unicos: lingua que sobe, ponta que balanca, bojos que andam para
                                  cima e uma fagulha subindo. Origem: base do suporte (como antes).
  fundo/bandeira.png     320x44   16 quadros de 20x44. Estandarte da parede com o brasao do
                                  cenario/estandarte.png um tom mais escuro (camada de fundo),
                                  ondulando suave: a barra fica parada e o pano balanca mais
                                  embaixo, com as dobras andando. Contorno 3e2731.
                                  Origem: topo-centro (x - 10).
  fundo/passaro.png      128x8    16 quadros de 8x8. Passarinho distante com batida de asas em
                                  16 fases (descida com a asa esticada, subida com o punho
                                  dobrado, corpo subindo e descendo). 3a4466 (corpo e asa de
                                  perto) e 181425 (asa de longe e olho), sem contorno separado.
                                  Origem: centro (4,4).
  fundo/janela_vista.png 120x46   5 quadros de 24x46, um por andar (0 a 4): o lado de fora visto
                                  pela janela da torre, com as formas das camadas de fundo
                                  (montanhas, colinas, nuvens, mar de nuvens). O ceu e
                                  transparente (o parallax.gd pinta o ceu da hora atras). A faixa
                                  JANELA_FAIXA de cada andar emenda na horizontal (periodo 24): o
                                  codigo rola essa faixa 1 px a cada ~400 ms. Origem: topo-esquerda
                                  da abertura da janela.
  tileset_grama.png      64x160   so muda: contorno do topo da grama 265c42 -> 193c3e (familia
                                  vegetacao) nas linhas 0-8, e a linha 9 (blocos 36/37, escadas)
                                  refeita: quina e topo dos degraus 193c3e, 265c42 como sombra
                                  interna no canto do degrau e 2 px de franja serrilhada
                                  3e8948/733e39 embaixo de cada degrau (igual ao bloco 16). A
                                  colisao nao muda (o desenho segue os mesmos degraus de 4 px).

Uso: python tools/arte/revisao_11_fundos.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_11.png e GIFs revisao_11_*.gif
  --salvar: grava os PNGs acima 1:1 com PIL (o tileset e lido do proprio PNG e reprocessado:
            rodar de novo da o mesmo resultado).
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
FUNDO = os.path.join(ARTE, "fundo")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

N = 16
TAU = 2 * math.pi
PAL = set(ENDESGA32)


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
V8 = V4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


class Grade:
    """Quadro de pixels (dict (x, y) -> cor RGBA)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = {}

    def put(self, x, y, cor):
        if 0 <= x < self.w and 0 <= y < self.h:
            if cor is None:
                self.px.pop((x, y), None)
            else:
                self.px[(x, y)] = cor

    def get(self, x, y):
        return self.px.get((x, y))

    def contorno_dentro(self, mask, cor):
        """Repinta de 'cor' os pixels de 'mask' que encostam (4 vizinhos) fora dela."""
        for x, y in mask:
            if any((x + dx, y + dy) not in mask for dx, dy in V4):
                self.put(x, y, cor)

    def contorno_fora(self, cor, alvo=None):
        """Anel de 1 px por fora da silhueta inteira (4 vizinhos)."""
        cheio = set(self.px) if alvo is None else alvo
        anel = set()
        for x, y in cheio:
            for dx, dy in V4:
                n = (x + dx, y + dy)
                if n not in cheio and 0 <= n[0] < self.w and 0 <= n[1] < self.h:
                    anel.add(n)
        for x, y in anel:
            self.px[(x, y)] = cor

    def img(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = im.load()
        for (x, y), cor in self.px.items():
            d[x, y] = cor
        return im


def tira(quadros):
    w, h = quadros[0].w, quadros[0].h
    im = Image.new("RGBA", (w * len(quadros), h), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        im.paste(q.img(), (i * w, 0))
    return im


# ================================================================== sol
SOL, SOL_BORDA, SOL_BRILHO = c("fee761"), c("feae34"), c("ffffff")
RAIO_LONGO, RAIO_CURTO = c("fee761"), c("feae34")


def _cunha(px, py, ang, r0, comp, larg0, larg1):
    """Cobertura (0..1) do pixel (px, py) por uma cunha que sai do centro na direcao 'ang', de
    r0 ate r0+comp, com meia largura larg0 na base e larg1 na ponta (4x4 amostras)."""
    ux, uy = math.cos(ang), math.sin(ang)
    n = 0
    for sy in range(4):
        for sx in range(4):
            x = px + (sx + 0.5) / 4 - 24.0
            y = py + (sy + 0.5) / 4 - 24.0
            ao_longo = x * ux + y * uy
            if not r0 <= ao_longo <= r0 + comp:
                continue
            perp = abs(x * uy - y * ux)
            t = (ao_longo - r0) / comp
            if perp <= larg0 + (larg1 - larg0) * t:
                n += 1
    return n / 16.0


def sol(f):
    """Disco igual ao anterior (simetrico, anel feae34 de 1 px, brilho branco em cima/esquerda);
    raios em cunha que giram 45/16 graus por quadro e pulsam (periodo de 8 quadros)."""
    g = Grade(48, 48)
    R = 11.5
    for y in range(48):
        for x in range(48):
            d = math.hypot(x + 0.5 - 24, y + 0.5 - 24)
            if d <= R:
                g.put(x, y, SOL_BORDA if d > R - 1.15 else SOL)
    gira = math.radians(45.0) * f / N
    pulso = math.sin(TAU * f / 8.0)
    longo = 7.0 + 1.6 * pulso
    curto = 3.6 - 1.2 * pulso
    raios = {}
    for k in range(8):
        a = math.radians(45.0 * k) - math.pi / 2 + gira
        b = a + math.radians(22.5)
        for y in range(48):
            for x in range(48):
                if not 13.0 <= math.hypot(x + 0.5 - 24, y + 0.5 - 24) <= 24.5:
                    continue
                if _cunha(x, y, a, 14.0, longo, 0.75, 0.45) >= 0.5:
                    raios[(x, y)] = RAIO_LONGO
                elif (x, y) not in raios and _cunha(x, y, b, 14.5, curto, 0.6, 0.4) >= 0.5:
                    raios[(x, y)] = RAIO_CURTO
    # nada de pixel solto (sem vizinho, nem na diagonal)
    for p, cor in raios.items():
        if any((p[0] + dx, p[1] + dy) in raios for dx, dy in V8):
            g.put(p[0], p[1], cor)
    for x, y in ((17, 16), (18, 16), (16, 17), (17, 17), (16, 18)):
        g.put(x, y, SOL_BRILHO)
    return g


# ================================================================== tocha
FOGO_C, FOGO, FOGO_MEIO, FOGO_LUZ = c("be4a2f"), c("f77622"), c("feae34"), c("fee761")


def tocha(f):
    """Cabo e aro como antes (16x32); chama desenhada por linha com fases que fecham em 16."""
    g = Grade(16, 32)
    cabo = {(x, y) for x in range(6, 10) for y in range(15, 31)}
    for x, y in cabo:
        g.put(x, y, c("b86f50") if x < 8 else c("733e39"))
    for x in range(6, 10):  # amarra de corda no meio do cabo
        g.put(x, 21, c("3e2731") if x == 9 else c("c28569"))
    g.contorno_dentro(cabo, c("3e2731"))
    p = TAU * f / N
    topo = 2.0 + 1.3 * math.sin(p) + 0.7 * math.sin(2 * p + 1.1)   # ponta sobe e desce
    balanco = 1.6 * math.sin(p + 0.6) + 0.6 * math.sin(3 * p)        # ponta para os lados
    fogo = set()
    base_y = 13
    for y in range(0, base_y):
        if y < topo:
            continue
        rel = (y - topo) / float(base_y - topo)
        hw = 0.55 + 3.3 * math.sin(min(1.0, rel * 1.3) * math.pi / 2)
        hw += 0.55 * math.sin(TAU * 1.6 * rel + 2 * p) * (1 - rel * 0.6)  # bojos subindo
        meio = 8.0 + balanco * (1 - rel) ** 1.6
        for x in range(2, 14):
            if abs(x + 0.5 - meio) <= hw:
                fogo.add((x, y))
    # lingua solta que se desprende da ponta em metade do laco
    fase = (f % 8) / 8.0
    ly = int(round(topo - 1 - 4 * fase))
    lx = int(round(8 + balanco * 0.9 - 0.5))
    if f < 8 and ly >= 0 and fase > 0.1:
        fogo.add((lx, ly))
        if fase < 0.6:
            fogo.add((lx, ly + 1))
    base = {(x, base_y) for x in range(4, 12)}
    camada = {}
    atual = set(fogo)
    for k in range(4):
        viz = atual | base
        borda = {q for q in atual if any((q[0] + dx, q[1] + dy) not in viz for dx, dy in V4)}
        for q in borda:
            camada[q] = k
        atual -= borda
    for q in atual:
        camada[q] = 4
    cores = (FOGO_C, FOGO, FOGO_MEIO, FOGO_LUZ, FOGO_LUZ)
    for (x, y), k in camada.items():
        g.put(x, y, cores[k])
    # fagulha que sobe (laco proprio de 16): sai da chama e some no alto
    fy = int(round(9 - 10.0 * ((f + 5) % N) / N))
    fx = int(round(8 + 3.2 * math.sin(TAU * ((f + 5) % N) / N * 1.5 + 0.4)))
    if 0 <= fy and all((fx + dx, fy + dy) not in fogo for dx, dy in V8 + ((0, 0),)):
        g.put(fx, fy, FOGO_MEIO if fy > 3 else FOGO)
    aro = {(x, y) for x in range(4, 12) for y in range(13, 16)}
    for x, y in aro:
        g.put(x, y, c("5a6988") if y == 14 else c("3a4466"))
    g.contorno_dentro(aro, CONTORNO_PEDRA_C)
    return g


CONTORNO_PEDRA_C = c(CONTORNO_PEDRA)


# ================================================================== bandeira
B_LUZ, B_PANO, B_SOMBRA = c("e43b44"), c("a22633"), c("733e39")
B_OURO = {c("fee761"): c("feae34"), c("feae34"): c("f77622"), c("f77622"): c("be4a2f")}
B_LINHA = c("3e2731")


def brasao():
    """Brasao do cenario/estandarte.png (quadro 0, linhas 16-25): {(dx, dy): cor clara} relativo
    ao canto do pano, mais a linha escura em volta (pixels a22633 que encostam no ouro)."""
    im = Image.open(os.path.join(ARTE, "cenario", "estandarte.png")).convert("RGBA")
    ouro = {}
    for y in range(15, 27):
        for x in range(2, 14):
            p = im.getpixel((x, y))
            if p[3] and p in B_OURO:
                ouro[(x, y)] = p
    linha = set()
    for y in range(15, 27):
        for x in range(2, 14):
            p = im.getpixel((x, y))
            if p[3] and p[:3] == (0xa2, 0x26, 0x33) and any(
                    (x + dx, y + dy) in ouro for dx, dy in V4):
                linha.add((x, y))
    return ouro, linha


BRASAO = brasao()


def bandeira(f):
    """Barra de madeira fixa no alto (y 0-3) e pano de 16 px (x 2-17, y 4-39) com ponta em V.
    Cada linha do pano anda de lado (onda que desce, mais forte embaixo) e as dobras (faixas de
    luz e sombra) andam pelo pano; a luz vem da esquerda (borda esquerda clara, direita escura)."""
    g = Grade(20, 44)
    haste = {(x, y) for x in range(0, 20) for y in range(0, 4)}
    for x, y in haste:
        g.put(x, y, c("b86f50") if y == 1 else c("733e39"))
    g.contorno_dentro(haste, B_LINHA)
    for x in (1, 18):  # ponteiras douradas
        g.put(x, 1, c("feae34"))
        g.put(x, 2, c("f77622"))
    p = TAU * f / N
    pano = {}
    topo, fim = 4, 40
    for y in range(topo, fim + 2):
        rel = (y - topo) / float(fim - topo)
        dx = int(round(1.2 * rel ** 1.5 * math.sin(p - 2.2 * rel)))
        for u in range(16):
            # ponta em V: o corte sobe no meio
            corte = y - 33
            if corte > 0 and abs(u + 0.5 - 8) < corte * 8 / 7.0:
                continue
            if y > fim and abs(u + 0.5 - 8) < 8:
                continue
            pano[(2 + u + dx, y)] = (u, y, rel)
    for (x, y), (u, yy, rel) in pano.items():
        # uma dobra larga (periodo 12 px) que atravessa o pano devagar e fica mais funda embaixo
        dobra = math.sin(TAU * (u - 1) / 12.0 - p) * (0.35 + 0.65 * rel)
        if u <= 0:
            cor = B_LUZ
        elif u >= 15:
            cor = B_SOMBRA
        elif dobra > 0.55:
            cor = B_LUZ
        elif dobra < -0.6:
            cor = B_SOMBRA
        else:
            cor = B_PANO
        if yy == topo:
            cor = B_SOMBRA  # sombra da barra no pano
        g.put(x, y, cor)
    # faixas douradas (como no estandarte, um tom abaixo) e o brasao, seguindo o pano
    desloc = {}
    for (x, y), (u, yy, rel) in pano.items():
        desloc[(u, yy)] = x
    for yy, cor in ((6, c("feae34")), (7, c("f77622")), (35, c("f77622"))):
        for u in range(1, 15):
            if (u, yy) in desloc:
                g.put(desloc[(u, yy)], yy, cor)
    ouro, linha = BRASAO
    # estandarte: pano em x 2..13 -> aqui o brasao fica centrado (u = x - 2 + 2)
    for (ex, ey), cor in list(ouro.items()) + [(q, B_LINHA) for q in linha]:
        u, yy = ex, ey - 16 + 15
        if (u, yy) in desloc:
            g.put(desloc[(u, yy)], yy, B_OURO.get(cor, cor) if cor != B_LINHA else B_LINHA)
    contorno = set(k for k in pano)
    g.contorno_fora(B_LINHA, contorno)
    return g


# ================================================================== passaro
P_PERTO, P_LONGE = c("3a4466"), c("181425")


def _segmentos(segs, w=8, h=8, esp=0.42):
    """Pixels cobertos por segmentos de reta (4x4 amostras, meia espessura 'esp')."""
    out = set()
    for y in range(h):
        for x in range(w):
            n = 0
            for sy in range(4):
                for sx in range(4):
                    px, py = x + (sx + 0.5) / 4, y + (sy + 0.5) / 4
                    for (x0, y0), (x1, y1) in segs:
                        vx, vy = x1 - x0, y1 - y0
                        L2 = vx * vx + vy * vy or 1e-9
                        t = max(0.0, min(1.0, ((px - x0) * vx + (py - y0) * vy) / L2))
                        if math.hypot(px - x0 - t * vx, py - y0 - t * vy) <= esp:
                            n += 1
                            break
            if n >= 5:
                out.add((x, y))
    return out


def passaro(f):
    """Visto de frente/longe (silhueta em 'm', como os passaros de longe), voando. Corpo 181425
    de 2 px com cabeca, asas 3a4466 com ombro e ponta (dois segmentos). Descida (f 0-7): asa
    esticada, ponta acompanhando; subida (f 8-15): punho dobrado, ponta caida e atrasada. A asa
    da direita (de longe) e 1 px mais curta. O corpo sobe na descida e desce na subida."""
    g = Grade(8, 8)
    p = TAU * f / N
    cy = 4.0 + 0.85 * math.sin(p + 0.4)
    asas = []
    for lado, comp in ((-1, 3.7), (1, 3.0)):
        ang = math.radians(58.0) * math.cos(p)                       # + = para cima
        dobra = math.radians(70.0) * max(0.0, -math.sin(p))           # subida: ponta cai
        dobra -= math.radians(22.0) * max(0.0, math.sin(p))           # descida: ponta sobe
        ox = 3.5 + lado * 0.5 + 0.5
        oy = cy + 0.5
        braco = comp * 0.55
        wx, wy = ox + lado * braco * math.cos(ang), oy - braco * math.sin(ang)
        a2 = ang - dobra
        mao = comp * 0.5
        tx, ty = wx + lado * mao * math.cos(a2), wy - mao * math.sin(a2)
        asas += [((ox, oy), (wx, wy)), ((wx, wy), (tx, ty))]
    for q in _segmentos(asas, esp=0.42):
        g.put(q[0], q[1], P_PERTO)
    by = int(math.floor(cy + 0.5))
    for x in (3, 4):
        g.put(x, by, P_LONGE)
    g.put(4, by - 1, P_LONGE)   # cabeca (olhando para a direita, para onde voa)
    return g


# ================================================================== vista da janela
# Cores das camadas de fundo (fundos.py): montanhas c0cbdc/8b9bb4 com neve, colinas_longe
# 3e8948 chapado, colinas_perto 265c42 com crista 3e8948 e contorno 193c3e, nuvem ffffff/c0cbdc.
VW, VH = 24, 46
NEVE, M_LUZ, M_SOMBRA = c("ffffff"), c("c0cbdc"), c("8b9bb4")
VERDE_L, VERDE, VERDE_E, VERDE_C = c("63c74d"), c("3e8948"), c("265c42"), c("193c3e")
NUVEM, NUVEM_S, NUVEM_E = c("ffffff"), c("c0cbdc"), c("8b9bb4")
# faixa (y0, y1) de cada andar que emenda na horizontal e o codigo rola (parallax/janela_vista.gd JANELA_FAIXA)
FAIXAS = [(5, 10), (9, 14), (13, 19), (9, 12), (11, 13)]


def _serra(g, picos, base, sombra=True, neve_min=99):
    """Montanhas: picos [(x, topo)], linha reta entre eles ate 'base'. Face direita na sombra,
    neve nos picos com topo <= neve_min."""
    topo = {}
    for (x0, y0), (x1, y1) in zip(picos, picos[1:]):
        for x in range(x0, x1 + 1):
            t = y0 + (y1 - y0) * (x - x0) / float(max(1, x1 - x0))
            topo[x] = min(topo.get(x, 99), int(round(t)))
    picos_alt = [(x, y) for i, (x, y) in enumerate(picos)
                 if 0 < i < len(picos) - 1 and y < picos[i - 1][1] and y < picos[i + 1][1]]
    for x, t in topo.items():
        if not 0 <= x < VW:
            continue
        for y in range(t, base):
            cor = M_LUZ
            for px, py in picos_alt:
                if sombra and x > px and y >= py and (x - px) <= (y - py) * 1.2 + 0.5:
                    # sombra so na encosta direita do pico mais perto
                    viz = min(picos_alt, key=lambda q: abs(q[0] - x))
                    if viz == (px, py):
                        cor = M_SOMBRA
            for px, py in picos_alt:
                if py <= neve_min and y <= py + 2 + (abs(x - px) + x) % 2 and abs(x - px) <= 2:
                    cor = NEVE if x <= px else M_LUZ
            g.put(x, y, cor)


def _morro(g, alt, cor, crista=None, contorno=None):
    """Morro: alt[x] = y do topo; preenche ate o fundo. crista: 1 px de luz no topo."""
    mask = set()
    for x in range(VW):
        for y in range(alt[x], VH):
            mask.add((x, y))
            g.put(x, y, cor)
    if crista:
        for x in range(VW):
            g.put(x, alt[x] + 1, crista)
    if contorno:
        for x, y in mask:
            fora = [(x + dx, y + dy) for dx, dy in V4
                    if 0 <= x + dx < VW and 0 <= y + dy < VH]
            if any(q not in mask for q in fora):
                g.put(x, y, contorno)
    return mask


def _arvore(g, x, y):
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


def _nuvem_faixa(g, y0, desenho):
    """Nuvem que emenda na horizontal (periodo VW): desenho = linhas de texto com '#' branco,
    's' sombra c0cbdc, '.' vazio; a linha i fica em y0 + i."""
    for i, linha in enumerate(desenho):
        for x, ch in enumerate(linha):
            if ch == "#":
                g.put(x % VW, y0 + i, NUVEM)
            elif ch == "s":
                g.put(x % VW, y0 + i, NUVEM_S)
            elif ch == "e":
                g.put(x % VW, y0 + i, NUVEM_E)


def _mar_de_nuvens(g, y0):
    """Mar de nuvens a partir de y0: tres fileiras de bolotas, cada uma mais apagada (mais longe
    da luz e do olho). A de cima (branca, periodo 8) emenda na horizontal e e a que rola."""
    fileiras = [  # (dy, deslocamento x, desenho, cor do topo, cor de baixo, preenchimento)
        (0, 0, ["...##...", ".######.", "########", "ss####ss"], NUVEM, NUVEM_S, NUVEM_S),
        (6, 4, ["..####..", "########", "ssssssss"], NUVEM, NUVEM_E, NUVEM_S),
        (11, 1, ["..ssss..", "ssssssss", "eeeeeeee"], NUVEM_S, NUVEM_E, NUVEM_E),
    ]
    for dy, ox, bolha, topo, baixo, fundo in fileiras:
        for y in range(y0 + dy + len(bolha) - 1, VH):
            for x in range(VW):
                g.put(x, y, fundo)
        for x0 in range(-8, VW + 8, 8):
            for i, linha in enumerate(bolha):
                for dx, ch in enumerate(linha):
                    cor = {"#": topo, "s": baixo if topo == NUVEM else topo, "e": baixo}.get(ch)
                    if cor:
                        g.put(x0 + ox + dx, y0 + dy + i, cor)


def vista(andar):
    g = Grade(VW, VH)
    if andar == 0:
        _nuvem_faixa(g, 5, [
            "...............##.......",
            ".............######.....",
            "...........##########...",
            "............ssssssss....",
        ])
        _serra(g, [(-2, 26), (4, 19), (10, 25), (16, 17), (25, 26)], 30, neve_min=19)
        alt = [26 + int(round(1.5 * math.sin(x * 0.5) + math.sin(x * 0.23 + 1))) for x in range(VW)]
        _morro(g, alt, VERDE)
        for x, y in ((3, alt[3]), (4, alt[4]), (17, alt[17]), (18, alt[18])):
            g.put(x, y, VERDE_E)
            g.put(x, y - 1, VERDE_E)
        alt2 = [33 - int(round(3.2 * math.sin((x - 1) / 23.0 * math.pi))) for x in range(VW)]
        _morro(g, alt2, VERDE_E, crista=VERDE, contorno=VERDE_C)
        _arvore(g, 17, alt2[17] - 4)
    elif andar == 1:
        _nuvem_faixa(g, 9, [
            "....##..................",
            "..######.......###......",
            ".#########...######.....",
            "..sssssss.....ssss......",
        ])
        _serra(g, [(-2, 34), (5, 27), (11, 33), (17, 25), (25, 34)], 37, neve_min=27)
        alt = [35 + int(round(1.2 * math.sin(x * 0.45 + 0.5))) for x in range(VW)]
        _morro(g, alt, VERDE)
        # casinha bem ao longe (como em colinas_longe)
        bx = 14
        base = max(alt[bx:bx + 4]) + 1
        for x in range(bx, bx + 4):
            for y in range(base - 2, base):
                g.put(x, y, c("e8b796") if x < bx + 3 else c("c28569"))
        for x in range(bx - 1, bx + 5):
            g.put(x, base - 3, c("a22633"))
        g.put(bx + 1, base - 1, c("3e2731"))
        for x in (4, 5, 8, 20, 21):
            g.put(x, alt[x], VERDE_E)
        alt2 = [40 - int(round(1.6 * math.sin(x / 23.0 * math.pi * 1.5 + 0.3))) for x in range(VW)]
        _morro(g, alt2, VERDE_E, crista=VERDE, contorno=VERDE_C)
    elif andar == 2:
        _nuvem_faixa(g, 13, [
            "..........###...........",
            "........#######.........",
            "#.....###########......#",
            "##..#############s....##",
            "ss..sssssssssssss.....ss",
            "....................ss..",
        ])
        _serra(g, [(-3, 40), (3, 34), (8, 38), (14, 32), (20, 37), (27, 41)], 42, neve_min=34)
        alt = [39 + (x % 5 == 0) for x in range(VW)]
        _morro(g, alt, VERDE)
        for x in range(VW):
            g.put(x, 39, VERDE_L if x % 7 else VERDE)
    elif andar == 3:
        _nuvem_faixa(g, 9, [
            "................#####...",
            "..............#########.",
            "...............sssssss..",
        ])
        # cumes nevados furando o mar de nuvens
        _serra(g, [(-1, 33), (5, 20), (10, 29), (16, 23), (23, 33)], 34, neve_min=23)
        _mar_de_nuvens(g, 28)
    else:
        _nuvem_faixa(g, 11, [
            ".##..........#######....",
            "..s.............sss.....",
        ])
        _serra(g, [(12, 38), (17, 29), (23, 38)], 38, neve_min=29)
        _mar_de_nuvens(g, 34)
    return g


def confere_faixas(quadros):
    """A faixa de rolagem de cada andar emenda na horizontal (o codigo a desloca com volta)."""
    msgs = []
    for a, (y0, y1) in enumerate(FAIXAS):
        g = quadros[a]
        for y in range(y0, y1):
            esq, dir_ = g.get(0, y), g.get(VW - 1, y)
            # ok se a coluna 0 e a 23 nao criam degrau (mesma cor ou ambas vazias)
            if (esq is None) != (dir_ is None):
                msgs.append("andar %d linha %d: borda nao emenda" % (a, y))
            for x in range(VW):
                if g.get(x, y) not in (None, NUVEM, NUVEM_S):
                    msgs.append("andar %d linha %d: so nuvem pode rolar (x %d)" % (a, y, x))
                    break
        for x in range(VW):
            if g.get(x, y0 - 1) is not None or g.get(x, y1) is not None:
                msgs.append("andar %d: a faixa corta um desenho na borda (x %d)" % (a, x))
                break
    return msgs


# ================================================================== tileset de grama (escadas)
T = {h: c(h) for h in ("265c42", "193c3e", "63c74d", "3e8948", "733e39", "b86f50", "3e2731")}


def _hex(p):
    return "%02x%02x%02x" % p[:3]


def tileset():
    path = os.path.join(ARTE, "tileset_grama.png")
    sheet = Image.open(path).convert("RGBA")
    assert sheet.size == (64, 160), sheet.size
    novo = Image.new("RGBA", (64, 160), (0, 0, 0, 0))
    topo = sheet.crop((0, 0, 64, 144))
    d = topo.load()
    for y in range(144):
        for x in range(64):
            p = d[x, y]
            if p[3] and _hex(p) == "265c42":
                d[x, y] = T["193c3e"]
    novo.paste(topo, (0, 0))
    interior = sheet.crop((16, 48, 32, 64)).load()   # bloco 13 (terra)
    franja = sheet.crop((0, 64, 16, 80)).load()      # bloco 16: linhas 6-7 = a franja da grama
    blk = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    b = blk.load()
    for x in range(16):
        yt = 12 - 4 * (x // 4)       # topo do degrau (mesma conta da colisao em solids.gd)
        for y in range(yt, 16):
            dd = y - yt
            k = x % 4
            if dd == 0:
                cor = T["193c3e"]                      # contorno do topo
            elif dd < 4:
                if k == 0:
                    cor = T["193c3e"]                  # quina (espelho do degrau)
                elif dd == 3:
                    cor = T["3e8948"]                  # fio de sombra da grama
                elif k == 3 and dd == 1:
                    cor = T["265c42"]                  # sombra interna no canto do degrau
                else:
                    cor = T["63c74d"]
            elif dd < 6:
                # franja serrilhada copiada do bloco 16 (linha 6 e 7)
                p = franja[x, 6 + dd - 4]
                cor = p if p[3] else interior[x, y]
                if k == 0 and dd == 4:
                    cor = T["3e8948"]
            else:
                cor = interior[x, y]
            b[x, y] = cor
    novo.paste(blk, (0, 144))
    novo.paste(blk.transpose(Image.FLIP_LEFT_RIGHT), (16, 144))
    return novo


# ================================================================== conferencia
def distintos(imgs):
    vistos = []
    idx = []
    for im in imgs:
        b = im.tobytes()
        if b not in vistos:
            vistos.append(b)
        idx.append(vistos.index(b))
    return len(vistos), idx


def deslocados(imgs):
    """Pares de quadros que sao o mesmo desenho so deslocado (translacao inteira)."""
    formas = []
    for im in imgs:
        bb = im.getbbox()
        formas.append(im.crop(bb).tobytes() + bytes(str(bb[2] - bb[0]), "ascii") if bb else b"")
    pares = []
    for i in range(len(imgs)):
        for j in range(i + 1, len(imgs)):
            if formas[i] == formas[j] and imgs[i].tobytes() != imgs[j].tobytes():
                pares.append((i, j))
    return pares


def quadros_de(im, fw):
    return [im.crop((i * fw, 0, (i + 1) * fw, im.height)) for i in range(im.width // fw)]


def checa_paleta(nome, im):
    ruins = set()
    for p in im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata():
        if p[3] not in (0, 255):
            ruins.add(("alfa", p[3]))
        elif p[3] and p[:3] not in PAL:
            ruins.add(_hex(p))
    if ruins:
        print("  !! %s fora da regra: %s" % (nome, sorted(map(str, ruins))[:8]))
    return not ruins


def gif(nome, quadros, escala, fundo, dur):
    fr = []
    for q in quadros:
        bg = Image.new("RGBA", q.size, fundo)
        bg.alpha_composite(q)
        fr.append(bg.convert("RGB").resize((q.width * escala, q.height * escala), Image.NEAREST))
    fr[0].save(os.path.join(OUT, "revisao_11_%s.gif" % nome), save_all=True,
               append_images=fr[1:], duration=dur, loop=0, disposal=1)


def pecas():
    return {
        "fundo/sol": tira([sol(i) for i in range(N)]),
        "fundo/tocha": tira([tocha(i) for i in range(N)]),
        "fundo/bandeira": tira([bandeira(i) for i in range(N)]),
        "fundo/passaro": tira([passaro(i) for i in range(N)]),
        "fundo/janela_vista": tira([vista(a) for a in range(5)]),
        "tileset_grama": tileset(),
    }


QUADRO = {"fundo/sol": 48, "fundo/tocha": 16, "fundo/bandeira": 20, "fundo/passaro": 8,
          "fundo/janela_vista": 24}
ANIM = ("fundo/sol", "fundo/tocha", "fundo/bandeira", "fundo/passaro")


def previa(p):
    ceu = (0, 153, 219, 255)
    parede = (38, 43, 68, 255)
    W = 1600
    linhas = []
    # sol (2x), tocha (4x), bandeira (4x), passaro (6x)
    for nome, esc, bg in (("fundo/sol", 2, ceu), ("fundo/tocha", 5, parede),
                          ("fundo/bandeira", 4, parede), ("fundo/passaro", 10, ceu)):
        im = p[nome]
        fw = QUADRO[nome]
        q = quadros_de(im, fw)
        sep = 2
        lin = Image.new("RGBA", ((fw + sep) * len(q), im.height), bg)
        for i, fr in enumerate(q):
            lin.alpha_composite(fr, (i * (fw + sep), 0))
        lin = lin.resize((lin.width * esc, lin.height * esc), Image.NEAREST)
        linhas.append(lin)
    # vista da janela: cada andar com o ceu de dia atras e a moldura da janela por cima
    jan = Image.open(os.path.join(FUNDO, "janela.png")).convert("RGBA")
    vis = Image.new("RGBA", (5 * 44, 60), parede)
    for a in range(5):
        ox = a * 44 + 2
        fr = p["fundo/janela_vista"].crop((a * 24, 0, a * 24 + 24, 46))
        sky = Image.new("RGBA", (24, 46), (0, 0, 0, 0))
        for y in range(46):
            for x in range(24):
                sky.putpixel((x, y), (0, 153, 219, 255) if y < 22 else (44, 232, 245, 255))
        sky.alpha_composite(fr)
        vis.alpha_composite(sky, (ox + 6, 2 + 8))
        vis.alpha_composite(jan, (ox, 2))
    vis = vis.resize((vis.width * 4, vis.height * 4), Image.NEAREST)
    linhas.append(vis)
    vista_cru = p["fundo/janela_vista"]
    cru = Image.new("RGBA", (vista_cru.width + 8, 46), (0, 153, 219, 255))
    cru.alpha_composite(vista_cru, (0, 0))
    linhas.append(cru.resize((cru.width * 4, cru.height * 4), Image.NEAREST))
    # tileset: folha + cena com escadas
    ts = p["tileset_grama"]
    cena = Image.new("RGBA", (160, 64), ceu)
    lay = {(0, 3): 5, (1, 3): 5, (2, 3): 36, (3, 2): 36, (4, 1): 36, (5, 1): 5, (6, 1): 37,
           (7, 2): 37, (8, 3): 37, (9, 3): 5}
    for (tx, ty), t in lay.items():
        cena.alpha_composite(ts.crop(((t % 4) * 16, (t // 4) * 16, (t % 4) * 16 + 16,
                                      (t // 4) * 16 + 16)), (tx * 16, ty * 16))
        for yy in range(ty + 1, 4):
            cena.alpha_composite(ts.crop((16, 48, 32, 64)), (tx * 16, yy * 16))
    folha = Image.new("RGBA", (64 + 8 + 160, 160), ceu)
    folha.alpha_composite(ts, (0, 0))
    folha.alpha_composite(cena, (72, 0))
    linhas.append(folha.resize((folha.width * 5, folha.height * 5), Image.NEAREST))
    H = sum(l.height + 12 for l in linhas)
    out = Image.new("RGBA", (max(W, max(l.width for l in linhas)), H), (90, 90, 90, 255))
    y = 0
    for l in linhas:
        out.alpha_composite(l, (0, y))
        y += l.height + 12
    out.save(os.path.join(OUT, "revisao_11.png"))
    gif("sol", quadros_de(p["fundo/sol"], 48), 4, ceu, 220)
    gif("tocha", quadros_de(p["fundo/tocha"], 16), 8, parede, 80)
    gif("bandeira", quadros_de(p["fundo/bandeira"], 20), 6, parede, 125)
    gif("passaro", quadros_de(p["fundo/passaro"], 8), 12, ceu, 62)


def main():
    p = pecas()
    ok = True
    for nome, im in p.items():
        ok &= checa_paleta(nome, im)
        if nome in ANIM:
            q = quadros_de(im, QUADRO[nome])
            n, idx = distintos(q)
            des = deslocados(q)
            print("%-20s %dx%d  %d distintos %s%s" % (nome, im.width, im.height, n, idx,
                                                     ("  deslocados: %s" % des) if des else ""))
            ok &= n == N and not des
        else:
            print("%-20s %dx%d" % (nome, im.width, im.height))
    for m in confere_faixas([vista(a) for a in range(5)]):
        print("  !!", m)
    previa(p)
    print("previa: tools/arte/saida/revisao_11.png (+ revisao_11_*.gif)")
    if "--salvar" in sys.argv:
        if not ok:
            print("NAO gravei: corrija os avisos acima")
            return
        for nome, im in p.items():
            dest = os.path.join(ARTE, nome + ".png")
            im.save(dest)
            print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
