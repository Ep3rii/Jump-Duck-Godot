"""Revisao da arte, lote 4: decoracao de fase (1 px do arquivo = 1 px do jogo, so Endesga 32,
alfa 0/255, contorno de 1 px na cor da familia, luz de cima/esquerda).
Script NOVO: importa os desenhos e utilidades de fazenda.py, cenario.py, torre_rei.py e
portais.py, mas nao edita nenhum deles. Cada animacao tem 16 desenhos realmente diferentes
(vento em onda que sobe pela planta, com um segundo harmonico para o quadro q nunca repetir o
quadro 8-q) e laco suave (o quadro 15 emenda no 0).
  cenario/plantacao_milho    16 x 32x32  3 pes de milho; o vento sobe pelo talo (contorno 193c3e)
  cenario/plantacao_repolho  16 x 32x16  3 repolhos: folhas de fora abrindo, topo balancando
  cenario/plantacao_cenoura  16 x 32x16  4 ramas em leque balancando fora de fase
  cenario/espantalho         16 x 24x32  mastro fixo; mangas, palha das maos, aba e copa do
                                         chapeu e barra da camisa ao vento (3e2731)
  cenario/arvore_copa        16 x 80x112 copa em ondas de 1 px (macas acompanham), 3 tons:
                                         63c74d luz, 3e8948 meio, 265c42 sombra; contorno 193c3e
  cenario/arbusto            16 x 48x28  arbusto balancando com a base presa (193c3e)
  cenario/moinho_corpo        1 x 80x120 contorno externo 3e2731 (corpo) e moldura da janela
  cenario/moinho_pas         16 x 96x96  as mesmas pas; so a beirada externa vira 3e2731
  cenario/celeiro             1 x 152x108 contorno externo 3e2731 (como o celeiro_fundo)
  cenario/trono              16 x 48x48  o brilho corre pelo ouro nos 16 quadros (antes parava
                                         nos quadros 12-15) e as joias pulsam sem repetir
  cenario/portal_escadaria   16 x 64x64  chama da tocha sem repetir e uma fagulha subindo;
                                         laje da soleira com contorno 181425
  cenario/portal_topo        16 x 64x64  raios e brilhinhos num ciclo de 16 (antes 8);
                                         laje da soleira com contorno 181425
Uso: python tools/arte/revisao_04_decoracao.py [--salvar]
  previa: tools/arte/saida/revisao_04.png (folha ampliada) e tools/arte/saida/revisao_04_<nome>.gif
  --salvar: grava as tiras 1:1 (PIL direto) em assets/sprites/arte/cenario/"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_ARGV = sys.argv[:]
sys.argv = sys.argv[:1]          # os scripts antigos leem sys.argv ao importar (--salvar etc.)
import fazenda as FZ    # noqa: E402
import cenario as CN    # noqa: E402
import torre_rei as TR  # noqa: E402
import portais as PT    # noqa: E402
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.contorno import contorna, CONTORNO, CONTORNO_FOLHA, CONTORNO_PEDRA  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
sys.argv = _ARGV

ROOT = os.path.dirname(os.path.dirname(HERE))
CENARIO = os.path.join(ROOT, "assets", "sprites", "arte", "cenario")
OUT = os.path.join(HERE, "saida")
N = 16
TAU = 2 * math.pi


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = FZ.PAL
C_BICHO, C_FOLHA, C_PEDRA = c(CONTORNO), c(CONTORNO_FOLHA), c(CONTORNO_PEDRA)
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ================================================================= utilidades
def vazio(w, h):
    return [[None] * w for _ in range(h)]


def copia(g):
    return [row[:] for row in g]


def de_canvas2(cv):
    """Canvas de cenario.py (grade de 32: ampliacao 2x exata) -> grade 1:1."""
    return [[(tuple(cv.px[2 * y][2 * x]) if cv.px[2 * y][2 * x] is not None else None)
             for x in range(cv.w // 2)] for y in range(cv.h // 2)]


_CN_CACHE = {}


def _cenario():
    """As pecas de cenario.py (calculadas uma vez so)."""
    if not _CN_CACHE:
        _CN_CACHE.update(CN.pecas())
    return _CN_CACHE


def corta(g, x0, w):
    return [row[x0:x0 + w] for row in g]


def de_hex(q):
    return [[(c(p) if p else None) for p in row] for row in q]


def anel(g):
    """Pixels opacos da beirada (vizinho em 4-viz. vazio ou fora do quadro)."""
    h, w = len(g), len(g[0])
    out = []
    for y in range(h):
        for x in range(w):
            if g[y][x] is None:
                continue
            for dx, dy in V4:
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or g[ny][nx] is None:
                    out.append((x, y))
                    break
    return out


def anel_para(g, cor, so=None):
    """Repinta a beirada externa com 'cor' (so as cores de 'so', se dado)."""
    for x, y in anel(g):
        if so is None or g[y][x] in so:
            g[y][x] = cor
    return g


def onda(q, fase=0.0, voltas=1):
    return math.sin(TAU * (voltas * q / N + fase))


def vento(q, fase, h, amp, atraso=1.1, h2=0.4):
    """Deslocamento (px, float) de uma altura relativa h (0 = presa no chao, 1 = ponta): a onda
    sobe pela planta (a ponta atrasa) e o 2o harmonico quebra a simetria q <-> 8-q."""
    th = TAU * (q / N + fase)
    return amp * (h ** 1.2) * (math.sin(th - atraso * h) + h2 * math.sin(2 * th + 1.3 - atraso * h))


class Peca:
    """Mapa de caracteres -> cores, com contorno automatico de 1 px (4-viz.) em volta da
    silhueta JA deslocada. mov(q, lx, ly) -> (dx, dy) inteiros por pixel do mapa."""

    def __init__(self, mapa, cores, x, y, contorno=None, mov=None, base_aberta=False):
        self.mapa, self.cores, self.x, self.y = mapa, cores, x, y
        self.contorno, self.mov, self.base_aberta = contorno, mov, base_aberta

    def pinta(self, qd, q):
        h, w = len(qd), len(qd[0])
        cheio = {}
        for ly, row in enumerate(self.mapa):
            for lx, ch in enumerate(row):
                if ch in ". ":
                    continue
                dx, dy = self.mov(q, lx, ly) if self.mov else (0, 0)
                cheio[(self.x + lx + dx, self.y + ly + dy)] = self.cores[ch]
        if self.contorno is not None and cheio:
            fundo = max(y for _, y in cheio)
            for (x, y) in list(cheio):
                for ox, oy in V4:
                    p = (x + ox, y + oy)
                    if p in cheio or (self.base_aberta and oy == 1 and y == fundo):
                        continue
                    if 0 <= p[0] < w and 0 <= p[1] < h:
                        qd[p[1]][p[0]] = self.contorno
        for (x, y), cor in cheio.items():
            if 0 <= x < w and 0 <= y < h:
                qd[y][x] = cor


def anima(w, h, camadas):
    out = []
    for q in range(N):
        qd = vazio(w, h)
        for cam in camadas:
            cam(qd, q) if callable(cam) else cam.pinta(qd, q)
        out.append(qd)
    return out


def chave(qd):
    return tuple(tuple(r) for r in qd)


def distintos(qs):
    return len({chave(q) for q in qs})


# ================================================================= plantacoes (fazenda)
def plantacao_milho():
    W, H = 32, 32
    mapa = FZ.PE_MILHO

    def pe(x, y, fase, amp, espelha=False, corte=0):
        m = mapa[corte:]
        if espelha:
            m = [r[::-1].replace("ML", "LM") for r in m]
        n = len(m)
        base = n - 3                       # as 3 linhas de baixo ficam presas na terra

        def mov(q, lx, ly):
            if ly >= base:
                return 0, 0
            h = (base - ly) / base
            dx = vento(q, fase, h, amp)
            if ly < 3:                     # o pendao chicoteia um pouco mais rapido
                dx += 0.5 * onda(q, fase + 0.15, 2)
            dy = 1 if (ly < 4 and onda(q, fase + 0.1) > 0.75) else 0   # a ponta verga
            return round(dx), dy
        return Peca(m, FZ.MILHO_CORES, x, y, FZ.FOLHA_CONT, mov, base_aberta=True)

    camadas = [
        pe(11, H - len(mapa) - 3, 0.30, 1.6, espelha=True),     # o de tras, mais alto
        pe(0, H - len(mapa) + 2 + 0, 0.0, 1.4, corte=2),
        pe(19, H - len(mapa) + 2, 0.58, 1.5),
    ]
    return anima(W, H, camadas)


def plantacao_repolho():
    W, H = 32, 16
    camadas = [FZ.terra_arada]
    for i, x in enumerate((1, 12, 22)):
        f = (0.0, 0.37, 0.71)[i]
        y = H - 5 - len(FZ.REPOLHO) + 2

        def folha(fase, lado):
            def mov(q, lx, ly):
                abre = onda(q, fase) + 0.45 * onda(q, fase + 0.2, 2)
                dx = lado * (1 if abre > 0.55 else 0)          # abre para fora
                dy = -1 if abre > 0.95 else (1 if abre < -0.7 else 0)   # levanta / deita
                return dx, dy
            return mov

        def cabeca(fase):
            def mov(q, lx, ly):
                if ly > 2:
                    return 0, 0
                s = vento(q, fase, (3 - ly) / 3.0, 1.3, atraso=0.6)
                return round(s), 0
            return mov

        camadas.append(Peca(FZ.FOLHA_SOLTA_E, FZ.REPOLHO_CORES, x - 1, y + 2, FZ.FOLHA_CONT,
                            folha(f + 0.1, -1)))
        camadas.append(Peca(FZ.FOLHA_SOLTA_D, FZ.REPOLHO_CORES, x + 8, y + 2, FZ.FOLHA_CONT,
                            folha(f + 0.6, 1)))
        camadas.append(Peca(FZ.REPOLHO, FZ.REPOLHO_CORES, x, y, FZ.FOLHA_CONT, cabeca(f),
                            base_aberta=True))
    return anima(W, H, camadas)


def plantacao_cenoura():
    W, H = 32, 16
    camadas = [FZ.terra_arada]
    for i, x in enumerate((1, 9, 17, 25)):
        y = H - 5 - len(FZ.CENOURA) + 2
        fase = (0.0, 0.29, 0.55, 0.81)[i]
        amp = (1.5, 1.3, 1.6, 1.4)[i]

        def mov(q, lx, ly, fase=fase, amp=amp):
            if ly >= 5:                    # o ombro laranja fica parado na terra
                return 0, 0
            h = (5 - ly) / 5.0
            dx = vento(q, fase, h, amp, atraso=0.9)
            if ly == 0 and lx in (1, 5):   # as folhinhas da ponta tremem
                dx += 0.6 * onda(q, fase + 0.4 + lx * 0.1, 2)
            return round(dx), 0
        camadas.append(Peca(FZ.CENOURA, FZ.CENOURA_CORES, x, y, FZ.FOLHA_CONT, mov,
                            base_aberta=True))
    return anima(W, H, camadas)


# ================================================================= espantalho
def espantalho():
    W, H = 24, 32
    x0 = 6
    cores = FZ.ESP_CORES

    def mao(fase, lado):
        def mov(q, lx, ly):
            s = vento(q, fase, 1.0, 1.0, atraso=0.0, h2=0.5)
            dy = round(0.9 * onda(q, fase + 0.25) + 0.4 * onda(q, fase, 2))
            dx = round(s * 0.8) * lado if ly < 2 else round(s) * lado
            return dx, dy
        return mov

    def corpo(q, lx, ly):
        # mangas: as pontas de fora sobem e descem (a de cada lado num tempo), o tronco e fixo
        if 1 <= ly <= 3 and (lx <= 2 or lx >= 9):
            if lx <= 2:
                k = (3 - lx) / 3.0
                dy = round(k * (0.9 * onda(q, 0.25) + 0.4 * onda(q, 0.0, 2)))
            else:
                k = (lx - 8) / 3.0
                dy = round(k * (0.9 * onda(q, 0.75) + 0.4 * onda(q, 0.5, 2)))
            return 0, dy
        if ly >= 6:                        # barra da camisa e palha da cintura batendo
            return round((ly - 5) / 3.0 * vento(q, 0.4, 1.0, 1.2, atraso=0.0)), 0
        return 0, 0

    def cabeca(q, lx, ly):
        if ly in (3, 4):                   # aba do chapeu: as pontas entortam ao contrario
            if lx <= 1:
                return 0, (-1 if onda(q, 0.1) + 0.3 * onda(q, 0.6, 2) > 0.55 else 0)
            if lx >= 10:
                return 0, (1 if onda(q, 0.1) + 0.3 * onda(q, 0.6, 2) > 0.55 else
                           (-1 if onda(q, 0.6) > 0.8 else 0))
        if ly <= 2:                        # copa do chapeu: escorrega 1 px no auge da rajada
            return (1 if onda(q, 0.05) > 0.85 else 0), 0
        return 0, 0

    camadas = [
        Peca(FZ.ESP_POSTE, cores, x0 + 5, H - len(FZ.ESP_POSTE), FZ.CONT, base_aberta=True),
        Peca(FZ.PALHA_MAO_E, cores, x0 - 3, 12, FZ.CONT, mao(0.25, 1)),
        Peca(FZ.PALHA_MAO_D, cores, x0 + 12, 12, FZ.CONT, mao(0.75, 1)),
        Peca(FZ.ESP_CORPO, cores, x0, 10, FZ.CONT, corpo),
        Peca(FZ.ESP_CABECA, cores, x0, 1, FZ.CONT, cabeca),
    ]
    return anima(W, H, camadas)


# ================================================================= copa e arbusto (onda de 1 px)
def tira_contorno(g, cor):
    """Remove a beirada externa que for da cor do contorno (fica o miolo)."""
    g = copia(g)
    for x, y in anel(g):
        if g[y][x] == cor:
            g[y][x] = None
    return g


def ondula(miolo, q, campo, cor):
    """Amostragem inversa: cada pixel do quadro le o miolo deslocado pelo campo (dx, dy) em px
    inteiros; nao abre buraco. Depois o contorno de 1 px e refeito em volta."""
    h, w = len(miolo), len(miolo[0])
    out = vazio(w, h)
    for y in range(h):
        for x in range(w):
            dx, dy = campo(q, x, y)
            sx, sy = x - dx, y - dy
            if 0 <= sx < w and 0 <= sy < h:
                out[y][x] = miolo[sy][sx]
    # a costura da onda pode deixar um espeto de 1 px (vira calombo no contorno) ou um dente
    # vazio na borda: tira o espeto e tapa o dente antes de contornar
    for _ in range(2):
        muda = []
        for y in range(h):
            for x in range(w):
                viz = [out[y + b][x + a] for a, b in V4 if 0 <= x + a < w and 0 <= y + b < h]
                cheios = [v for v in viz if v is not None]
                if out[y][x] is not None and len(cheios) <= 1:
                    muda.append((x, y, None))
                elif out[y][x] is None and len(cheios) >= 3:
                    muda.append((x, y, max(set(cheios), key=cheios.count)))
        for x, y, v in muda:
            out[y][x] = v
    contorna(out, cor)
    return out


def limpa_soltos(g, cores_ok):
    """Pixel isolado (sem vizinho da mesma cor em 4-viz.) cercado so por cores_ok vira a cor
    mais comum dos vizinhos (cacos que a costura da onda deixa)."""
    h, w = len(g), len(g[0])
    troca = []
    for y in range(h):
        for x in range(w):
            p = g[y][x]
            if p is None or p not in cores_ok:
                continue
            viz = [g[y + dy][x + dx] for dx, dy in V4 if 0 <= x + dx < w and 0 <= y + dy < h]
            if p in viz:
                continue
            if all(v in cores_ok for v in viz) and viz:
                troca.append((x, y, max(set(viz), key=viz.count)))
    for x, y, cor in troca:
        g[y][x] = cor
    return g


LUZ, MEIO, SOMBRA = c("63c74d"), c("3e8948"), c("265c42")


def tira_enfeites(miolo, cores):
    """Tira do miolo os enfeites (macas, florzinhas: grupos 8-viz. das 'cores') e tapa o lugar
    com a folha em volta. Devolve [(cx, cy, {(dx, dy): cor})]: eles sao carimbados inteiros de
    volta em cada quadro, andando junto com a folha (nunca rasgam na costura da onda)."""
    H, W = len(miolo), len(miolo[0])
    visto, enfeites = set(), []
    for y in range(H):
        for x in range(W):
            if miolo[y][x] not in cores or (x, y) in visto:
                continue
            comp, pilha = [], [(x, y)]
            visto.add((x, y))
            while pilha:
                a, b = pilha.pop()
                comp.append((a, b))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        n = (a + dx, b + dy)
                        if 0 <= n[0] < W and 0 <= n[1] < H and n not in visto                                 and miolo[n[1]][n[0]] in cores:
                            visto.add(n)
                            pilha.append(n)
            cx = round(sum(p[0] for p in comp) / len(comp))
            cy = round(sum(p[1] for p in comp) / len(comp))
            enfeites.append((cx, cy, {(a - cx, b - cy): miolo[b][a] for a, b in comp}))
            viz = [miolo[b + dy][a + dx] for a, b in comp for dx, dy in V4
                   if 0 <= a + dx < W and 0 <= b + dy < H
                   and miolo[b + dy][a + dx] not in cores and miolo[b + dy][a + dx] is not None]
            tapa = max(set(viz), key=viz.count)
            for a, b in comp:
                miolo[b][a] = tapa
    return enfeites


def carimba(g, enfeites, q, campo):
    for cx, cy, px in enfeites:
        dx, dy = campo(q, cx, cy)
        for (a, b), cor in px.items():
            x, y = cx + dx + a, cy + dy + b
            if 0 <= y < len(g) and 0 <= x < len(g[0]) and g[y][x] not in (None, C_FOLHA):
                g[y][x] = cor


def sombreia_copa(g):
    """Luz de cima/esquerda refeita na silhueta JA deslocada (a costura da onda nao quebra a
    sombra): no lado direito/de baixo, a luz a ate 2 px do contorno vira meio-tom; o meio-tom
    na beira de baixo/direita vira a sombra funda (3o tom)."""
    H, W = len(g), len(g[0])
    cheio = {(x, y) for y in range(H) for x in range(W) if g[y][x] not in (None, C_FOLHA)}
    xs = [x for x, _ in cheio]
    ys = [y for _, y in cheio]
    mx, my = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    troca = []
    for (x, y) in cheio:
        if g[y][x] != LUZ:
            continue
        if x > mx and ((x + 1, y) not in cheio or (x + 2, y) not in cheio):
            troca.append((x, y))
        elif y > my and ((x, y + 1) not in cheio or (x, y + 2) not in cheio):
            troca.append((x, y))
    for x, y in troca:
        g[y][x] = MEIO
    for (x, y) in cheio:
        if g[y][x] == MEIO and any((x + a, y + b) not in cheio
                                   for a, b in ((2, 1), (1, 2), (2, 2), (3, 0), (0, 3))):
            g[y][x] = SOMBRA
    return g


def arvore_copa():
    base = de_canvas2(_cenario()["arvore_copa"])
    miolo = tira_contorno(base, C_FOLHA)
    H, W = len(miolo), len(miolo[0])
    macas = tira_enfeites(miolo, (c("e43b44"), c("be4a2f")))
    ys = [y for y in range(H) for x in range(W) if miolo[y][x] is not None]
    ytop, ybot = min(ys), max(ys)

    def campo(q, x, y):
        k = 1.0 - (y - ytop) / max(1, ybot - ytop)        # 1 no alto, 0 embaixo
        th = TAU * q / N
        a = 0.75 + 0.55 * k
        dx = a * (math.sin(th - 0.085 * x - 0.06 * y) + 0.35 * math.sin(2 * th - 0.12 * x + 0.9))
        dy = 0.0
        if k > 0.45:                                        # as massas de cima sobem/descem
            dy = 0.9 * (k - 0.2) * math.sin(th - 0.07 * x + 1.4 - 0.05 * y)
        return max(-1, min(1, round(dx))), max(-1, min(1, round(dy)))

    qs = []
    for q in range(N):
        g = ondula(miolo, q, campo, C_FOLHA)
        limpa_soltos(g, (LUZ, MEIO, SOMBRA))
        sombreia_copa(g)
        limpa_soltos(g, (LUZ, MEIO, SOMBRA))
        carimba(g, macas, q, campo)
        qs.append(g)
    return qs


def arbusto():
    base = de_canvas2(_cenario()["arbusto"])
    miolo = tira_contorno(base, C_FOLHA)
    H, W = len(miolo), len(miolo[0])
    flores = tira_enfeites(miolo, (c("ffffff"), c("f77622")))
    preso = H - 8                      # as linhas de baixo ficam presas no chao
    # o brilho (63c74d) da beira de cima/esquerda e refeito em cada quadro
    for y in range(preso):
        for x in range(W):
            if miolo[y][x] == LUZ:
                miolo[y][x] = MEIO

    def campo(q, x, y):
        if y >= preso:
            return 0, 0
        k = (preso - y) / preso
        th = TAU * q / N
        dx = 1.25 * k * (math.sin(th - 0.13 * x) + 0.4 * math.sin(2 * th - 0.2 * x + 1.0))
        dy = -1 if (k > 0.6 and math.sin(th - 0.1 * x + 2.0) > 0.7) else 0
        return max(-1, min(1, round(dx))), dy

    qs = []
    for q in range(N):
        g = ondula(miolo, q, campo, C_FOLHA)
        cheio = {(x, y) for y in range(H) for x in range(W) if g[y][x] not in (None, C_FOLHA)}
        for (x, y) in cheio:
            if y < preso and g[y][x] == MEIO and ((x, y - 1) not in cheio or
                                                  ((x - 1, y) not in cheio and x < W // 2)):
                g[y][x] = LUZ
        limpa_soltos(g, (LUZ, MEIO, SOMBRA))
        carimba(g, flores, q, campo)
        qs.append(g)
    return qs


# ================================================================= moinho e celeiro (contorno)
def moinho_corpo():
    g = de_canvas2(_cenario()["moinho_corpo"])
    anel_para(g, C_BICHO)
    # moldura da janela: contorno 3e2731 em volta do vidro e do peitoril
    vidro = c("3a4466")
    H, W = len(g), len(g[0])
    jan = {(x, y) for y in range(H) for x in range(W) if g[y][x] == vidro}
    xs = [x for x, _ in jan]
    ys = [y for _, y in jan]
    x0, x1, y1 = min(xs), max(xs), max(ys)
    for y in (y1 + 1, y1 + 2):                 # peitoril: as linhas logo embaixo do vidro
        for x in range(x0 - 2, x1 + 3):
            if g[y][x] in (c("ffffff"), c("b86f50")):
                jan.add((x, y))
    for (x, y) in list(jan):
        for dx, dy in V4:
            p = (x + dx, y + dy)
            if p not in jan and g[p[1]][p[0]] not in (None, C_BICHO):
                g[p[1]][p[0]] = C_BICHO
    return [g]


def moinho_pas():
    tira = de_canvas2(_cenario()["moinho_pas"])
    qs = [corta(tira, i * 96, 96) for i in range(16)]
    for g in qs:
        anel_para(g, C_BICHO)
    return qs


def celeiro():
    g = de_canvas2(_cenario()["celeiro"])
    anel_para(g, C_BICHO)
    return [g]


# ================================================================= trono (torre_rei.py)
def trono():
    """O trono de torre_rei.py; o brilho atravessa o ouro nos 16 quadros e as joias pulsam com
    dois ritmos (antes os quadros 12-15 eram iguais)."""
    TW, N_, OURO, PEDRA, VERM = TR.TW, N, TR.OURO, TR.PEDRA, TR.VERM
    penas = [TR._capsula(a, b, 1.6) for a, b in TR.PENAS]
    encosto = set()
    for y in range(3, 35):
        meia = {3: 3, 4: 5, 5: 7, 6: 8}.get(y, 9)
        for x in range(24 - meia, 24 + meia):
            encosto.add((x, y))
    painel = {(x, y) for x in range(19, 29) for y in range(12, 29)}
    painel_aro = TR.borda_fora(painel)
    crista = TR.mapa(["..OOOO..", ".OOOOOO.", "OOOJJOOO", "OOJJJJOO", ".OOJJOO.", "..OOOO.."], 20, 0)
    crista_o = set(crista)
    joia1 = {p for p, ch in crista.items() if ch == "J"}
    braco = {(x, y) for x in range(8, 15) for y in range(25, 43)}
    braco_tampa = {(x, y) for x in range(7, 16) for y in range(21, 25)} - {(7, 21), (15, 21)}
    almofada = {(x, y) for x in range(15, 33) for y in range(28, 33)} - {(15, 28), (32, 28)}
    base = {(x, y) for x in range(15, 33) for y in range(33, 43)}
    degrau = {(x, y) for x in range(5, 43) for y in range(43, 47)}
    placa = {(x, y) for x in range(21, 27) for y in range(36, 41)} - {(21, 36), (26, 36), (21, 40), (26, 40)}
    joia2 = {(23, 37), (24, 37), (23, 38), (24, 38), (23, 39), (24, 39)}

    def quadro(f):
        qd = TR.vazio(TW, TW)
        ouro = set()
        for i in (3, 2, 1, 0):
            pm = TR.sim(penas[i])
            TR.camada(qd, pm, PEDRA)
            (tx, ty), (bx, by) = TR.PENAS[i]
            pontas = {(x, y) for x, y in pm if math.hypot(min(x, TW - 1 - x) - tx, y - ty) < 3.2}
            TR.relevo(qd, pontas, OURO, todo=pm)
            ouro |= pontas
            for t in range(4, 12):
                x = round(tx + (bx - tx) * t / 16.0)
                y = round(ty + (by - ty) * t / 16.0)
                for xx in (x, TW - 1 - x):
                    if (xx, y) in pm and (xx, y) not in pontas:
                        qd[y][xx] = PEDRA[2]
        TR.camada(qd, encosto, PEDRA)
        aro = {p for p in encosto if any((p[0] + dx, p[1] + dy) not in encosto for dx, dy in V4)}
        TR.relevo(qd, aro, OURO, todo=encosto)
        ouro |= aro
        TR.relevo(qd, painel_aro, OURO, todo=painel_aro | painel)
        for x, y in painel_aro:
            qd[y][x] = OURO[0] if (y == 11 or x == 18) else OURO[2]
        ouro |= painel_aro
        TR.relevo(qd, painel, VERM)
        for x, y in painel:
            if (x - 19) % 4 == 1 and (y - 12) % 4 == 1 and 13 <= y <= 27:
                qd[y][x] = VERM[2]
            if (x - 19) % 4 == 3 and (y - 12) % 4 == 3 and 13 <= y <= 27:
                qd[y][x] = VERM[2]
        TR.camada(qd, crista_o, OURO, contorno=TR.ESC)
        ouro |= crista_o - joia1
        for lado in (False, True):
            b = braco if not lado else TR.sim(braco) - braco
            TR.camada(qd, b, PEDRA)
            t = braco_tampa if not lado else TR.sim(braco_tampa) - braco_tampa
            TR.camada(qd, t, OURO)
            ouro |= t
            vx = 10 if not lado else TW - 1 - 10
            qd[22][vx] = TR.OURO_C
            qd[23][vx + (1 if not lado else -1)] = TR.OURO_C
        TR.camada(qd, base, PEDRA)
        faixa = {(x, 35) for x in range(15, 33)}
        TR.relevo(qd, faixa, (OURO[1], OURO[1], OURO[1]))
        ouro |= faixa
        TR.camada(qd, placa, OURO, contorno=TR.OURO_C)
        ouro |= placa
        TR.camada(qd, almofada, VERM, contorno=TR.VERM_C)
        for x in (15, 32):
            qd[33][x] = OURO[1]
            qd[34][x] = OURO[2]
            ouro |= {(x, 33), (x, 34)}
        TR.camada(qd, degrau, PEDRA, sem_baixo=False)
        for x in range(6, 42):
            qd[44][x] = OURO[1]
            ouro.add((x, 44))
        # brilho: faixa diagonal que atravessa TODO o ouro em 16 passos (laco: sai por um lado
        # no quadro 15 e entra pelo outro no 0); a faixa tem um nucleo branco de 1 px
        lo = min(x + y * 0.6 for x, y in ouro) - 3
        hi = max(x + y * 0.6 for x, y in ouro) + 1
        pos = lo + (hi - lo) * f / N_
        for x, y in ouro:
            v = x + y * 0.6
            if TR.dentro(qd, x, y) and pos <= v < pos + 3.5 and qd[y][x] in TR.CLAREIA:
                qd[y][x] = TR.CLAREIA[qd[y][x]]
        # joias: pulso lento + cintilada rapida (dois ritmos: nenhum quadro igual a outro)
        nivel = 1 + round(1.2 * math.sin(TAU * f / N_) + 0.6 * math.sin(TAU * 3 * f / N_ + 0.7))
        for js in (joia1, joia2):
            xm, ym = min(p[0] for p in js), min(p[1] for p in js)
            ymax = max(p[1] for p in js)
            for x, y in js:
                i = nivel
                if x == xm and y == ym or (x, y) == (xm + 1, ym) and js is joia2:
                    i += 1
                if y == ymax:
                    i -= 1
                qd[y][x] = TR.RUBI[max(0, min(3, i))]
        TR.pinta(qd, TR.borda_fora(joia2), TR.OURO_C)
        return qd

    return [quadro(f) for f in range(N_)]


# ================================================================= portais (portais.py)
_CHAMA_ORIG = PT.chama


def _chama_viva(q, cx, by, t, fase=0.0, alto=6):
    """A chama de portais.py com um 3o ritmo (1 volta) que impede o quadro q de repetir o 8-q."""
    h = alto + round(1.2 * PT.onda(t, fase, 2) + 0.6 * PT.onda(t, fase * 1.7 + 0.3, 3)
                     + 0.7 * PT.onda(t, fase + 0.1, 1))
    sway = round(0.9 * PT.onda(t, fase + 0.25, 1) + 0.45 * PT.onda(t, fase, 3))
    m, nucleo, miolo = set(), set(), set()
    for i in range(h):
        y = by - i
        frac = i / max(1, h - 1)
        meia = 1.6 * (1 - frac) ** 0.7 + 0.2
        dx = sway * frac
        for x in range(cx - 3, cx + 4):
            d = abs(x + 0.5 - (cx + 0.5 + dx))
            if d <= meia:
                m.add((x, y))
                if d <= meia - 1.0 and frac < 0.65:
                    miolo.add((x, y))
                if d <= 0.5 and frac < 0.35:
                    nucleo.add((x, y))
    PT.Cam(PT.CONT).add(m, "f77622").pinta(q)
    topo = min(yy for _, yy in m)
    for (x, y) in m:
        if y == topo:
            PT.put(q, x, y, "be4a2f")
    for (x, y) in miolo:
        PT.put(q, x, y, "feae34")
    for (x, y) in nucleo:
        PT.put(q, x, y, "fee761")
    # fagulha: sempre uma subindo da ponta da chama (duas que se revezam a cada 8 quadros,
    # cada uma num desvio para o lado), com 1 px de contorno escuro
    f = round(t * N)
    k = f % 8
    lado = 1 if f < 8 else -1
    fx = cx + lado * (1 + k // 3)
    fy = topo - 2 - k
    if k < 7:
        cor = "fee761" if k < 3 else ("feae34" if k < 5 else "f77622")
        for ox, oy in V4:
            if 0 <= fy + oy < PT.H and 0 <= fx + ox < PT.W and q[fy + oy][fx + ox] is None:
                PT.put(q, fx + ox, fy + oy, PT.CONT)
        PT.put(q, fx, fy, cor)


def _soleira(g):
    """A laje de pedra da soleira encosta no fim do quadro sem contorno: a linha de baixo e a
    beirada de pedra viram 181425 (familia da pedra)."""
    pedra = {c(h) for h in ("c0cbdc", "8b9bb4", "5a6988", "3a4466")}
    return anel_para(g, C_PEDRA, so=pedra)


def portal_escadaria():
    PT.chama = _chama_viva
    try:
        qs = [de_hex(PT.portal_escadaria(f)) for f in range(N)]
    finally:
        PT.chama = _CHAMA_ORIG
    return [_soleira(g) for g in qs]


def _portal_topo(f):
    """portal_topo de portais.py com os raios e os brilhinhos num ciclo de 16 (antes o ciclo
    dos brilhinhos era de 8 e o quadro 8 repetia o 0)."""
    W, H, put = PT.W, PT.H, PT.put
    t = f / N
    q = PT.vazio()
    pulso = PT.onda(t) + 0.35 * PT.onda(t, 0.2, 2)
    cx, cy = 31.5, 26
    for i in range(13):
        ang = math.pi + (i + 0.5) * math.pi / 13
        fase = (0.0 if i % 2 else 0.5) + i * 0.03
        comp = 33 + round(4 * PT.onda(t, fase))
        for d in range(20, comp):
            x = round(cx + math.cos(ang) * d)
            y = round(cy + math.sin(ang) * d * 0.85)
            if 0 <= x < W and 0 <= y < H:
                cor = "fee761" if d < comp - 5 else "feae34"
                if (d + i) % 2 and d > comp - 8:
                    continue
                put(q, x, y, cor)
    fora = PT.arco(10, 53, 7, 63, 21)
    vao = PT.arco(19, 44, 16, 63, 13)
    PT.Cam(PT.PRETO).add(fora, PT.PEDRA).pinta(q)
    PT.tijolos(q, fora - vao, ox=10, oy=7, sombra_x=47)
    anel_ = PT.arco(16, 47, 13, 63, 16) - vao
    anel_ = {(x, y) for (x, y) in anel_ if y < 32}
    PT.aduelas(q, anel_, 31.5, 29.5, n=9, cores=("fee761", "feae34", "f77622"), rejunte="be4a2f")
    for (x, y) in anel_:
        for ox, oy in ((1, 0), (-1, 0), (0, -1)):
            p = (x + ox, y + oy)
            if p not in anel_ and p not in vao and y + oy < 32:
                put(q, p[0], p[1], PT.REJUNTE)
    raio = 7.5 + 1.5 * pulso
    for (x, y) in vao:
        d = math.hypot((x + 0.5 - 32) * 1.0, (y - 27) * 0.8)
        if d < raio:
            cor = "ffffff"
        elif d < raio + 4:
            cor = "fee761" if (d < raio + 2 or (x + y) % 2) else "feae34"
        elif d < raio + 9:
            cor = "feae34" if (d < raio + 7 or (x + y) % 2) else "f77622"
        else:
            cor = "f77622"
        put(q, x, y, cor)
    for k in range(6):
        y = 58 - k * 5
        meia = 12.5 - k * 1.6
        for x in range(19, 45):
            d = abs(x + 0.5 - 32)
            if d <= meia:
                for yy in range(y, y + 5):
                    if (x, yy) not in vao:
                        continue
                    if yy == y:
                        cor = "ffffff" if k >= 3 else "c0cbdc"
                    elif yy == y + 1:
                        cor = "c0cbdc" if k >= 3 else "8b9bb4"
                    else:
                        cor = "8b9bb4" if k >= 3 else "5a6988"
                    if d > meia - 1:
                        cor = "5a6988" if k < 3 else "8b9bb4"
                    put(q, x, yy, cor)
    # brilhinhos: ciclo de 16 quadros, cada um acende 5 quadros (ponto, cruz, cruz grande,
    # cruz, ponto) em tempos diferentes
    for i, (x, y) in enumerate(((7, 20), (56, 18), (4, 40), (59, 42), (14, 4), (49, 5))):
        k = (f + i * 5 + (i // 3) * 2) % N
        if k < 5:
            put(q, x, y, "ffffff")
            if k in (1, 2, 3):
                for ox, oy in V4:
                    put(q, x + ox, y + oy, "fee761")
            if k == 2:
                for ox, oy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                    put(q, x + ox, y + oy, "feae34")
    PT.chao_pedra(q, 5, 58)
    return q


def portal_topo():
    return [_soleira(de_hex(_portal_topo(f))) for f in range(N)]


# ================================================================= saida
def pecas():
    return {
        "plantacao_milho": plantacao_milho(),
        "plantacao_repolho": plantacao_repolho(),
        "plantacao_cenoura": plantacao_cenoura(),
        "espantalho": espantalho(),
        "arvore_copa": arvore_copa(),
        "arbusto": arbusto(),
        "moinho_corpo": moinho_corpo(),
        "moinho_pas": moinho_pas(),
        "celeiro": celeiro(),
        "trono": trono(),
        "portal_escadaria": portal_escadaria(),
        "portal_topo": portal_topo(),
    }


def tira_img(qs):
    h, w = len(qs[0]), len(qs[0][0])
    im = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    px = im.load()
    for i, qd in enumerate(qs):
        for y in range(h):
            for x in range(w):
                if qd[y][x] is not None:
                    px[i * w + x, y] = tuple(qd[y][x])
    return im


def canvas(qd):
    cv = Canvas(len(qd[0]), len(qd))
    for y in range(cv.h):
        for x in range(cv.w):
            cv.px[y][x] = qd[y][x]
    return cv


def conferir(nome, qs):
    probs = []
    for i, qd in enumerate(qs):
        for y, row in enumerate(qd):
            for x, p in enumerate(row):
                if p is not None and (tuple(p) not in PAL or p[3] != 255):
                    probs.append((i, x, y, p))
    for p in probs[:5]:
        print("AVISO cor fora da paleta", nome, p)
    return len(probs)


FUNDO_PREVIA = (118, 194, 246, 255)


def folha(p, S=3):
    # tiras muito largas (moinho_pas, copa) vao em duas linhas de 8 quadros
    linhas = []
    for nome, qs in p.items():
        if len(qs) == 16 and len(qs[0][0]) * 16 > 1100:
            linhas += [tira_img(qs[:8]), tira_img(qs[8:])]
        else:
            linhas.append(tira_img(qs))
    W = max(t.width for t in linhas) + 8
    H = sum(t.height + 6 for t in linhas) + 4
    im = Image.new("RGBA", (W, H), FUNDO_PREVIA)
    y = 4
    for t in linhas:
        im.alpha_composite(t, (4, y))
        y += t.height + 6
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(OUT, "revisao_04.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    p = pecas()
    erros = 0
    for nome, qs in p.items():
        erros += conferir(nome, qs)
        d = distintos(qs)
        print("%-18s %2d quadros %3dx%-3d  %2d desenhos distintos" % (
            nome, len(qs), len(qs[0][0]), len(qs[0]), d))
        if len(qs) > 1:
            assert len(qs) == 16
            esc = 6 if len(qs[0][0]) <= 32 else (3 if len(qs[0][0]) <= 64 else 2)
            save_gif(os.path.join(OUT, "revisao_04_%s.gif" % nome), [canvas(q) for q in qs],
                     delay_cs=10, scale=esc, bg=FUNDO_PREVIA[:3])
    folha(p)
    if "--salvar" in sys.argv:
        os.makedirs(CENARIO, exist_ok=True)
        for nome, qs in p.items():
            tira_img(qs).save(os.path.join(CENARIO, nome + ".png"))
        print("salvo em assets/sprites/arte/cenario/:", ", ".join(sorted(p)))
    print("ok" if erros == 0 else "%d avisos" % erros)


if __name__ == "__main__":
    main()
