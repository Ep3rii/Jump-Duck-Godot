"""Revisao de arte, lote 34: DECORACAO DA TORRE (enche a Escadaria e o Vento Forte, fase6/fase7).

Pecas novas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255; as animadas tem 16
quadros DISTINTOS). Nada colide: e tudo enfeite de scripts/cenario/decoracao.gd (tipos 24..36). Ancora:
CHAO = origem no meio da base (a ultima linha, o contorno, assenta no chao); PAREDE/TETO = origem
no meio da borda de cima (o ponto onde a peca fica presa); TEIA = origem no canto de cima.

  cenario/estante.png        32x48  x2 estatico   estante de livros (madeira 733e39/b86f50,
                             lombadas coloridas, frascos e livros deitados; 2 arrumacoes,
                             escolhidas pela posicao). CHAO. Contorno 3e2731.
  cenario/barril.png         16x18  x2 estatico   barril em pe com aros de ferro; o 2o tem a
                             coroa do Rei pintada. CHAO. Contorno 3e2731.
  cenario/barris_pilha.png   40x32  x1 estatico   tres barris deitados (fundos redondos com aro,
                             tabuas e batoque) com calcos. CHAO. Contorno 3e2731.
  cenario/armadura.png       30x46  x16 anim      armadura de pe num pedestal, com tabardo do Rei
                             e alabarda; a pluma do elmo e a flamula da alabarda balancam no
                             vento da torre (fases diferentes). CHAO (o meio da base e o meio do
                             pedestal, x 12 do quadro). Contorno 181425.
  cenario/correntes.png      24x48  x16 anim      duas correntes que balancam como pendulo (uma
                             com gancho, outra com argola), presas no alto. TETO.
  cenario/corrente_elo.png   24x16  x1 estatico   trecho reto das mesmas duas correntes (repete
                             para cima: correntes mais longas). Contorno 181425.
  cenario/tapecaria.png      24x56  x16 anim      tapecaria longa do Rei (carmim com borda de ouro,
                             gaviao coroado, losangos e franja com borlas) ondulando no vento.
                             PAREDE (o meio da vara). Contorno 3e2731.
  cenario/caixotes.png       32x32  x2 estatico   caixotes de fundo empilhados (madeira escura, com
                             tabuas deitadas e cantoneiras de ferro: NAO e a caixa de pegar, que e
                             clara com X). CHAO. Contorno 3e2731.
  cenario/retrato_rei.png    24x30  x1 estatico   retrato do Rei Gaviao (de perfil, coroa e capa
                             vermelha) em moldura de ouro, pendurado num prego por um arame.
                             PAREDE (o prego, x 12 y 0). Contorno 3e2731.
  cenario/janela_grade.png   24x32  x16 anim      janela em arco com grade de ferro: ceu da noite
                             com lua, estrelas piscando e uma nuvem passando. PAREDE. Contorno
                             181425. Solta uma luz fria fraca (decoracao.gd luzes()).
  cenario/teia.png           32x32  x16 anim, 2 linhas: linha 0 = canto de cima a ESQUERDA
                             (origem no canto de cima a esquerda), linha 1 = espelhada (canto de
                             cima a direita, origem no canto de cima a direita). Fios 8b9bb4/
                             c0cbdc com uma gota de orvalho correndo pelo fio e uma aranha que
                             desce e sobe. Sem contorno nos fios (familia None, como efeito).
  cenario/velas.png          16x16  x16 anim      tres velas de alturas diferentes com cera
                             escorrida e chamas que tremem cada uma num tempo. CHAO. Contorno
                             3e2731. Acende o escuro (luzes()).
  cenario/candelabro.png     18x40  x16 anim      candelabro de ferro de pe com tres velas. CHAO.
                             Contorno 181425. Acende o escuro (luzes()).
  cenario/escudo.png         28x28  x3 estatico   escudo de parede com duas espadas cruzadas atras
                             (3 brasoes: gaviao do Rei, cruz, faixa), escolhido pela posicao.
                             PAREDE (o meio do topo da peca). Contorno 181425.

Uso: python tools/arte/revisao_34_torre_decor.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_34_torre_decor.png (+ _quadros.png)
  --salvar: grava os PNGs acima (so se paleta, alfa e quadros distintos passarem).
"""
import math
import os
import random
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO, CONTORNO_PEDRA, contorna  # noqa: E402
from pixelkit.paleta import ENDESGA32  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

N = 16
TAU = 2 * math.pi
PAL = set(ENDESGA32)


def c(h):
    t = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert t in PAL, h
    return t + (255,)


CONT = c(CONTORNO)          # madeira, pano, objetos
CONT_P = c(CONTORNO_PEDRA)  # ferro e pedra da torre
# madeira
MAD_CLARA, MAD_LUZ, MAD, MAD_ESC = c("e4a672"), c("b86f50"), c("733e39"), c("3e2731")
MAD_MEIO = c("c28569")
# ferro
FER_BRILHO, FER_LUZ, FER, FER_ESC, FER_PRETO = c("c0cbdc"), c("8b9bb4"), c("5a6988"), c("3a4466"), c("262b44")
NOITE = c("181425")
BRANCO = c("ffffff")
# pano e ouro
VERM_LUZ, VERM, VERM_ESC = c("f6757a"), c("e43b44"), c("a22633")
ROXO, ROXO_LUZ = c("68386c"), c("b55088")
OURO_LUZ, OURO, OURO_ESC, OURO_SOMBRA = c("fee761"), c("feae34"), c("f77622"), c("be4a2f")
CREME, PELE = c("ead4aa"), c("e8b796")
AZUL_ESC, AZUL, AZUL_LUZ = c("124e89"), c("0099db"), c("2ce8f5")
VERDE_ESC, VERDE, VERDE_LUZ = c("265c42"), c("3e8948"), c("63c74d")


class G:
    """Grade de pixels (None = vazio)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[None] * w for _ in range(h)]

    def put(self, x, y, cor):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = cor

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.p[y][x]
        return None

    def rect(self, x0, y0, x1, y1, cor):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, cor)

    def linha(self, x0, y0, x1, y1, cor):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(n) + 1):
            t = i / n
            self.put(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, cor)

    def mapa(self, x0, y0, linhas, cores):
        for j, lin in enumerate(linhas):
            for i, ch in enumerate(lin):
                if ch in cores:
                    self.put(x0 + i, y0 + j, cores[ch])

    def contorna(self, cor, **kw):
        contorna(self.p, cor, **kw)
        return self

    def espelha(self):
        g = G(self.w, self.h)
        g.p = [list(reversed(r)) for r in self.p]
        return g

    def img(self):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        px = im.load()
        for y in range(self.h):
            for x in range(self.w):
                if self.p[y][x] is not None:
                    px[x, y] = self.p[y][x]
        return im

    def chave(self):
        return tuple(tuple(r) for r in self.p)


def rampa(g, spans, cores):
    """Volume com luz da esquerda: cada linha y -> (x0, x1) pintada de cores[0] (lado claro)
    ate cores[-1] (lado da sombra) pela posicao na linha."""
    n = len(cores)
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            t = (x - x0 + 0.5) / float(x1 - x0 + 1)
            k = min(n - 1, int(t * n * 0.999)) if n > 2 else (0 if t < 0.6 else 1)
            if x1 - x0 >= 3 and x == x0:
                k = 0
            g.put(x, y, cores[k])


# ======================================================================= ESTANTE
LIVROS = [(VERM_LUZ, VERM, VERM_ESC), (AZUL, AZUL_ESC, FER_PRETO), (VERDE_LUZ, VERDE, VERDE_ESC),
          (OURO, OURO_ESC, OURO_SOMBRA), (ROXO_LUZ, ROXO, MAD_ESC), (CREME, MAD_CLARA, MAD_MEIO),
          (MAD_MEIO, MAD_LUZ, MAD)]


def _prateleira(g, rnd, y0, y1):
    x = 4
    while x <= 27:
        sorte = rnd.random()
        sobra = 27 - x + 1
        if sorte < 0.07 and sobra >= 2:          # vao
            x += rnd.choice((1, 2))
            continue
        if sorte < 0.17 and sobra >= 7:          # livros deitados
            w = rnd.choice((5, 6))
            y = y1
            for k in range(rnd.choice((2, 3))):
                cl, cb, ce = rnd.choice(LIVROS)
                g.rect(x, y - 1, x + w - 1, y, cb)
                g.rect(x, y - 1, x + w - 1, y - 1, cl)
                g.put(x + w - 1, y, ce)
                g.put(x, y, CREME)  # paginas na ponta
                y -= 2
                x0 = x
            x = x0 + w
            continue
        if sorte < 0.23 and sobra >= 3:          # frasco de vidro
            cor = rnd.choice((AZUL, VERDE_LUZ, VERM))
            g.rect(x, y1 - 3, x + 2, y1, cor)
            g.put(x, y1 - 3, AZUL_LUZ if cor == AZUL else BRANCO)
            g.put(x + 2, y1 - 1, FER_PRETO)
            g.put(x + 1, y1 - 4, MAD_MEIO)        # rolha
            g.put(x + 1, y1 - 5, MAD)
            x += 3
            continue
        w = 3 if (sorte > 0.8 and sobra >= 3) else min(2, sobra)
        alto = rnd.randint(max(4, (y1 - y0 + 1) - 3), y1 - y0 + 1)
        cl, cb, ce = rnd.choice(LIVROS)
        topo = y1 - alto + 1
        for i in range(w):
            cor = (cl, cb, ce)[0 if i == 0 else (2 if i == w - 1 and w == 3 else 1)]
            for y in range(topo, y1 + 1):
                g.put(x + i, y, cor)
        if rnd.random() < 0.5:                   # faixa do titulo
            for i in range(w):
                g.put(x + i, topo + 2, OURO if cb != OURO_ESC else CREME)
        if rnd.random() < 0.3:
            for i in range(w):
                g.put(x + i, y1 - 1, ce)
        x += w


def estante(var):
    g = G(32, 48)
    rnd = random.Random(3400 + var * 77)
    g.rect(4, 4, 27, 43, MAD_ESC)                 # fundo da estante (sombra)
    g.rect(1, 1, 30, 1, MAD_LUZ)                  # cornija
    g.rect(1, 2, 30, 2, MAD)
    g.rect(2, 3, 29, 3, MAD_ESC)
    g.put(1, 2, MAD_LUZ)
    for y in range(3, 44):                        # montantes
        g.put(2, y, MAD_LUZ)
        g.put(3, y, MAD)
        g.put(28, y, MAD_LUZ)
        g.put(29, y, MAD)
    for y0, y1 in ((4, 13), (16, 24), (27, 35)):
        _prateleira(g, rnd, y0, y1)
    for y in (14, 25, 36):                        # tabuas das prateleiras
        g.rect(4, y, 27, y, MAD_LUZ)
        g.rect(4, y + 1, 27, y + 1, MAD)
        g.put(4, y + 1, MAD_ESC)
    # armario de baixo: duas portas com almofada e puxadores
    g.rect(4, 38, 27, 43, MAD)
    for xa, xb in ((5, 14), (17, 26)):
        g.rect(xa, 38, xb, 38, MAD_LUZ)
        g.rect(xa + 1, 39, xb - 1, 42, MAD_ESC)
        g.rect(xa + 2, 40, xb - 2, 41, MAD)
        g.put(xa + 1, 39, MAD)
    g.put(15, 40, OURO)
    g.put(16, 40, OURO)
    g.rect(1, 44, 30, 44, MAD_LUZ)                # rodape
    g.rect(1, 45, 30, 46, MAD)
    g.rect(2, 46, 29, 46, MAD_ESC)
    if var == 1:  # vela apagada em cima da estante (quebra a linha reta da cornija)
        pass
    return g.contorna(CONT)


# ======================================================================= BARRIS
def _corpo_barril(g, x0, y0, w, h):
    """Barril em pe ocupando [x0, x0+w) x [y0, y0+h)."""
    cx = x0 + w / 2.0
    for y in range(y0 + 2, y0 + h):
        t = (y - y0 - 1) / float(h - 2)
        hw = w / 2.0 - 1.4 + 1.4 * math.sin(math.pi * t)
        xa, xb = int(round(cx - hw)), int(round(cx + hw)) - 1
        for x in range(xa, xb + 1):
            u = (x - xa + 0.5) / float(xb - xa + 1)
            cor = MAD_MEIO if 0.18 < u < 0.38 else (MAD if u > 0.68 else MAD_LUZ)
            if u > 0.9:
                cor = MAD_ESC
            g.put(x, y, cor)
    for x in (x0 + 4, x0 + w - 5):                # juntas das aduelas
        for y in range(y0 + 3, y0 + h - 1):
            if g.get(x, y) in (MAD_LUZ, MAD_MEIO):
                g.put(x, y, MAD)
    for ya in (y0 + 4, y0 + h - 4):               # aros de ferro
        for y in (ya, ya + 1):
            linha = [x for x in range(g.w) if g.get(x, y) is not None and x0 <= x < x0 + w]
            if not linha:
                continue
            a, b = min(linha), max(linha)
            for x in range(a, b + 1):
                u = (x - a) / float(max(1, b - a))
                cor = FER_LUZ if u < 0.3 else (FER if u < 0.75 else FER_ESC)
                g.put(x, y, FER_PRETO if y == ya + 1 and u > 0.75 else cor)
    # tampa vista de cima: borda e o fundo escuro
    g.rect(int(cx - w / 2.0 + 2), y0 + 1, int(cx + w / 2.0 - 3), y0 + 1, MAD_LUZ)
    g.rect(int(cx - w / 2.0 + 1), y0 + 2, int(cx + w / 2.0 - 2), y0 + 2, MAD)
    g.rect(int(cx - w / 2.0 + 3), y0 + 2, int(cx + w / 2.0 - 4), y0 + 2, MAD_ESC)


def barril(var):
    g = G(16, 18)
    _corpo_barril(g, 1, 0, 14, 17)
    if var == 1:  # coroa do Rei pintada no meio
        g.mapa(5, 8, ["o.o.o", "ooooo", "OOOOO"], {"o": OURO, "O": OURO_ESC})
    return g.contorna(CONT)


def _fundo_barril(g, cx, cy, r):
    for y in range(int(cy - r) - 1, int(cy + r) + 2):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d > r:
                continue
            if d > r - 1.5:                       # aro de ferro (luz em cima a esquerda)
                k = dx + dy
                cor = FER_LUZ if k < -r * 0.5 else (FER if k < r * 0.55 else FER_ESC)
            else:                                 # tabuas deitadas
                banda = int((y - (cy - r)) // 3)
                cor = MAD_MEIO if banda % 2 else MAD_LUZ
                if int(y - (cy - r)) % 3 == 0:
                    cor = MAD
                if dx + dy > r * 0.55:
                    cor = MAD if cor != MAD else MAD_ESC
            g.put(x, y, cor)
    g.put(int(cx), int(cy), MAD_ESC)             # batoque
    g.put(int(cx) - 1, int(cy), MAD_ESC)


def barris_pilha():
    g = G(40, 32)
    _fundo_barril(g, 19.5, 9.0, 7.5)
    _fundo_barril(g, 10.5, 23.0, 7.5)
    _fundo_barril(g, 29.5, 23.0, 7.5)
    for xs in ((1, 2, 3), (36, 37, 38)):          # calcos de madeira
        for k, x in enumerate(xs):
            alto = k + 1 if xs[0] == 1 else 3 - k
            for y in range(31 - alto, 31):
                g.put(x, y, MAD_LUZ if y == 31 - alto else MAD)
    return g.contorna(CONT)


# ======================================================================= ARMADURA
ARM_W, ARM_H, ARM_CX = 30, 46, 12
METAL = (FER_BRILHO, FER_LUZ, FER, FER_ESC)


def armadura(f):
    g = G(ARM_W, ARM_H)
    p = TAU * f / N
    # pedestal de madeira
    g.rect(3, 41, 21, 41, MAD_LUZ)
    g.rect(4, 42, 20, 44, MAD)
    g.rect(4, 44, 20, 44, MAD_ESC)
    g.put(4, 42, MAD_LUZ)
    # alabarda (atras do braco direito): haste, lamina, ponta e esporao
    for y in range(3, 41):
        g.put(23, y, MAD_LUZ if y % 5 else MAD)
    g.mapa(19, 1, ["....a.", "....b.", "..abbc", ".abbcd", "abbbcd", "abbbcd", ".abbc.",
                   "..bc..", "...d.."], {"a": FER_BRILHO, "b": FER_LUZ, "c": FER, "d": FER_ESC})
    g.put(24, 6, FER)
    g.put(25, 6, FER_ESC)
    # flamula presa na haste, abaixo da lamina: onda que corre ate a ponta (bifurcada)
    for i in range(6):
        u = i / 5.0
        dy = int(round(1.6 * u * math.sin(p - i * 0.95)))
        alto = 3 if i < 4 else 2
        for k in range(alto):
            if i == 5 and k == 1 - (f // 4) % 2:
                continue                          # o rabo bifurcado abre e fecha
            g.put(24 + i, 11 + dy + k, VERM if k == 0 else VERM_ESC)
    # pernas e escarpes
    for xa, xb in ((7, 10), (14, 17)):
        rampa(g, {y: (xa, xb) for y in range(28, 39)}, METAL)
        rampa(g, {31: (xa - 1, xb + 1) if xa == 7 else (xa, xb + 1)}, METAL)  # joelheira
        g.put(xa + 1, 31, FER_BRILHO)
        rampa(g, {39: (xa - 1, xb), 40: (xa - 1, xb + 1)}, (FER_LUZ, FER, FER_ESC))
    # saiote de placas
    rampa(g, {24: (7, 17), 25: (7, 17), 26: (6, 18), 27: (6, 18)}, METAL)
    for x in range(6, 19):
        if g.get(x, 25) is not None:
            g.put(x, 25, FER_ESC)
    # peito
    rampa(g, {15: (8, 16), 16: (7, 17), 17: (7, 17), 18: (7, 17), 19: (7, 17), 20: (7, 17),
              21: (7, 17), 22: (8, 16), 23: (8, 16)}, METAL)
    # tabardo do Rei no meio do peito, com o gaviao de ouro
    for y in range(17, 28):
        g.put(11, y, VERM)
        g.put(12, y, VERM)
        g.put(13, y, VERM_ESC)
    g.put(12, 20, OURO)
    g.put(11, 21, OURO)
    g.put(13, 21, OURO_ESC)
    g.put(12, 21, OURO)
    g.put(12, 22, OURO_ESC)
    g.put(11, 27, VERM_ESC)
    g.put(13, 27, VERM_ESC)
    # bracos e manoplas (a direita segura a haste)
    rampa(g, {y: (4, 6) for y in range(18, 26)}, (FER_LUZ, FER, FER_ESC))
    rampa(g, {y: (18, 20) for y in range(18, 26)}, (FER_LUZ, FER, FER_ESC))
    rampa(g, {26: (4, 6), 27: (4, 6)}, (FER, FER_ESC, FER_PRETO))
    rampa(g, {26: (18, 22), 27: (18, 22)}, (FER, FER, FER_ESC))
    g.put(23, 26, FER_ESC)
    g.put(23, 27, FER_PRETO)
    # ombreiras por cima
    rampa(g, {15: (5, 9), 16: (4, 9), 17: (4, 8)}, METAL)
    rampa(g, {15: (15, 19), 16: (15, 20), 17: (16, 20)}, METAL)
    g.put(5, 15, FER_BRILHO)
    # gorjal e elmo com a viseira
    rampa(g, {14: (10, 14)}, (FER, FER_ESC, FER_PRETO))
    rampa(g, {7: (10, 14), 8: (9, 15), 9: (9, 15), 10: (9, 15), 11: (9, 15), 12: (9, 15),
              13: (10, 14)}, METAL)
    for x in range(10, 15):
        g.put(x, 10, NOITE)
    g.put(11, 12, FER_PRETO)
    g.put(13, 12, FER_PRETO)
    g.put(12, 6, OURO)                            # bocal da pluma
    # pluma vermelha: sobe do bocal e cai para tras (esquerda); a ponta balanca mais que o meio
    pts = [(12, 5), (12, 4), (11, 3), (11, 2), (10, 1), (9, 1), (8, 2), (7, 3), (7, 4), (6, 5)]
    for k, (x, y) in enumerate(pts):
        u = k / 9.0
        dx = int(round(1.6 * u * u * math.sin(p + 0.4) + 0.7 * u * math.sin(2 * p - 1.1)))
        dy = int(round(0.9 * u * u * math.sin(p - 1.2))) if k > 5 else 0
        cor = VERM_LUZ if k < 3 else (VERM if k < 7 else VERM_ESC)
        g.put(x + dx, y + dy, cor)
        if 1 <= k <= 7:
            g.put(x + dx, y + dy + 1, VERM if k < 5 else VERM_ESC)
    return g.contorna(CONT_P)


# ======================================================================= CORRENTES
COR_X = (7, 17)       # onde cada corrente fica presa (x do quadro)
COR_COMP = (40, 28)   # comprimento ate o gancho / a argola


def _elo(s):
    """Desenho da corrente na posicao s (ao longo dela): 'O' = elo de frente (aberto no meio),
    '|' = elo de lado. Periodo de 8 px."""
    q = s % 8
    if q < 4:
        return "O", q
    return "|", q - 4


def _corrente(g, x0, comp, ang, ponta):
    sx, sy = math.sin(ang), math.cos(ang)
    fim = (x0, 0)
    for s in range(comp):
        x, y = x0 + s * sx, s * sy
        tipo, q = _elo(s)
        if tipo == "O":
            if q in (0, 3):
                g.put(x, y, FER_LUZ)
            else:
                g.put(x - 1, y, FER_LUZ)
                g.put(x + 1, y, FER_ESC)
        else:
            g.put(x, y, FER if q in (1, 2) else FER_ESC)
        fim = (x, y)
    x, y = fim
    if ponta == "gancho":
        g.put(x, y + 1, FER_LUZ)
        g.put(x, y + 2, FER_LUZ)
        g.put(x, y + 3, FER)
        g.put(x + 1, y + 4, FER)
        g.put(x + 2, y + 3, FER_ESC)
        g.put(x + 2, y + 2, FER_BRILHO)
    else:
        for a in range(12):
            t = TAU * a / 12
            g.put(x + 2.2 * math.sin(t), y + 3 - 2.2 * math.cos(t), FER_LUZ if math.sin(t) < 0.3 else FER_ESC)


def correntes(f):
    g = G(24, 48)
    p = TAU * f / N
    _corrente(g, COR_X[0], COR_COMP[0], 0.08 * math.sin(p), "gancho")
    _corrente(g, COR_X[1], COR_COMP[1], 0.095 * math.sin(p + 1.9), "argola")
    return g.contorna(CONT_P)


def corrente_elo():
    g = G(24, 16)
    for x0 in COR_X:
        for s in range(16):
            tipo, q = _elo(s)
            if tipo == "O":
                if q in (0, 3):
                    g.put(x0, s, FER_LUZ)
                else:
                    g.put(x0 - 1, s, FER_LUZ)
                    g.put(x0 + 1, s, FER_ESC)
            else:
                g.put(x0, s, FER if q in (1, 2) else FER_ESC)
    # o contorno do trecho reto emenda com o vizinho em cima e embaixo: so dos lados
    viz = [(x, y) for y in range(16) for x in range(24) if g.get(x, y) is not None]
    for x, y in viz:
        for dx in (-1, 1):
            if g.get(x + dx, y) is None:
                g.put(x + dx, y, CONT_P)
    for x, y in viz:  # meio do elo de frente (buraco) fica escuro, como no animado
        pass
    return g


# ======================================================================= TAPECARIA
GAVIAO = ["...o.o.o...", "...ooooo...", "....OOO....", "....OOO....", "#...OOO...#",
          "##..OOO..##", "###OOOOO###", ".#########.", "..#######..", "....###....",
          "...##.##...", "..##...##.."]


def tapecaria(f):
    g = G(24, 56)
    p = TAU * f / N
    alto = 44                                     # pano ate a franja (v 0..43)
    for v in range(alto + 6):
        u_ = v / float(alto + 5)
        dx = int(round(2.0 * u_ ** 1.5 * math.sin(p - v * 0.16) + 0.6 * u_ * math.sin(2 * p + v * 0.1)))
        y = 3 + v
        for u in range(18):
            x = 3 + u + dx
            if v >= alto:                         # tres pontas com borla
                k = v - alto
                centros = (2.5, 8.5, 14.5)
                meio = min(centros, key=lambda cc: abs(u - cc))
                if abs(u + 0.5 - (meio + 0.5)) > 3 - k * 0.75:
                    continue
                cor = VERM_ESC if k < 3 else OURO
                if k == 0:
                    cor = OURO
                g.put(x, y, cor)
                continue
            cor = VERM_ESC
            if u in (1, 16) or v in (1, alto - 2):
                cor = OURO
            elif u in (0, 17) or v in (0, alto - 1):
                cor = ROXO
            elif 22 <= v <= 38 and ((u + v) % 6 == 0 or (u - v) % 6 == 0):
                cor = VERM
            elif v == 20 or v == 40:
                cor = OURO_ESC
            if u == 16 and cor == OURO:
                cor = OURO_ESC
            g.put(x, y, cor)
        if 4 <= v < 4 + len(GAVIAO):              # gaviao coroado
            lin = GAVIAO[v - 4]
            for i, ch in enumerate(lin):
                if ch != ".":
                    cor = OURO_LUZ if (ch == "o" or i < 5) else OURO
                    if ch == "O":
                        cor = OURO_ESC if i > 5 else OURO
                    g.put(3 + 3 + i + dx, y, cor)
    g.contorna(CONT)
    # vara com as pontas de ouro (por cima, presa na parede)
    for x in range(1, 23):
        g.put(x, 1, MAD_LUZ)
        g.put(x, 2, MAD)
    for x in (0, 23):
        g.put(x, 1, OURO_LUZ)
        g.put(x, 2, OURO_ESC)
    g.put(1, 0, OURO)
    g.put(22, 0, OURO)
    for x in range(24):
        if g.get(x, 0) is None:
            g.put(x, 0, CONT if x in (0, 2, 21, 23) or 2 <= x <= 21 else None)
        if g.get(x, 3) is None:
            g.put(x, 3, CONT)
    return g


# ======================================================================= CAIXOTES
def _caixote(g, x0, y0, w, h, marca):
    g.rect(x0, y0, x0 + w - 1, y0 + h - 1, MAD)
    for y in range(y0 + 1, y0 + h - 1):          # tabuas deitadas
        if (y - y0) % 3 == 0:
            g.rect(x0 + 1, y, x0 + w - 2, y, MAD_ESC)
        elif (y - y0) % 3 == 1:
            g.rect(x0 + 2, y, x0 + w - 3, y, MAD_LUZ)
    g.rect(x0, y0, x0 + w - 1, y0, MAD_LUZ)       # aresta de cima
    g.rect(x0, y0, x0, y0 + h - 1, MAD_LUZ)
    g.rect(x0 + w - 1, y0, x0 + w - 1, y0 + h - 1, MAD_ESC)
    g.rect(x0, y0 + h - 1, x0 + w - 1, y0 + h - 1, MAD_ESC)
    for cx, cy in ((x0, y0), (x0 + w - 2, y0), (x0, y0 + h - 2), (x0 + w - 2, y0 + h - 2)):
        g.rect(cx, cy, cx + 1, cy + 1, FER)       # cantoneiras
        g.put(cx, cy, FER_LUZ)
    if marca:                                     # marca de tinta (a coroa do Rei, apagada)
        mx, my = x0 + w // 2 - 2, y0 + h // 2 - 1
        g.mapa(mx, my, ["o.o.o", "ooooo"], {"o": MAD_MEIO})


def caixotes(var):
    g = G(32, 32)
    if var == 0:
        _caixote(g, 1, 17, 15, 14, True)
        _caixote(g, 16, 19, 14, 12, False)
        _caixote(g, 6, 5, 13, 12, False)
    else:
        _caixote(g, 1, 13, 18, 18, True)
        _caixote(g, 19, 22, 11, 9, False)
        _caixote(g, 20, 13, 9, 9, False)
    return g.contorna(CONT)


# ======================================================================= RETRATO DO REI
RETRATO = [
    "................",
    "......c.c.c.....",
    "......cCcCc.....",
    "......ccccc.....",
    ".....hHHHHHh....",
    "....hHHHLLLHb...",
    "....hHHHewLLbb..",
    "....hHHHLLLLbBB.",
    "....hhHHHLLLbB..",
    ".....hhHHLLL.B..",
    ".....hhHHpLL....",
    "....rhhHppppr...",
    "...rrrhpppppprr.",
    "..rrrrrppppprrr.",
    ".rrRrrrrpppprrRr",
    "rrrRrrrrpcpprrrR",
    "rrrrRrrrrpprrrrr",
    "rrrrrrrrrrrrrrrr",
]


def retrato_rei():
    g = G(24, 30)
    # moldura de ouro (luz em cima/esquerda) com o canto claro
    g.rect(1, 4, 22, 28, OURO)
    g.rect(21, 4, 22, 28, OURO_ESC)
    g.rect(1, 27, 22, 28, OURO_ESC)
    g.rect(1, 4, 22, 4, OURO_LUZ)
    g.rect(1, 4, 1, 28, OURO_LUZ)
    g.rect(3, 6, 20, 25, OURO_SOMBRA)            # chanfro de dentro
    # tela: fundo azul com cantos escuros e o retrato
    g.rect(4, 7, 19, 24, AZUL_ESC)
    for x, y in ((4, 7), (5, 7), (4, 8), (19, 7), (18, 7), (19, 8)):
        g.put(x, y, FER_PRETO)
    g.mapa(4, 7, RETRATO, {"c": OURO, "C": OURO_LUZ, "h": MAD, "H": MAD_LUZ, "L": MAD_CLARA,
                           "e": NOITE, "w": BRANCO, "b": OURO, "B": OURO_ESC, "p": CREME,
                           "r": VERM, "R": VERM_ESC})
    for x, y in ((2, 5), (21, 5), (2, 27), (21, 27)):   # rosetas nos cantos
        g.put(x, y, OURO_LUZ)
    g.rect(9, 26, 14, 27, CREME)                  # plaquinha
    g.put(10, 26, MAD)
    g.put(12, 26, MAD)
    g.put(13, 27, MAD)
    g.contorna(CONT)
    # arame do prego aos cantos de cima (sem contorno) e o prego
    g.linha(12, 0, 4, 3, FER_LUZ)
    g.linha(12, 0, 19, 3, FER_LUZ)
    g.put(12, 0, FER_ESC)
    return g


# ======================================================================= JANELA COM GRADE
JAN_W, JAN_H = 24, 32
JAN_CX, JAN_CY = 11.5, 11.0
ESTRELAS = [(8, 9, 0), (14, 11, 5), (10, 16, 9), (7, 21, 3), (16, 19, 12), (12, 24, 7), (15, 6, 10)]


def _vao(x, y):
    """Dentro do vao (abertura) da janela?"""
    if not (6 <= x <= 17 and 5 <= y <= 26):
        return False
    if y < JAN_CY:
        return math.hypot(x + 0.5 - JAN_CX - 0.5, y + 0.5 - JAN_CY) <= 6.2
    return True


def janela_grade(f):
    g = G(JAN_W, JAN_H)
    # pedra clara em arco (as aduelas no alto, blocos dos lados), como a pedra dos degraus
    for y in range(1, 27):
        for x in range(2, 22):
            if y < JAN_CY and math.hypot(x + 0.5 - JAN_CX - 0.5, y + 0.5 - JAN_CY) > 10.4:
                continue
            if _vao(x, y):
                continue
            if y <= 10:
                ang = math.atan2(y + 0.5 - JAN_CY, x + 0.5 - JAN_CX - 0.5)
                junta = abs(math.sin(ang * 3.0)) < 0.2
            else:
                junta = y % 5 == 0 or (x in (4, 19) and (y // 5) % 2 == 0)
            g.put(x, y, FER if junta else FER_LUZ)
    for y in range(1, 27):                        # luz do lado esquerdo e sombra do direito
        linha = [x for x in range(JAN_W) if g.get(x, y) is not None]
        if linha:
            if g.get(min(linha), y) == FER_LUZ:
                g.put(min(linha), y, FER_BRILHO)
            g.put(max(linha), y, FER)
    for y in range(5, 27):                        # chanfro do vao: escuro em cima e a direita
        for x in range(2, 22):
            if g.get(x, y) is not None and (_vao(x + 1, y) or _vao(x, y + 1)):
                g.put(x, y, FER_ESC)
            elif g.get(x, y) is not None and _vao(x - 1, y):
                g.put(x, y, FER)
    g.rect(1, 27, 22, 27, FER_BRILHO)             # peitoril
    g.rect(1, 28, 22, 29, FER_LUZ)
    g.rect(2, 30, 21, 30, FER)
    # ceu da noite no vao (mais escuro no alto, em quadriculado na divisa)
    for y in range(5, 27):
        for x in range(6, 18):
            if not _vao(x, y):
                continue
            cor = FER_PRETO if y < 9 else AZUL_ESC
            if y in (9, 10) and (x + y) % 2 == 0:
                cor = FER_PRETO
            if y >= 22:
                cor = FER_ESC if y > 23 or (x + y) % 2 else AZUL_ESC
            g.put(x, y, cor)
    ceu = (FER_PRETO, AZUL_ESC, FER_ESC)
    # lua minguante no alto a direita
    for x, y in ((14, 7), (15, 7), (15, 8), (16, 8), (16, 9), (16, 10), (15, 11), (16, 11),
                 (14, 12), (15, 12)):
        if _vao(x, y):
            g.put(x, y, FER_BRILHO if x < 16 else BRANCO)
    for sx, sy, fase in ESTRELAS:                  # estrelas piscando
        k = (f + fase) % N
        cor = BRANCO if k < 3 else (FER_BRILHO if k < 7 else (FER_LUZ if k < 11 else None))
        if cor is not None and _vao(sx, sy) and g.get(sx, sy) in ceu:
            g.put(sx, sy, cor)
    nuvem_x = f - 5                                # anda 1 px por quadro (entra e sai do vao)
    for i, lin in enumerate([".oooo..", "oOOOOoo", ".oooo.."]):
        for j, ch in enumerate(lin):
            x, y = 6 + nuvem_x + j, 18 + i
            if ch != "." and _vao(x, y):
                g.put(x, y, FER if ch == "o" else FER_LUZ)
    # grade de ferro escuro: tres barras de pe e uma travessa, com rebites
    for bx in (9, 12, 15):
        for y in range(5, 27):
            if _vao(bx, y):
                g.put(bx, y, FER_ESC if y % 7 else FER)
    for x in range(6, 18):
        if _vao(x, 15):
            g.put(x, 15, FER)
            g.put(x, 16, FER_PRETO)
    for bx in (9, 12, 15):
        g.put(bx, 15, FER_LUZ)
    return g.contorna(CONT_P)


# ======================================================================= TEIA
RAIOS = [0.0, 0.33, 0.72, 1.12, 1.5, 1.5708]
ANEIS = [6.0, 11.0, 16.5, 22.0, 27.5]


def teia(f):
    g = G(32, 32)
    p = TAU * f / N
    def ponto(r, a):
        bal = 0.5 * (r / 28.0) * math.sin(p + r * 0.15)
        return (r * math.cos(a) + bal * 0.4, r * math.sin(a) + bal)
    for a in RAIOS:                               # fios que saem do canto
        for k in range(0, 31):
            x, y = ponto(k, a)
            if x < 31.5 and y < 31.5:
                g.put(x, y, FER_LUZ)
    for i, r in enumerate(ANEIS):                 # aneis (arcos entre os fios, cedendo no meio)
        for j in range(len(RAIOS) - 1):
            a0, a1 = RAIOS[j], RAIOS[j + 1]
            passos = max(2, int(r * (a1 - a0) * 1.6))
            for s in range(passos + 1):
                t = s / float(passos)
                a = a0 + (a1 - a0) * t
                rr = r - 1.1 * math.sin(math.pi * t) * (r / 27.5)
                x, y = ponto(rr, a)
                if x < 31.5 and y < 31.5:
                    g.put(x, y, FER_BRILHO if i == len(ANEIS) - 1 else FER_LUZ)
    # gota de orvalho que corre pelo anel de fora
    t = (f % N) / float(N)
    a = 0.1 + 1.35 * t
    x, y = ponto(ANEIS[3] - 1.1 * math.sin(math.pi * ((a % 0.4) / 0.4)) * 0.8, a)
    g.put(x, y, BRANCO)
    # aranha descendo pelo fio e subindo de novo (onda triangular)
    ax, ay0 = 21, 12
    desce = (f if f < 8 else 16 - f)
    ay = ay0 + 2 + int(round(desce * 1.9))
    for y in range(ay0, ay):
        g.put(ax, y, FER_BRILHO)
    pernas = f % 2
    for dx, dy in ((-2, -1 + pernas), (2, -1 + pernas), (-2, 1 - pernas), (2, 1 - pernas),
                   (-1, 1), (1, 1)):
        g.put(ax + dx, ay + dy, MAD_ESC)
    g.rect(ax - 1, ay - 1, ax + 1, ay, FER_PRETO)
    g.put(ax, ay + 1, FER_PRETO)
    g.put(ax - 1, ay - 1, VERM)                    # olhinhos
    g.put(ax + 1, ay - 1, VERM)
    return g


# ======================================================================= VELAS
# 8 desenhos de chama (dx, dy a partir do pavio, cor) e a ordem deles no laco de 16: cada vela
# segue a mesma ordem com a sua fase, e a ordem foi escolhida (busca com semente fixa) para que
# as velas juntas nunca repitam o desenho e a chama nunca fique igual de um quadro para o outro.
CHAMAS = [
    ((0, -1, "o"), (0, -2, "l"), (0, -3, "e")),
    ((0, -1, "o"), (0, -2, "l"), (0, -3, "o"), (0, -4, "e")),
    ((0, -1, "o"), (0, -2, "l"), (1, -3, "e")),
    ((0, -1, "o"), (0, -2, "l"), (-1, -3, "e")),
    ((0, -1, "o"), (0, -2, "l"), (0, -3, "o"), (1, -4, "e")),
    ((0, -1, "o"), (0, -2, "l"), (0, -3, "o"), (-1, -4, "e")),
    ((0, -1, "o"), (-1, -1, "e"), (0, -2, "l"), (0, -3, "e")),
    ((0, -1, "o"), (1, -1, "e"), (0, -2, "o")),
]
ORDEM_CHAMA = [4, 5, 1, 4, 2, 7, 6, 3, 1, 3, 0, 6, 2, 6, 4, 5]


def _chama(g, cx, topo, f, fase):
    """Chama pequena em cima do pavio (cx, topo): desenho ORDEM_CHAMA[(f + fase) % 16]."""
    cores = {"o": OURO, "l": OURO_LUZ, "e": OURO_ESC}
    for dx, dy, k in CHAMAS[ORDEM_CHAMA[(f + fase) % N]]:
        g.put(cx + dx, topo + dy, cores[k])


def _vela(g, cx, base, alto, larg=3):
    x0 = cx - larg // 2
    for y in range(base - alto + 1, base + 1):
        for i in range(larg):
            g.put(x0 + i, y, BRANCO if i == 0 else (CREME if i < larg - 1 else MAD_CLARA))
    g.put(x0 + larg - 1, base - alto + 2, CREME)  # cera escorrida
    g.put(x0 + larg - 1, base - alto + 3, CREME)
    g.put(cx, base - alto, MAD_ESC)               # pavio
    return base - alto


VELAS = [(4, 14, 9, 0), (8, 14, 6, 5), (12, 14, 4, 10)]  # (x, base, altura, fase)


def velas_quadro(f):
    g = G(16, 16)
    g.rect(1, 14, 14, 14, CREME)
    g.rect(2, 13, 13, 13, MAD_CLARA)
    for cx, base, alto, fase in VELAS:
        topo = _vela(g, cx, base - 1, alto)
        _chama(g, cx, topo, f, fase)
    return g.contorna(CONT)


# ======================================================================= CANDELABRO
CAND_W, CAND_H = 18, 40
CAND_VELAS = [(3, 14, 5, 0), (9, 11, 7, 6), (14, 14, 5, 11)]  # (x, base, altura, fase)


def candelabro(f):
    g = G(CAND_W, CAND_H)
    # pe de tres garras
    g.rect(5, 37, 13, 37, FER)
    g.rect(4, 38, 6, 38, FER_ESC)
    g.rect(12, 38, 14, 38, FER_ESC)
    g.rect(8, 38, 10, 38, FER)
    g.put(5, 37, FER_LUZ)
    # haste com nos
    for y in range(16, 37):
        g.put(8, y, FER_LUZ)
        g.put(9, y, FER)
        g.put(10, y, FER_ESC)
    for y in (22, 30):
        g.rect(7, y, 11, y, FER)
        g.put(7, y, FER_LUZ)
        g.put(11, y, FER_ESC)
    # bracos em curva para os lados
    for x, y in ((7, 17), (6, 17), (5, 17), (4, 16), (3, 15), (11, 17), (12, 17), (13, 17),
                 (14, 16), (15, 15)):
        g.put(x, y, FER if x < 9 else FER_ESC)
    g.put(9, 15, FER_LUZ)
    g.put(9, 14, FER)
    for cx, base, alto, fase in CAND_VELAS:      # pratinhos
        g.rect(cx - 2, base + 1, cx + 2, base + 1, FER_LUZ)
        g.put(cx + 2, base + 1, FER)
    for cx, base, alto, fase in CAND_VELAS:
        topo = _vela(g, cx, base, alto)
        _chama(g, cx, topo, f, fase)
    return g.contorna(CONT_P)


# ======================================================================= ESCUDO
ESC_W = 28
ESC_CX = 14


def escudo(var):
    g = G(ESC_W, ESC_W)
    # duas espadas cruzadas atras do escudo: pontas em cima, cabos e guardas embaixo
    for sinal in (1, -1):
        x0 = 3 if sinal == 1 else ESC_W - 4
        for k in range(19):
            x, y = x0 + sinal * k, 2 + k
            g.put(x, y, FER_BRILHO)
            g.put(x + sinal, y, FER)
        gx, gy = x0 + sinal * 19, 21                  # guarda de ouro atravessada
        for d in (-2, -1, 0, 1, 2):
            g.put(gx + d * sinal, gy - d * sinal * 0 - d, OURO if d < 1 else OURO_ESC)
        for k in range(1, 4):                         # cabo de couro e o pomo
            g.put(gx + sinal * k, gy + k, MAD_LUZ if k % 2 else MAD)
        g.put(gx + sinal * 4, gy + 4, OURO)
    # escudo (forma de ferro de passar) com aro de ferro
    spans = {}
    for y in range(5, 23):
        hw = 6 if y < 14 else int(round(6.4 * math.cos((y - 14) / 9.0 * math.pi / 2)))
        if hw >= 1 or y < 22:
            spans[y] = (ESC_CX - hw - 1, ESC_CX + hw)
    cores = {0: (VERM, VERM_ESC, OURO), 1: (AZUL_ESC, AZUL, CREME), 2: (VERDE, VERDE_ESC, OURO)}[var]
    for y, (xa, xb) in spans.items():
        baixo = spans.get(y + 1)
        for x in range(xa, xb + 1):
            aro = x in (xa, xb) or y == 5 or baixo is None or not (baixo[0] < x < baixo[1])
            if aro:
                g.put(x, y, FER_LUZ if x < ESC_CX else FER)
                continue
            u, v = x - (ESC_CX - 0.5), y - 5
            cor = cores[0]
            if var == 1:                              # cruz clara num campo azul
                if abs(u) < 1.1 or 5 <= v <= 6:
                    cor = cores[2]
            elif var == 2:                            # faixa diagonal de ouro, metade escura
                if abs(u - (v - 7) * 0.8) < 1.3:
                    cor = cores[2]
                elif u - (v - 7) * 0.8 > 0:
                    cor = cores[1]
            if var != 2 and x >= ESC_CX + 4 and cor == cores[0]:
                cor = cores[1]                        # lado da sombra
            g.put(x, y, cor)
    if var == 0:                                      # gaviao de ouro do Rei
        g.mapa(ESC_CX - 4, 8, ["...o.o...", "...ooo...", "o...o...o", "ooooooooo", ".ooooooo.",
                               "...ooo...", "..oo.oo.."], {"o": OURO})
    g.put(ESC_CX - 1, 5, FER_BRILHO)
    g.put(ESC_CX, 5, FER_BRILHO)
    return g.contorna(CONT_P)


# ======================================================================= montagem
def tira(gs, linhas=1):
    w, h = gs[0].w, gs[0].h
    por = len(gs) // linhas
    out = Image.new("RGBA", (w * por, h * linhas), (0, 0, 0, 0))
    for i, g in enumerate(gs):
        out.paste(g.img(), ((i % por) * w, (i // por) * h))
    return out


def distintos(gs):
    return len({g.chave() for g in gs})


def checa_paleta(im):
    for p in (im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()):
        if p[3] not in (0, 255) or (p[3] and p[:3] not in PAL):
            return False
    return True


def pecas():
    """nome -> (lista de quadros G, linhas, animada)"""
    teia_q = [teia(f) for f in range(N)]
    return {
        "cenario/estante": ([estante(0), estante(1)], 1, False),
        "cenario/barril": ([barril(0), barril(1)], 1, False),
        "cenario/barris_pilha": ([barris_pilha()], 1, False),
        "cenario/armadura": ([armadura(f) for f in range(N)], 1, True),
        "cenario/correntes": ([correntes(f) for f in range(N)], 1, True),
        "cenario/corrente_elo": ([corrente_elo()], 1, False),
        "cenario/tapecaria": ([tapecaria(f) for f in range(N)], 1, True),
        "cenario/caixotes": ([caixotes(0), caixotes(1)], 1, False),
        "cenario/retrato_rei": ([retrato_rei()], 1, False),
        "cenario/janela_grade": ([janela_grade(f) for f in range(N)], 1, True),
        "cenario/teia": (teia_q + [q.espelha() for q in teia_q], 2, True),
        "cenario/velas": ([velas_quadro(f) for f in range(N)], 1, True),
        "cenario/candelabro": ([candelabro(f) for f in range(N)], 1, True),
        "cenario/escudo": ([escudo(0), escudo(1), escudo(2)], 1, False),
    }


def previa(ps):
    parede = Image.open(os.path.join(ARTE, "fundo", "parede.png")).convert("RGBA")
    tiles = Image.open(os.path.join(ARTE, "tileset_pedra.png")).convert("RGBA")
    W, H = 384, 216
    cena = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for y in range(0, H, 64):
        for x in range(0, W, 64):
            cena.alpha_composite(parede, (x, y))
    chao = 192
    bloco = tiles.crop((16, 0, 32, 16))
    for x in range(0, W, 16):
        cena.alpha_composite(bloco, (x, chao))
        cena.alpha_composite(tiles.crop((16, 16, 32, 32)), (x, chao + 16))
        cena.alpha_composite(bloco, (x, 0))

    def q(nome, i=0):
        gs = ps[nome][0]
        return gs[i].img()

    def no_chao(nome, x, i=0):
        im = q(nome, i)
        cena.alpha_composite(im, (x - im.width // 2 if nome != "cenario/armadura" else x - 12, chao - im.height))

    def na_parede(nome, x, y, i=0):
        im = q(nome, i)
        cena.alpha_composite(im, (x - im.width // 2, y))

    no_chao("cenario/estante", 24)
    no_chao("cenario/estante", 58, 1)
    no_chao("cenario/barril", 84)
    no_chao("cenario/barril", 100, 1)
    no_chao("cenario/barris_pilha", 132)
    no_chao("cenario/armadura", 172)
    no_chao("cenario/caixotes", 214)
    no_chao("cenario/caixotes", 248, 1)
    no_chao("cenario/velas", 278)
    no_chao("cenario/candelabro", 300)
    no_chao("cenario/armadura", 330, 6)
    no_chao("cenario/barril", 360)
    na_parede("cenario/tapecaria", 92, 40, 3)
    na_parede("cenario/retrato_rei", 140, 70)
    na_parede("cenario/janela_grade", 214, 60, 4)
    na_parede("cenario/escudo", 262, 70)
    na_parede("cenario/escudo", 292, 70, 1)
    na_parede("cenario/escudo", 322, 70, 2)
    elo = q("cenario/corrente_elo")
    cena.alpha_composite(elo, (172 - 12, 16))
    cena.alpha_composite(q("cenario/correntes", 2), (172 - 12, 32))
    cena.alpha_composite(q("cenario/teia", 0), (0, 16))
    cena.alpha_composite(q("cenario/teia", 16 + 5), (W - 32, 16))
    pato = Image.open(os.path.join(ARTE, "pato_parado.png")).convert("RGBA").crop((0, 0, 16, 16))
    cena.alpha_composite(pato, (150, chao - 16))
    cena.resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, "revisao_34_torre_decor.png"))

    # quadros das animadas, ampliados 4x num fundo de parede escura
    animadas = [n for n, (gs, l, a) in ps.items() if a]
    alt = sum(ps[n][0][0].h + 4 for n in animadas)
    larg = max(ps[n][0][0].w + 2 for n in animadas) * N
    lam = Image.new("RGBA", (larg, alt), (38, 43, 68, 255))
    y = 0
    for n in animadas:
        gs = ps[n][0]
        for i in range(N):
            lam.alpha_composite(gs[i].img(), (i * (gs[0].w + 2), y))
        y += gs[0].h + 4
    lam.resize((lam.width * 4, lam.height * 4), Image.NEAREST).save(
        os.path.join(OUT, "revisao_34_torre_decor_quadros.png"))


def main():
    ps = pecas()
    ok_tudo = True
    imgs = {}
    for nome, (gs, linhas, anim) in ps.items():
        im = tira(gs, linhas)
        imgs[nome] = im
        pal = checa_paleta(im)
        msg = ""
        if anim:
            por = len(gs) // linhas
            ds = [distintos(gs[i * por:(i + 1) * por]) for i in range(linhas)]
            msg = " distintos %s" % ds
            if min(ds) < N:
                ok_tudo = False
                msg += "  !! menos de 16"
        if not pal:
            ok_tudo = False
            msg += "  !! paleta/alfa"
        print("%-24s %3dx%-3d quadro %dx%d x%d%s" % (nome, im.width, im.height, gs[0].w, gs[0].h,
                                                     len(gs), msg))
    previa(ps)
    print("previa: tools/arte/saida/revisao_34_torre_decor.png (+ _quadros.png)")
    if "--salvar" in sys.argv:
        if not ok_tudo:
            print("NAO gravei: corrija os avisos acima")
            return
        for nome, im in imgs.items():
            dest = os.path.join(ARTE, nome + ".png")
            im.save(dest)
            print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
