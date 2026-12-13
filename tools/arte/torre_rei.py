"""Pecas da torre do Rei Gaviao (o vilao que sequestrou a Pata; o pato sobe ate a sala do topo),
desenhadas direto em pixels do jogo (1 px do arquivo = 1 px do jogo), so com cores da Endesga 32,
contorno escuro de 1 px e luz vindo de cima/esquerda (mesmo jeito do fazenda.py).
Cada forma e uma MASCARA (conjunto de pixels) pintada com a rampa do material (claro, medio,
escuro): o tom claro sai sozinho na borda de cima/esquerda e o escuro na de baixo/direita; o
contorno de 1 px sai sozinho em volta da silhueta.
  porta_trono_grande 16 quadros 64x96: porta dupla de madeira escura com ferragens douradas,
                     emblema do gaviao e fechadura dourada. 0 = trancada; 1-3 = a fechadura
                     brilha, gira e solta; 4-15 = as folhas abrem para dentro; 15 = toda aberta
  chave_dourada      16 quadros 16x16: a chave especial (cabeca com rubi) girando e brilhando
  torre_muito_longe  1 quadro 12x45: a torre do fundo ainda mais longe (parallax)
  trono              16 quadros 48x48: trono de pedra e ouro, almofada vermelha, asas no
                     espaldar; um brilho corre no ouro e as joias pulsam
  estandarte         16 quadros 16x48: estandarte vermelho com gaviao dourado balancando
                     (origem: centro de CIMA, pende do suporte)
  tapete             16 quadros 16x8: trecho de tapete vermelho com barra dourada que emenda
                     com ele mesmo; um brilho dourado corre na barra (tambem emenda no tempo)
Origem: centro de baixo (menos o estandarte).
Uso: python tools/arte/torre_rei.py [--salvar]
  previa: tools/arte/saida/torre_rei.png (folha ampliada) e tools/arte/saida/torre_rei_<nome>.gif
  --salvar: grava as tiras 1:1 (PIL direto): porta_trono_grande e chave_dourada em
  assets/sprites/arte/, trono/estandarte/tapete em assets/sprites/arte/cenario/ e
  torre_muito_longe em assets/sprites/arte/fundo/"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
CENARIO = os.path.join(ARTE, "cenario")
FUNDO = os.path.join(ARTE, "fundo")
OUT = os.path.join(HERE, "saida")
N = 16  # quadros por animacao (a exigencia e 15 ou mais)

PALETA = [
    "be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633",
    "e43b44", "f77622", "feae34", "fee761", "63c74d", "3e8948", "265c42", "193c3e",
    "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
    "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = set(c(h) for h in PALETA)
assert len(PAL) == 32

# ---------------------------------------------------------------- cores (todas da Endesga 32)
ESC = c("181425")                                   # contorno da pedra e da madeira / o escuro
PEDRA = (c("8b9bb4"), c("5a6988"), c("3a4466"))     # luz, meio, sombra (como a coluna/tileset)
REJ = c("262b44")                                   # rejunte entre blocos
MADEIRA = (c("b86f50"), c("733e39"), c("3e2731"))   # madeira escura da porta
OURO = (c("fee761"), c("feae34"), c("f77622"))
OURO_C = c("733e39")                                # contorno do ouro
BRANCO = c("ffffff")
VERM = (c("f6757a"), c("e43b44"), c("a22633"))      # pano / almofada (como a bandeira)
VERM_C = c("3e2731")
RUBI = [c("a22633"), c("e43b44"), c("ff0044"), c("f6757a")]   # do escuro ao brilho

# escurecer um passo (folha da porta virando para dentro, longe da luz)
ESCURECE = {
    c("ffffff"): c("fee761"), c("fee761"): c("feae34"), c("feae34"): c("f77622"),
    c("f77622"): c("be4a2f"), c("be4a2f"): c("733e39"),
    c("b86f50"): c("733e39"), c("733e39"): c("3e2731"), c("3e2731"): c("181425"),
    c("181425"): c("181425"),
    c("f6757a"): c("e43b44"), c("e43b44"): c("a22633"), c("a22633"): c("3e2731"),
    c("ff0044"): c("e43b44"),
}
# clarear um passo (brilho correndo no ouro)
CLAREIA = {c("fee761"): BRANCO, c("feae34"): c("fee761"), c("f77622"): c("feae34"),
           BRANCO: BRANCO}

V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---------------------------------------------------------------- utilidades
def vazio(w, h):
    return [[None] * w for _ in range(h)]


def dentro(qd, x, y):
    return 0 <= y < len(qd) and 0 <= x < len(qd[0])


def pinta(qd, pts, cor):
    for x, y in pts:
        if dentro(qd, x, y):
            qd[y][x] = cor


def borda_fora(mask, sem_baixo=False):
    """Anel de 1 px (4-vizinhanca) em volta da mascara."""
    fundo = max(y for _, y in mask) if mask else 0
    b = set()
    for x, y in mask:
        for dx, dy in V4:
            p = (x + dx, y + dy)
            if p not in mask and not (sem_baixo and dy == 1 and y == fundo):
                b.add(p)
    return b


def relevo(qd, mask, rampa, todo=None):
    """Pinta a mascara com a rampa (luz, meio, sombra): luz onde o vizinho de cima/esquerda esta
    fora da mascara, sombra onde o de baixo/direita esta fora. 'todo' = mascara de referencia
    (por padrao a propria)."""
    ref = mask if todo is None else todo
    L, M, S = rampa
    for x, y in mask:
        if (x - 1, y) not in ref or (x, y - 1) not in ref:
            cor = L
        elif (x + 1, y) not in ref or (x, y + 1) not in ref:
            cor = S
        else:
            cor = M
        if dentro(qd, x, y):
            qd[y][x] = cor


def camada(qd, mask, rampa, contorno=ESC, sem_baixo=False):
    if contorno is not None:
        pinta(qd, borda_fora(mask, sem_baixo), contorno)
    relevo(qd, mask, rampa)


def mapa(linhas, x0, y0, letra=None):
    """Mapa de caracteres -> {(x, y): letra} (sem '.')."""
    out = {}
    for ly, row in enumerate(linhas):
        for lx, ch in enumerate(row):
            if ch != "." and (letra is None or ch in letra):
                out[(x0 + lx, y0 + ly)] = ch
    return out


def espelha_meio(meias):
    """Linhas simetricas de largura par a partir da metade esquerda."""
    return [m + m[::-1] for m in meias]


def brilho_estrela(qd, x, y, grande=False):
    """Estrelinha de brilho (cruz de 5 px; a grande tem bracos de 2 e miolo amarelo)."""
    pts = [(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
    pinta(qd, pts, BRANCO)
    if grande:
        pinta(qd, [(x - 2, y), (x + 2, y), (x, y - 2), (x, y + 2)], OURO[0])


# ---------------------------------------------------------------- emblema do gaviao
# Gaviao de asas abertas (heraldico), simetrico, 24 de largura: o meio cai na emenda das folhas.
EMBLEMA = espelha_meio([
    "..........HH",
    ".........HHH",
    "..W......HHH",
    ".WW.......HH",
    ".WWW....BBBB",
    "WWWWW..BBBBB",
    "WWWWWWWBBBBB",
    ".WWWWWWBBBBB",
    "..WW.WWWBBBB",
    "......WW.BBB",
    ".........BBB",
    "........BB.B",
    "........B..B",
])
EMBLEMA_PEQ = [          # 10x8 para o estandarte: gaviao de asas erguidas
    "....OO....",
    "O..OOOO..O",
    "OO..OO..OO",
    "OOO.OO.OOO",
    "OOOOOOOOOO",
    ".OOOOOOOO.",
    "...OOOO...",
    "..OO..OO..",
]


# ================================================================= 1. porta do trono
PW, PH = 64, 96
ARCO_Y = 30                      # onde o arco encontra os batentes
VAO_X0, VAO_X1 = 7, 56           # o vao (folhas) vai de 7 a 56; esquerda 7..31, direita 32..56
CHAO_Y = PH - 1


def _no_vao(x, y):
    if not (VAO_X0 <= x <= VAO_X1 and 14 <= y <= CHAO_Y):
        return False
    if y >= ARCO_Y:
        return True
    return ((x + 0.5 - 32) / 25.0) ** 2 + ((y + 0.5 - ARCO_Y) / 16.0) ** 2 <= 1.0


VAO = {(x, y) for x in range(PW) for y in range(PH) if _no_vao(x, y)}


def _batente():
    """Batente de blocos de pedra em arco, com pedra de fecho (rubi) no alto. Desenhado por cima
    das folhas (elas abrem para tras dele)."""
    ids = {}
    for y in range(PH):
        for x in range(PW):
            if (x, y) in VAO:
                continue
            if y < ARCO_Y:
                if ((x + 0.5 - 32) / 32.0) ** 2 + ((y + 0.5 - ARCO_Y) / 26.0) ** 2 > 1.0:
                    continue
                ang = math.atan2(-(y + 0.5 - ARCO_Y) / 21.0, (x + 0.5 - 32) / 28.5)
                ids[(x, y)] = ("a", min(6, int(ang / (math.pi / 7))))
            elif y >= PH - 7:
                ids[(x, y)] = ("b", x < 32)
            else:
                lado = x < 32
                k = (y - ARCO_Y + (0 if lado else 4)) // 8
                ids[(x, y)] = ("j", lado, k)
    for y in range(3, 17):       # pedra de fecho, saltando 1 px acima do arco
        for x in range(28, 36):
            if (x, y) not in VAO and not (y == 3 and x in (28, 35)):
                ids[(x, y)] = ("fecho",)
    return ids


BATENTE = _batente()


def pinta_batente(qd):
    F = set(BATENTE)
    for (x, y), i in BATENTE.items():
        viz = [(x + dx, y + dy) for dx, dy in V4]
        if any(p not in F and p not in VAO for p in viz) or any(p in VAO for p in viz):
            cor = ESC
        elif ((x + 1, y) in F and BATENTE[(x + 1, y)] != i) or \
                ((x, y + 1) in F and BATENTE[(x, y + 1)] != i):
            cor = REJ
        elif BATENTE.get((x - 1, y)) != i or BATENTE.get((x, y - 1)) != i:
            cor = PEDRA[0]
        elif BATENTE.get((x + 1, y)) != i or BATENTE.get((x, y + 1)) != i \
                or BATENTE.get((x + 2, y)) != i or BATENTE.get((x, y + 2)) != i:
            cor = PEDRA[2]
        else:
            cor = PEDRA[1]
        qd[y][x] = cor
    # rubi na pedra de fecho, num engaste de ouro
    eng = {(x, y) for x in range(30, 34) for y in range(7, 11)} - {(30, 7), (33, 7), (30, 10), (33, 10)}
    relevo(qd, eng, OURO)
    pinta(qd, borda_fora(eng), OURO_C)
    pinta(qd, [(31, 8)], RUBI[3])
    pinta(qd, [(32, 8), (31, 9)], RUBI[1])
    pinta(qd, [(32, 9)], RUBI[0])


def _folha_fechada():
    """Textura das duas folhas fechadas, em coordenadas absolutas do quadro (dict x,y -> cor)."""
    t = {}
    for x, y in VAO:
        esq = x <= 31
        u = x - (VAO_X0 if esq else 32)
        if esq and x == 31:
            cor = ESC                                    # fresta entre as folhas
        elif u % 5 == 4:
            cor = MADEIRA[2]                             # junta das tabuas
        elif u % 5 == 0:
            cor = MADEIRA[0]
        else:
            cor = MADEIRA[1]
            # veios da madeira: riscos verticais curtos (3 px), um por trecho de tabua
            if u % 5 in (2, 3) and (u % 5 == 2) == ((x // 5 + y // 13) % 2 == 0):
                trecho = (y + (x // 5) * 7) % 13
                if (x // 5 * 3 + y // 13) % 3 == 0 and 4 <= trecho <= 6:
                    cor = MADEIRA[2]
        t[(x, y)] = cor
    for x, y in VAO:                                     # sombra do arco por cima das folhas
        if (x, y - 1) not in VAO:
            t[(x, y)] = ESC
        elif (x, y - 2) not in VAO:
            t[(x, y)] = MADEIRA[2]
    # cintas douradas com cravos
    for y0 in (20, 73, 85):
        for x, y in VAO:
            if y0 <= y <= y0 + 2 and (x, y - 1) in VAO and x != 31:
                u = x - (VAO_X0 if x <= 31 else 32)
                cor = OURO[y - y0]
                if y == y0 + 1 and u % 5 == 2:
                    cor = OURO[0]
                    t[(x, y - 1)] = BRANCO
                t[(x, y)] = cor if not (y == y0 and u % 5 == 2) else BRANCO
        for x in range(VAO_X0, VAO_X1 + 1):
            if (x, y0 + 3) in VAO and t.get((x, y0 + 2)) in OURO + (BRANCO,):
                t[(x, y0 + 3)] = MADEIRA[2]
    # emblema do gaviao (cada metade com o seu relevo: a fresta parte o emblema no meio)
    em = mapa(EMBLEMA, 20, 30)
    for lado in (True, False):
        meia = {p for p in em if (p[0] <= 31) == lado}
        tmp = vazio(PW, PH)
        relevo(tmp, meia, OURO)
        for x, y in borda_fora(set(em)):
            if (x, y) in t and (x <= 31) == lado:
                t[(x, y)] = MADEIRA[2]
        for x, y in meia:
            t[(x, y)] = tmp[y][x]
    t[(30, 31)] = RUBI[1]                                 # olho
    t[(33, 31)] = RUBI[1]
    # suportes da tranca (ficam nas folhas)
    for x0 in (21, 40):
        sup = {(x, y) for x in range(x0, x0 + 3) for y in range(54, 62)}
        tmp = vazio(PW, PH)
        relevo(tmp, sup, OURO)
        for x, y in borda_fora(sup):
            t[(x, y)] = OURO_C
        for x, y in sup:
            t[(x, y)] = tmp[y][x]
        t[(x0 + 1, 55)] = BRANCO
        t[(x0 + 1, 60)] = OURO_C
    return t


FOLHA = _folha_fechada()
MEDALHA = {(x, y) for x in range(PW) for y in range(PH)
           if (x + 0.5 - 32) ** 2 + (y + 0.5 - 58) ** 2 <= 6.6 ** 2}
TRANCA = {(x, y) for x in range(18, 46) for y in (57, 58)}
FECHADURA = {(30, 54), (31, 54), (32, 54), (33, 54)} - {(30, 54), (33, 54)} | \
    {(x, y) for x in range(30, 34) for y in (55, 56)} | {(x, y) for x in (31, 32) for y in range(57, 61)}


def _gira90(pts):
    return {(89 - y, 26 + x) for x, y in pts}


def pinta_fechadura(qd, f):
    """Quadros 0-2: tranca e medalha; 1 = luz pela fechadura; 2 = a fechadura gira."""
    relevo(qd, TRANCA, OURO)
    pinta(qd, borda_fora(TRANCA), OURO_C)
    relevo(qd, MEDALHA, OURO)
    pinta(qd, borda_fora(MEDALHA), OURO_C)
    # anel interno de relevo
    for x, y in MEDALHA:
        if (x + 0.5 - 32) ** 2 + (y + 0.5 - 58) ** 2 <= 4.4 ** 2 and \
                (x + 0.5 - 32) ** 2 + (y + 0.5 - 58) ** 2 > 3.4 ** 2 and x + y > 89:
            qd[y][x] = OURO[2]
    buraco = FECHADURA if f != 2 else _gira90(FECHADURA)
    if f == 2:
        for x, y in MEDALHA:
            qd[y][x] = CLAREIA.get(qd[y][x], qd[y][x])
    pinta(qd, buraco, ESC if f != 1 else OURO[0])
    if f == 1:
        pinta(qd, [(31, 55), (32, 55), (31, 56)], BRANCO)
        brilho_estrela(qd, 27, 53)
    if f == 2:
        brilho_estrela(qd, 37, 52, grande=True)
        brilho_estrela(qd, 26, 63)


def pinta_estouro(qd, f):
    """Quadro 3: a fechadura solta num estouro de brilho; quadro 4: sobra de faiscas."""
    cx, cy = 32, 58
    if f == 3:
        for a in range(8):
            ang = a * math.pi / 4
            for r in (4, 5, 6) if a % 2 == 0 else (4, 5):
                x, y = round(cx - 0.5 + r * math.cos(ang)), round(cy - 0.5 + r * math.sin(ang))
                qd[y][x] = BRANCO if r < 6 else OURO[0]
        for x, y in ((31, 57), (32, 57), (31, 58), (32, 58)):
            qd[y][x] = BRANCO
        pinta(qd, [(30, 57), (33, 58), (31, 56), (32, 59)], OURO[0])
    elif f == 4:
        for x, y in ((25, 51), (38, 52), (24, 63), (39, 64), (32, 50)):
            pinta(qd, [(x, y), (x + 1, y)], OURO[0])


def _abre(f):
    """Fracao de abertura (0..1) das folhas no quadro f (abrem do 4 ao 15)."""
    if f <= 3:
        return 0.0
    t = (f - 3) / 12.0
    return 0.5 * t + 0.5 * (1 - math.cos(math.pi * t)) / 2


def porta_trono_grande():
    qs = []
    for f in range(N):
        qd = vazio(PW, PH)
        for x, y in VAO:                     # o escuro atras da porta (com um fio de chao)
            qd[y][x] = ESC if y < CHAO_Y - 3 else REJ
        th = _abre(f) * math.pi / 2
        larg = round(25 * math.cos(th))
        esc = 0 if th < math.radians(35) else (1 if th < math.radians(65) else 2)
        k = 0.22 * math.sin(th)              # o lado solto fica mais baixo (mais longe)
        cy = 58
        for lado in (True, False):
            for i in range(larg):
                u = (i + 0.5) * 25.0 / larg  # 0 = dobradica
                ui = min(24, int(u))
                xs = VAO_X0 + i if lado else VAO_X1 - i
                xa = VAO_X0 + ui if lado else VAO_X1 - ui
                s = 1.0 - k * (u / 25.0)
                for y in range(PH):
                    ya = int(math.floor(cy + (y + 0.5 - cy) / s))
                    if (xs, y) not in VAO or (xa, ya) not in FOLHA:
                        continue
                    cor = FOLHA[(xa, ya)]
                    if larg < 25 and ui == 24 and lado:
                        cor = MADEIRA[0]     # a quina da folha que abre pega luz
                    for _ in range(esc):
                        cor = ESCURECE.get(cor, cor)
                    qd[y][xs] = cor
        if f <= 2:
            pinta_fechadura(qd, f)
        pinta_estouro(qd, f)
        pinta_batente(qd)
        qs.append(qd)
    return qs


# ================================================================= 2. chave dourada
CHAVE = [
    "....GGG....",
    "..GGGGGGG..",
    ".GGGRRRGGG.",
    ".GGGERRGGG.",
    ".GGGRRSGGG.",
    "..GGGGGGG..",
    "....GGG....",
    "...GGGGG...",
    "....GGG....",
    "....GGG....",
    "....GGGGG..",
    "....GGG....",
    "....GGGGGG.",
    "....GGGGGG.",
]


def chave_dourada():
    qs = []
    base = mapa(CHAVE, 0, 0)
    for f in range(N):
        ang = 2 * math.pi * f / N
        co = math.cos(ang)
        qd = vazio(16, 16)
        cel = {}
        if abs(co) < 0.25:                   # de lado: uma tira fina
            for (x, y), ch in base.items():
                cel[(7, y + 1)] = "G"
            for y in range(2, 7):
                cel[(8, y)] = "G"
        else:
            meia = abs(co) * 5.5
            for sx in range(16):
                d = (sx + 0.5 - 8.0)
                if abs(d) > meia + 0.01:
                    continue
                u = 5.0 + d / co             # espelha quando esta de costas
                ui = int(math.floor(u + 0.5 - 0.5)) if co > 0 else int(math.floor(u))
                ui = max(0, min(10, ui))
                for y in range(14):
                    ch = base.get((ui, y))
                    if ch is not None:
                        if co < 0 and ch in "RES":
                            ch = "B"         # as costas da cabeca: ouro, sem rubi
                        cel[(sx, y + 1)] = ch
        ouro = {p for p, ch in cel.items() if ch in "GB"}
        tudo = set(cel)
        pinta(qd, borda_fora(tudo), OURO_C)
        relevo(qd, ouro, OURO, todo=tudo)
        for p, ch in cel.items():
            if ch == "B":
                qd[p[1]][p[0]] = OURO[2] if co < 0 else OURO[1]
        # rubi pulsando
        nivel = 1 + round(1.2 * math.sin(2 * math.pi * f / N))
        for (x, y), ch in cel.items():
            if ch in "RES":
                i = {"E": 2, "R": 1, "S": 0}[ch] + nivel - 1
                qd[y][x] = RUBI[max(0, min(3, i))]
        if abs(co) < 0.6:                    # meio de lado: tudo um tom mais escuro
            for x, y in ouro:
                qd[y][x] = ESCURECE.get(qd[y][x], qd[y][x])
        # brilho: faixa diagonal branca passando pela frente (quadros 14, 15, 0, 1, 2)
        fb = (f + 2) % N
        if fb <= 4:
            pos = fb * 4 - 2
            for x, y in ouro:
                if pos <= x + y - 6 <= pos + 1:
                    qd[y][x] = BRANCO
        qs.append(qd)
    return qs


# ================================================================= 3. torre muito longe
def torre_muito_longe():
    """Mesmo desenho de fundos.torre (torre_longe/torre_media), com medidas menores: a funcao e
    reaproveitada com uma entrada nova na tabela (sem mexer no fundos.py)."""
    import fundos
    fundos.TORRES["torre_muito_longe"] = (12, 45, 3, 5, 8, 3, 2, 1, 3, 2, (2, 3), (1, 2), False)
    big = fundos.torre("torre_muito_longe")      # vem ampliada 2x (grade de 32)
    w, h = big.w // 2, big.h // 2
    qd = vazio(w, h)
    for y in range(h):
        for x in range(w):
            qd[y][x] = big.px[y * 2][x * 2]
    return [qd]


# ================================================================= 4. trono
TW = 48


def sim(pts):
    return set(pts) | {(TW - 1 - x, y) for x, y in pts}


# penas da asa esquerda (ponta, base): capsulas que abrem para cima e para fora do encosto;
# a de cima fica na frente (desenhada por ultimo)
PENAS = [((2, 3), (17, 10)), ((1, 9), (17, 14)), ((2, 15), (17, 18)), ((6, 20), (17, 22))]


def _capsula(a, b, r):
    (ax, ay), (bx, by) = a, b
    pts = set()
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    for y in range(min(ay, by) - 3, max(ay, by) + 4):
        for x in range(min(ax, bx) - 3, max(ax, bx) + 4):
            t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L2))
            if math.hypot(x - (ax + t * (bx - ax)), y - (ay + t * (by - ay))) <= r:
                pts.add((x, y))
    return pts


def trono():
    penas = [_capsula(a, b, 1.6) for a, b in PENAS]
    encosto = set()
    for y in range(3, 35):
        meia = {3: 3, 4: 5, 5: 7, 6: 8}.get(y, 9)
        for x in range(24 - meia, 24 + meia):
            encosto.add((x, y))
    painel = {(x, y) for x in range(19, 29) for y in range(12, 29)}
    painel_aro = borda_fora(painel)
    crista = mapa([
        "..OOOO..",
        ".OOOOOO.",
        "OOOJJOOO",
        "OOJJJJOO",
        ".OOJJOO.",
        "..OOOO..",
    ], 20, 0)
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
        qd = vazio(TW, TW)
        ouro = set()
        for i in (3, 2, 1, 0):
            pm = sim(penas[i])
            camada(qd, pm, PEDRA)
            (tx, ty), (bx, by) = PENAS[i]
            pontas = {(x, y) for x, y in pm
                      if math.hypot(min(x, TW - 1 - x) - tx, y - ty) < 3.2}
            relevo(qd, pontas, OURO, todo=pm)
            ouro |= pontas
            # canhao da pena: risco de sombra ao longo do meio
            for t in range(4, 12):
                x = round(tx + (bx - tx) * t / 16.0)
                y = round(ty + (by - ty) * t / 16.0)
                for xx in (x, TW - 1 - x):
                    if (xx, y) in pm and (xx, y) not in pontas:
                        qd[y][xx] = PEDRA[2]
        camada(qd, encosto, PEDRA)
        aro = {p for p in encosto if any((p[0] + dx, p[1] + dy) not in encosto for dx, dy in V4)}
        relevo(qd, aro, OURO, todo=encosto)
        ouro |= aro
        relevo(qd, painel_aro, OURO, todo=painel_aro | painel)
        for x, y in painel_aro:              # o aro do painel e uma moldura: luz em cima/esq.
            qd[y][x] = OURO[0] if (y == 11 or x == 18) else OURO[2]
        ouro |= painel_aro
        relevo(qd, painel, VERM)
        for x, y in painel:                  # capitone: botoes em losango
            if (x - 19) % 4 == 1 and (y - 12) % 4 == 1 and 13 <= y <= 27:
                qd[y][x] = VERM[2]
            if (x - 19) % 4 == 3 and (y - 12) % 4 == 3 and 13 <= y <= 27:
                qd[y][x] = VERM[2]
        camada(qd, crista_o, OURO, contorno=ESC)
        ouro |= crista_o - joia1
        for lado in (False, True):
            b = braco if not lado else sim(braco) - braco
            camada(qd, b, PEDRA)
            t = braco_tampa if not lado else sim(braco_tampa) - braco_tampa
            camada(qd, t, OURO)
            ouro |= t
            # voluta na tampa
            vx = 10 if not lado else TW - 1 - 10
            qd[22][vx] = OURO_C
            qd[23][vx + (1 if not lado else -1)] = OURO_C
        camada(qd, base, PEDRA)
        faixa = {(x, 35) for x in range(15, 33)}
        relevo(qd, faixa, (OURO[1], OURO[1], OURO[1]))
        ouro |= faixa
        camada(qd, placa, OURO, contorno=OURO_C)
        ouro |= placa
        camada(qd, almofada, VERM, contorno=VERM_C)
        for x in (15, 32):                   # borlas
            qd[33][x] = OURO[1]
            qd[34][x] = OURO[2]
            ouro |= {(x, 33), (x, 34)}
        camada(qd, degrau, PEDRA, sem_baixo=False)
        for x in range(6, 42):               # fio de ouro na beira do degrau
            qd[44][x] = OURO[1]
            ouro.add((x, 44))
        # brilho correndo no ouro (faixa diagonal), so nos pixels de ouro
        pos = f * 7 - 14
        for x, y in ouro:
            if dentro(qd, x, y) and pos <= x + y * 0.6 < pos + 3 and qd[y][x] in CLAREIA:
                qd[y][x] = CLAREIA[qd[y][x]]
        # joias pulsando
        nivel = 1 + round(1.4 * math.sin(2 * math.pi * f / N))
        for js in (joia1, joia2):
            xm, ym = min(p[0] for p in js), min(p[1] for p in js)
            for x, y in js:
                i = 1 + nivel - 1
                if x == xm and y == ym or (x, y) == (xm + 1, ym) and js is joia2:
                    i += 1
                if y == max(p[1] for p in js):
                    i -= 1
                qd[y][x] = RUBI[max(0, min(3, i))]
        pinta(qd, borda_fora(joia2), OURO_C)
        return qd

    return [quadro(f) for f in range(N)]


# ================================================================= 5. estandarte
def estandarte():
    W, H = 16, 48
    pano = set()
    for y in range(3, 47):
        for x in range(2, 14):
            d = y - 41                       # rabo de andorinha (corte em V embaixo)
            if d > 0 and 8 - d <= x <= 7 + d:
                continue
            pano.add((x, y))
    trim = {(x, y) for x, y in pano if y in (5, 38)}
    emb = mapa(EMBLEMA_PEQ, 3, 17)
    qs = []
    for f in range(N):
        fase = 2 * math.pi * f / N

        def dx(y):
            # metade de cima (com o emblema) parada; a de baixo balanca ate 2 px na ponta
            t = max(0.0, (y - 24) / 22.0)
            return round(2.0 * t * math.sin(fase - t * 1.5))

        qd = vazio(W, H)
        mov = {}
        for x, y in pano:
            mov[(x + dx(y), y)] = (x, y)
        mpano = set(mov)
        pinta(qd, borda_fora(mpano), VERM_C)
        relevo(qd, mpano, VERM)
        # dobras do pano: uma luz e uma sombra verticais que seguem o balanco
        for (x, y), (ox, oy) in mov.items():
            if ox == 5 and qd[y][x] == VERM[1]:
                qd[y][x] = VERM[0]
            if ox == 10 and qd[y][x] == VERM[1]:
                qd[y][x] = VERM[2]
        for (x, y), (ox, oy) in mov.items():
            if (ox, oy) in trim and 2 < ox < 13:
                qd[y][x] = OURO[1] if oy == 5 else OURO[2]
            if oy in (4, 39) and 2 < ox < 13 and (ox, oy) in pano:
                qd[y][x] = OURO[0] if oy == 4 else OURO[1]
        em = {(x + dx(y), y) for (x, y) in emb}
        pinta(qd, {p for p in borda_fora(em) if p in mpano}, VERM[2])
        relevo(qd, em, OURO)
        qd[18][8 + dx(18)] = VERM[2]                # olho
        # varao de madeira com pontas de ouro
        varao = {(x, 1) for x in range(2, 14)}
        pinta(qd, borda_fora(varao), VERM_C)
        for x, y in varao:
            qd[y][x] = MADEIRA[0] if x < 8 else MADEIRA[1]
        for x0 in (0, 14):
            bola = {(x0, 1), (x0 + 1, 1), (x0, 0), (x0 + 1, 0), (x0, 2), (x0 + 1, 2)}
            for x, y in bola:
                qd[y][x] = OURO_C
            qd[1][x0] = OURO[0] if x0 == 0 else OURO[1]
            qd[1][x0 + 1] = OURO[1] if x0 == 0 else OURO[2]
        # aneis prendendo o pano
        for x in (4, 8, 11):
            qd[2][x] = OURO[1]
        qs.append(qd)
    return qs


# ================================================================= 6. tapete
def tapete():
    W, H = 16, 8
    qs = []
    for f in range(N):
        qd = vazio(W, H)
        for x in range(W):
            qd[0][x] = VERM_C
            qd[1][x] = OURO[0]
            qd[2][x] = OURO[2]
            qd[3][x] = VERM[0]
            qd[4][x] = VERM[1]
            qd[5][x] = VERM[2]
            qd[6][x] = OURO[1]
            qd[7][x] = VERM_C
            m = x % 8                        # losangos no pano (repetem a cada 8)
            if m == 4:
                qd[3][x] = VERM[1]
                qd[4][x] = OURO[1]
                qd[5][x] = VERM[1]
            elif m in (3, 5):
                qd[4][x] = VERM[2]
            if x % 4 == 1:                   # franjinha/costura na barra de baixo
                qd[6][x] = OURO[2]
        # brilho dourado correndo na barra (1 px por quadro: emenda no espaco e no tempo)
        for k, (yy, off) in enumerate(((1, 0), (2, -1), (1, 1), (6, 3), (6, 4))):
            x = (f + off) % W
            if yy == 1:
                qd[yy][x] = BRANCO
            elif yy == 2:
                qd[yy][x] = OURO[0]
            else:
                qd[yy][x] = OURO[0] if k == 3 else BRANCO
        qs.append(qd)
    return qs


# ================================================================= saida
DESTINO = {
    "porta_trono_grande": ARTE, "chave_dourada": ARTE, "torre_muito_longe": FUNDO,
    "trono": CENARIO, "estandarte": CENARIO, "tapete": CENARIO,
}
FUNDO_PREVIA = {"torre_muito_longe": (118, 194, 246)}
PAREDE = (38, 43, 68)       # #262b44, a parede de dentro da torre


def pecas():
    return {
        "porta_trono_grande": porta_trono_grande(),
        "chave_dourada": chave_dourada(),
        "torre_muito_longe": torre_muito_longe(),
        "trono": trono(),
        "estandarte": estandarte(),
        "tapete": tapete(),
    }


def tira_img(qs):
    h, w = len(qs[0]), len(qs[0][0])
    im = Image.new("RGBA", (w * len(qs), h), (0, 0, 0, 0))
    for i, qd in enumerate(qs):
        for y in range(h):
            for x in range(w):
                if qd[y][x] is not None:
                    im.putpixel((i * w + x, y), qd[y][x])
    return im


def canvas(qd):
    cv = Canvas(len(qd[0]), len(qd))
    for y in range(cv.h):
        for x in range(cv.w):
            cv.px[y][x] = qd[y][x]
    return cv


def conferir(nome, qs):
    """Cor fora da paleta e pixel solto (sem nenhum vizinho em 8-viz.)."""
    probs = []
    for i, qd in enumerate(qs):
        h, w = len(qd), len(qd[0])
        for y in range(h):
            for x in range(w):
                p = qd[y][x]
                if p is None:
                    continue
                if p not in PAL:
                    probs.append((i, x, y, "cor fora da paleta %r" % (p,)))
                viz = sum(1 for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy)
                          and 0 <= x + dx < w and 0 <= y + dy < h and qd[y + dy][x + dx] is not None)
                if viz == 0:
                    probs.append((i, x, y, "pixel solto"))
    for p in probs[:8]:
        print("AVISO", nome, p)
    return probs


def folha(p, S=4):
    """Folha de previa: cada peca numa linha, todos os quadros, sobre a parede da torre."""
    tiras = [(nome, tira_img(qs)) for nome, qs in p.items()]
    W = max(t.width for _, t in tiras) + 8
    H = sum(t.height + 8 for _, t in tiras) + 4
    im = Image.new("RGBA", (W, H), PAREDE + (255,))
    y = 4
    for nome, t in tiras:
        if nome in FUNDO_PREVIA:
            im.paste(FUNDO_PREVIA[nome] + (255,), (2, y - 2, 6 + t.width, y + t.height + 2))
        im.alpha_composite(t, (4, y))
        y += t.height + 8
    im.resize((W * S, H * S), Image.NEAREST).save(os.path.join(OUT, "torre_rei.png"))


# Pecas que hoje sao gravadas por um revisao_*.py: o --salvar daqui pula essas (senao regravaria a
# versao velha por cima da nova). As funcoes deste arquivo continuam valendo (revisao_03/04 importam).
OBSOLETOS = {"chave_dourada": "revisao_03", "trono": "revisao_04"}


def main():
    p = pecas()
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for nome, qs in p.items():
        assert len(qs) >= 15 or nome == "torre_muito_longe", nome
        total += len(conferir(nome, qs))
        w, h = len(qs[0][0]), len(qs[0])
        esc = 12 if w <= 16 and h <= 16 else (8 if h <= 48 else 5)
        save_gif(os.path.join(OUT, "torre_rei_%s.gif" % nome), [canvas(q) for q in qs],
                 delay_cs=8 if nome != "porta_trono_grande" else 10, scale=esc,
                 bg=FUNDO_PREVIA.get(nome, PAREDE))
        print("%-18s %2d quadros %dx%d" % (nome, len(qs), w, h))
    folha(p)
    if "--salvar" in sys.argv:
        salvos = []
        for nome, qs in p.items():
            if nome in OBSOLETOS:
                print("PULEI %s (agora e do %s)" % (nome, OBSOLETOS[nome]))
                continue
            os.makedirs(DESTINO[nome], exist_ok=True)
            tira_img(qs).save(os.path.join(DESTINO[nome], nome + ".png"))
            salvos.append(nome)
        print("salvo:", ", ".join(sorted(salvos)))
    print("ok" if total == 0 else "%d avisos" % total)


if __name__ == "__main__":
    main()
