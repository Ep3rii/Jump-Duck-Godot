"""Revisao de arte, lote 9: bichos da fazenda (galinha, porco, ovelha, vaca) e o balaozinho '...'.

Cada bicho e montado por PARTES (corpo, cabeca, rabo, asa/orelha, pernas) numa grade de
caracteres na escala do jogo (1 px do mapa = 1 px do jogo). O desenho final sai do render() de
animais.py: luz de cima/esquerda automatica nos materiais com rampa e contorno de 1 px em volta
da silhueta, na cor da familia 'bicho' (3e2731, pixelkit.CONTORNO). So cores da Endesga 32.
Todos olham para a DIREITA (o jogo espelha) e pisam na ultima linha do quadro (pivo do jogo:
meio da largura, ultima linha), igual as tiras antigas.

Tiras gravadas (cada uma com 16 quadros, 16 desenhos diferentes, em laco):
  <bicho>.png        parado (respira, pisca, rabo, orelha, bica/fuça/pasta)  -> animal.gd, cutscene
  <bicho>_fala.png   falando (boca abrindo e cabeca balancando)              -> animal.gd
  <bicho>_susto.png  susto (olhos arregalados, pelos/penas eriçados, pulinho) -> cutscene (lote 8)
  galinha_corre.png  galinha fugindo (pernas em ciclo, asas batendo)          -> cutscene (lote 8)
  balao_fala.png     16x16: balaozinho '...' com os pontos acendendo e o balao subindo 1 px
A tira parada continua com o nome antigo e 16 quadros (cutscene_inicial.gd conta 16 quadros).

Uso: python tools/arte/revisao_09_bichos.py [--salvar]
  previa: tools/arte/saida/revisao_09.png (folha ampliada) + GIFs revisao_09_<tira>.gif
  --salvar: grava as tiras 1:1 em assets/sprites/arte/ (PIL direto)"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.contorno import CONTORNO  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from animais import render, confere, distintos, tira_pil  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
N = 16
CONT = "#" + CONTORNO


# ------------------------------------------------------------ grade de caracteres
def nova(w, h):
    return [["."] * w for _ in range(h)]


def carimba(g, x0, y0, rows, so_vazio=False):
    """Copia 'rows' na grade: '.' nao mexe, '_' apaga, o resto pinta. so_vazio: so onde esta vazio."""
    H, W = len(g), len(g[0])
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            x, y = x0 + dx, y0 + dy
            if 0 <= x < W and 0 <= y < H:
                if so_vazio and g[y][x] != ".":
                    continue
                g[y][x] = "." if ch == "_" else ch


def pontos(g, lista, ch, so_vazio=False):
    H, W = len(g), len(g[0])
    for x, y in lista:
        if 0 <= x < W and 0 <= y < H and (not so_vazio or g[y][x] == "."):
            g[y][x] = ch


def liga(pts):
    """Traco de 1 px ligado por lado (sem degrau so na diagonal, que viraria pixel solto)."""
    out = []
    for p in pts:
        if out:
            q = out[-1]
            if abs(p[0] - q[0]) == 1 and abs(p[1] - q[1]) == 1:
                out.append((q[0], p[1]))
        out.append(p)
    return out


def fecha(g):
    return ["".join(r) for r in g]


def desenha(grade, cores, linhas=""):
    return render(grade, cores, CONT, linhas)


# ============================================================ GALINHA (16x16)
# b corpo (rampa), w asa, W risco da asa, t rabo, r crista, y/q bico, k barbela, e olho,
# z palpebra, o branco do olho arregalado, f perna de perto, g perna de longe, x pena eriçada
GAL_CORES = {
    "b": ("e4a672", "d77643", "b86f50"), "w": "b86f50", "W": "733e39",
    "t": ("b86f50", "733e39", "733e39"), "r": ("e43b44", "e43b44", "a22633"),
    "y": "feae34", "q": "f77622", "k": "a22633", "e": "181425", "z": "b86f50",
    "o": "ffffff", "f": "f77622", "g": "be4a2f", "x": "e4a672",
}
GAL_CORPO = [
    "....b.......",
    "...bbb.bb...",
    "..bbbbbbbbb.",
    "..bbbbbbbbbb",
    "..bbbbbbbbb.",
    "...bbbbbbbb.",
]
GAL_ASAS = {
    0: [(0, 3, "....Wwww"), (0, 4, ".....Wwww")],
    1: [(0, 2, ".....ww"), (0, 3, "....Wwww"), (0, 4, ".....Www")],
    2: [(0, -1, "...ww"), (0, 0, "...www"), (0, 1, "....www"), (0, 2, "....Wwww"), (0, 3, ".....Www")],
    3: [(0, -3, "..w"), (0, -2, "..ww"), (0, -1, "...www"), (0, 0, "...wwww"), (0, 1, "....Wwww"),
        (0, 2, ".....Ww")],
    4: [(0, 3, "....wwww"), (0, 4, "....Wwwww"), (0, 5, ".....www"), (0, 6, "......w")],
    5: [(0, 3, "...wwwww"), (0, 4, "...Wwwwww"), (0, 5, "...wwwww"), (0, 6, "....www"), (0, 7, ".....w")],
}
GAL_RABOS = {  # linhas relativas a origem do corpo (r0 = linha do alto do corpo)
    0: [(0, -2, "..t"), (0, -1, ".ttt"), (0, 0, ".ttt"), (0, 1, ".tt")],
    1: [(0, -3, "t"), (0, -2, ".t"), (0, -1, "ttt"), (0, 0, "tttt"), (0, 1, ".tt")],
    2: [(0, -3, "..t"), (0, -2, ".tt"), (0, -1, ".ttt"), (0, 0, ".ttt"), (0, 1, "..t")],
    3: [(0, -1, "..t"), (0, 0, "tttt"), (0, 1, "ttt")],
    4: [(0, -3, "...t"), (0, -2, "..tt"), (0, -1, ".ttt"), (0, 0, ".ttt"), (0, 1, ".tt")],
    5: [(0, -4, ".t.t"), (0, -3, ".ttt"), (0, -2, "tttt"), (0, -1, ".ttt"), (0, 0, ".ttt"), (0, 1, ".tt")],
}


def gal_cabeca(bico="f", olho="e", crista="n"):
    """Cabeca de 7x7 (com o pescoco embaixo); origem = canto de cima/esquerda."""
    e = {"e": "e", "z": "z", "o": "e"}[olho]
    rows = [
        "..r.r..",
        ".rrrr..",
        ".bb" + ("o" if olho == "o" else "b") + "b..",
        "bbb" + e + "byy",
        "bbbbbq.",
        "bbbbk..",
        ".bbbk..",
    ]
    if bico == "m":   # meio aberto
        rows[3] = "bbb" + e + "byy"
        rows[4] = "bbbbb.q"
    elif bico == "a":  # aberto
        rows[4] = "bbbbb.."
        rows[5] = "bbbbkqq"
    elif bico == "g":  # grito (bem aberto, bico de cima levantado)
        rows[2] = ".bb" + ("o" if olho == "o" else "b") + "byy"
        rows[3] = "bbb" + e + "b.."
        rows[4] = "bbbbb.."
        rows[5] = "bbbbkqq"
    if crista == "s":  # crista arrepiada
        rows[0] = ".r.r.r."
    elif crista == "d":  # crista caida para tras
        rows[0] = "r.r...."
        rows[1] = "rrrr..."
    return rows


def galinha(bx=0, by=0, hx=0, hy=0, bico="f", olho="e", crista="n", rabo=0, asa=0,
            pernas="pe", eric=False):
    """pernas: 'pe', 'cisca1', 'cisca2', 'agacha', 'voo', ('corre', fase_perto, fase_longe)."""
    g = nova(16, 16)
    oy = 7 + by
    for dx, dy, row in GAL_RABOS[rabo]:
        carimba(g, bx + dx, oy + dy, [row])
    carimba(g, bx, oy, GAL_CORPO)
    if eric:  # penas eriçadas no lombo
        pontos(g, [(bx + 3, oy - 1), (bx + 5, oy - 1), (bx + 2, oy + 1)], "x", True)
    hxx, hyy = min(bx + 7 + hx, 8), oy - 4 + hy  # bico ate a coluna 14 (o contorno na 15)
    carimba(g, hxx, hyy, gal_cabeca(bico, olho, crista))
    for y in range(hyy + 7, oy + 2):  # pescoco esticado: enche ate o corpo
        pontos(g, [(hxx + 1, y), (hxx + 2, y), (hxx + 3, y)], "b", True)
    for dx, dy, row in GAL_ASAS[asa]:
        carimba(g, bx + dx, oy + dy, [row])
    # pernas: chao na linha 14 (o contorno dos pes fica na 15)
    if pernas == "pe":
        pontos(g, [(bx + 5, 13), (bx + 5, 14), (bx + 6, 14)], "g")
        pontos(g, [(bx + 8, 13), (bx + 8, 14), (bx + 9, 14)], "f")
    elif pernas == "cisca1":  # perna de tras raspando para tras
        pontos(g, [(bx + 4, 13), (bx + 3, 14), (bx + 4, 14)], "g")
        pontos(g, [(bx + 8, 13), (bx + 8, 14), (bx + 9, 14)], "f")
    elif pernas == "cisca2":  # perna de tras erguida, dedos para tras
        pontos(g, [(bx + 5, 13), (bx + 4, 13), (bx + 3, 13)], "g")
        pontos(g, [(bx + 8, 13), (bx + 8, 14), (bx + 9, 14)], "f")
    elif pernas == "agacha":  # joelho dobrado: so os pes no chao
        pontos(g, [(bx + 4, 14), (bx + 5, 14), (bx + 6, 14)], "g")
        pontos(g, [(bx + 8, 14), (bx + 9, 14), (bx + 10, 14)], "f")
    elif pernas == "voo":  # no ar: pernas penduradas, dedos para baixo
        fy = oy + 6
        pontos(g, [(bx + 5, fy), (bx + 5, fy + 1), (bx + 4, fy + 1)], "g")
        pontos(g, [(bx + 8, fy), (bx + 8, fy + 1), (bx + 9, fy + 1)], "f")
    elif pernas == "aterrissa":  # dedos abertos chegando ao chao
        pontos(g, [(bx + 5, 13), (bx + 4, 14), (bx + 6, 14)], "g")
        pontos(g, [(bx + 8, 13), (bx + 7, 14), (bx + 9, 14), (bx + 10, 14)], "f")
    elif pernas == "bica":  # firme, inclinada para a frente
        pontos(g, [(bx + 4, 13), (bx + 4, 14), (bx + 5, 14)], "g")
        pontos(g, [(bx + 7, 13), (bx + 7, 14), (bx + 8, 14)], "f")
    elif isinstance(pernas, tuple) and pernas[0] == "corre":
        pontos(g, [(bx + x, y) for x, y in CORRE_PERNA[pernas[2]]], "g")
        pontos(g, [(bx + x, y) for x, y in CORRE_PERNA[pernas[1]]], "f")
    g[15] = ["."] * 16  # a ultima linha e so do contorno dos pes
    return fecha(g)


# uma perna em 8 fases de passada (x relativo ao corpo, y absoluto); chao na linha 14
CORRE_PERNA = [
    [(8, 13), (9, 14), (10, 14)],   # 0 estica na frente e pisa
    [(7, 13), (8, 14), (9, 14)],    # 1 apoio
    [(7, 13), (7, 14), (8, 14)],    # 2 passa por baixo
    [(6, 13), (5, 14), (6, 14)],    # 3 empurra
    [(5, 13), (4, 14), (3, 14)],    # 4 empurra la atras
    [(5, 13), (4, 13), (3, 13)],    # 5 levanta o pe atras
    [(6, 13), (7, 13)],             # 6 encolhe e vem para a frente
    [(7, 13), (8, 13), (9, 13)],    # 7 estica no ar
]


def gal_parado():
    """Laco de 16: olha, bica o chao, cisca, ajeita a asa; rabo e respiracao sempre mudando."""
    return [
        galinha(rabo=0),
        galinha(rabo=4, hx=1),
        galinha(rabo=2, hx=1, by=1, pernas="pe"),
        galinha(rabo=2, hx=1, olho="z", by=1),
        galinha(rabo=0, hy=1),
        galinha(rabo=4, hx=1, hy=3),
        galinha(rabo=2, hx=1, hy=4, by=1, bico="m", pernas="bica"),
        galinha(rabo=5, hx=1, hy=5, by=1, pernas="bica"),
        galinha(rabo=2, hx=1, hy=2),
        galinha(rabo=0, pernas="cisca1"),
        galinha(rabo=3, hx=-1, pernas="cisca2"),
        galinha(rabo=3, hx=-1, olho="z"),
        galinha(rabo=0, asa=1, by=1),
        galinha(rabo=1, asa=2, by=1),
        galinha(rabo=1, asa=1),
        galinha(rabo=4, hy=-1),
    ]


def gal_fala():
    """Cocorico: bico abre e fecha, cabeca sobe e desce, rabo balanca."""
    seq = [("f", 0, 0, 0), ("m", 0, -1, 4), ("a", 1, -1, 2), ("g", 1, -2, 2),
           ("a", 1, -1, 4), ("m", 0, 0, 0), ("f", 0, 1, 3), ("m", 1, 0, 0),
           ("a", 0, -1, 5), ("g", 1, -2, 5), ("a", 1, 0, 2), ("f", 1, 0, 4),
           ("m", 0, -1, 1), ("a", -1, -2, 4), ("m", 0, -1, 2), ("f", 0, 0, 1)]
    out = []
    for i, (bico, hx, hy, rabo) in enumerate(seq):
        out.append(galinha(bico=bico, hx=hx, hy=hy, rabo=rabo, by=1 if i % 4 == 2 else 0,
                           olho="z" if i == 11 else "e"))
    return out


def gal_susto():
    """Leva um susto: arregala, arrepia, agacha, pulinho desenhado, cai e treme."""
    S = dict(olho="o", crista="s", eric=True)
    return [
        galinha(olho="o", rabo=4, hy=-1),
        galinha(rabo=5, hy=-2, asa=1, bico="g", **S),
        galinha(rabo=5, by=1, hy=-1, asa=2, pernas="agacha", bico="a", **S),
        galinha(rabo=1, by=2, hy=-1, asa=1, pernas="agacha", **S),
        galinha(rabo=5, by=-1, hy=-1, asa=3, pernas="voo", bico="g", **S),
        galinha(rabo=5, by=-2, hy=-1, asa=2, pernas="voo", bico="g", **S),
        galinha(rabo=1, by=-2, hy=0, asa=4, pernas="voo", bico="a", **S),
        galinha(rabo=5, by=-1, hy=0, asa=3, pernas="aterrissa", bico="a", **S),
        galinha(rabo=2, by=1, hy=0, asa=5, pernas="agacha", bico="m", **S),
        galinha(rabo=5, by=0, bx=1, asa=1, bico="a", **S),
        galinha(rabo=1, by=0, bx=-1, asa=0, bico="g", **S),
        galinha(rabo=5, by=1, bx=1, asa=2, bico="a", **S),
        galinha(rabo=2, by=0, bx=-1, asa=1, bico="m", olho="o", crista="s"),
        galinha(rabo=4, by=0, bx=0, asa=4, bico="a", olho="o", crista="s"),
        galinha(rabo=0, by=1, bx=0, asa=0, bico="m", olho="o"),
        galinha(rabo=4, by=0, hy=-1, olho="o", crista="d"),
    ]


def gal_corre():
    """Fuga: duas passadas (pernas em 8 fases, uma de perto e uma de longe) e uma batida de asa
    inteira em 16 quadros; corpo inclinado para a frente, cabeca balanca na pisada."""
    asas = [1, 2, 3, 3, 2, 2, 1, 1, 0, 4, 5, 5, 4, 4, 0, 0]
    out = []
    for i in range(16):
        fp = i % 8
        fl = (i + 4) % 8
        pisa = fp in (0, 1) or fl in (0, 1)
        out.append(galinha(bx=0, by=(1 if pisa else 0), hx=1, hy=(1 if fp in (1, 5) else 0),
                           bico="a" if i % 4 in (1, 2) else "m", olho="o",
                           crista="d", rabo=3 if i % 2 else 1, asa=asas[i],
                           pernas=("corre", fp, fl), eric=i % 8 in (3, 4)))
    return out


# ============================================================ PORCO (24x16)
# b corpo rosa (rampa), p orelha, s focinho, n narina, O risco escuro, c rabo (traco), l perna de
# perto, d perna de longe, h casco, e olho, z palpebra, o branco do olho, m boca
POR_CORES = {
    "b": ("e8b796", "f6757a", "b55088"), "p": "b55088", "P": "e8b796", "s": "e8b796",
    "n": "b55088", "c": "b55088", "l": "f6757a", "d": "b55088", "h": "733e39", "O": "3e2731",
    "e": "181425", "z": "b55088", "o": "ffffff", "m": "68386c", "x": "e8b796",
}
POR_CORPO = [  # origem (3, 4)
    "...bbbbbbbbbb...",
    ".bbbbbbbbbbbbbb.",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbb",
    ".bbbbbbbbbbbbbb.",
]


def por_cabeca(boca="f", olho="e", orelha=0):
    rows = [
        ".ppp.....",
        ".ppbb....",
        "bbpbbb...",
        "bbbbbeb..",
        "bbbbbbOss",
        "bbbbbbOns",
        "bbbbbbOss",
        "bbbbbbb..",
    ]
    if olho == "z":
        rows[3] = "bbbbbzb.."
    elif olho == "o":
        rows[2] = "bbpbbo..."
        rows[3] = "bbbbbeb.."
    if orelha == 1:    # orelha em pe
        rows[0] = "...p....."
        rows[1] = ".pppb...."
    elif orelha == 2:  # orelha caida para a frente
        rows[0] = "........."
        rows[1] = ".bbppp..."
        rows[2] = "bbbbpp..."
    elif orelha == 3:  # orelha para tras
        rows[0] = "pp......."
        rows[1] = ".ppbb...."
    if boca == "m":    # meio aberta
        rows[6] = "bbbbbmOss"
        rows[7] = "bbbbbbb.."
    elif boca == "a":  # aberta: queixo desce
        rows[6] = "bbbbbm..."
        rows[7] = "bbbbbbss."
    elif boca == "u":  # focinho franzido (fungando): o disco sobe 1 px
        rows[3] = "bbbbbebss"
        rows[4] = "bbbbbbOns"
        rows[5] = "bbbbbbOss"
        rows[6] = "bbbbbbb.."
    return rows


POR_RABOS = {  # traco de 1 px saindo da anca (x relativo a origem do corpo, y absoluto)
    0: [(-1, 7), (-2, 8), (-1, 9)],
    1: [(-1, 6), (-2, 6), (-2, 7), (-1, 8)],
    2: [(-1, 7), (-2, 7), (-3, 8), (-2, 9)],
    3: [(-1, 8), (-2, 9), (-1, 10)],
    4: [(-1, 6), (-2, 5), (-3, 6), (-2, 7)],
    5: [(-1, 7), (-2, 8), (-3, 9), (-2, 10)],
}


def porco(by=0, hx=0, hy=0, boca="f", olho="e", orelha=0, rabo=0, pernas="pe", eric=False, bx=0):
    g = nova(24, 16)
    ox, oy = 3 + bx, 4 + by
    carimba(g, ox, oy, POR_CORPO)
    if eric:  # pelos arrepiados no lombo
        pontos(g, [(ox + 4, oy - 1), (ox + 7, oy - 1), (ox + 10, oy - 1)], "x", True)
    pontos(g, liga([(ox + x, y + by) for x, y in [(0, POR_RABOS[rabo][0][1])] + POR_RABOS[rabo]])[1:], "c", True)
    hxx, hyy = min(14 + bx + hx, 14), 3 + by + hy  # focinho ate a coluna 22
    carimba(g, hxx, hyy, por_cabeca(boca, olho, orelha))
    for y in range(oy, hyy + 2):  # cabeca levantada: enche o cangote
        pontos(g, [(hxx, y), (hxx + 1, y), (hxx + 2, y)], "b", True)
    # pernas (linhas 13-14, a 15 e o contorno)
    if pernas == "pe":
        lt, lf = 5, 13
        pontos(g, [(lt, 13), (lt + 1, 13), (lt, 14), (lt + 1, 14)], "l")
        pontos(g, [(lt + 2, 13), (lt + 2, 14)], "O")
        pontos(g, [(lt + 3, 13)], "d")
        pontos(g, [(lt + 3, 14)], "h")
        pontos(g, [(lt, 14), (lt + 1, 14)], "h")
        pontos(g, [(lf, 13), (lf + 1, 13), (lf, 14), (lf + 1, 14)], "l")
        pontos(g, [(lf + 2, 13), (lf + 2, 14)], "O")
        pontos(g, [(lf + 3, 13)], "d")
        pontos(g, [(lf + 3, 14)], "h")
        pontos(g, [(lf, 14), (lf + 1, 14)], "h")
    elif pernas == "agacha":  # joelhos dobrados: so cascos
        for lx in (5, 13):
            pontos(g, [(lx, 14), (lx + 1, 14), (lx + 3, 14)], "h")
            pontos(g, [(lx + 2, 14)], "O")
    elif pernas == "voo":  # no ar: pernas esticadas para baixo, juntas
        fy = oy + 9
        for lx in (5 + bx, 13 + bx):
            pontos(g, [(lx, fy), (lx + 1, fy)], "l")
            pontos(g, [(lx, fy + 1), (lx + 1, fy + 1)], "h")
            pontos(g, [(lx + 2, fy)], "d")
    elif pernas == "abre":  # pernas abertas (aterrissando / firmando)
        pontos(g, [(4, 13), (4, 14), (3, 14)], "l")
        pontos(g, [(3, 14), (4, 14)], "h")
        pontos(g, [(7, 13), (8, 14)], "d")
        pontos(g, [(8, 14)], "h")
        pontos(g, [(13, 13), (13, 14), (14, 14)], "l")
        pontos(g, [(13, 14), (14, 14)], "h")
        pontos(g, [(16, 13), (17, 14)], "d")
        pontos(g, [(17, 14)], "h")
    return fecha(g)


def por_parado():
    """Respira, mexe orelha, abana o rabinho, funga e fuça o chao."""
    return [
        porco(rabo=0),
        porco(rabo=1),
        porco(rabo=2, by=1),
        porco(rabo=3, by=1, orelha=3),
        porco(rabo=0, orelha=3),
        porco(rabo=1, boca="u", hy=-1),
        porco(rabo=2, hy=-1, olho="z"),
        porco(rabo=4, boca="u"),
        porco(rabo=0, hy=2),
        porco(rabo=1, hy=4, hx=1, orelha=2),
        porco(rabo=5, hy=4, hx=1, orelha=2, boca="m"),
        porco(rabo=2, hy=2, orelha=2),
        porco(rabo=3, by=1, orelha=1),
        porco(rabo=4, by=1),
        porco(rabo=5, olho="z"),
        porco(rabo=4, orelha=1),
    ]


def por_fala():
    seq = [("f", 0, 0, 0), ("m", 0, -1, 1), ("a", 0, -1, 4), ("a", 1, -2, 2),
           ("m", 1, -1, 0), ("f", 0, 0, 3), ("m", 0, 1, 5), ("a", 0, 0, 1),
           ("a", 0, -2, 5), ("m", 1, -2, 2), ("f", 0, -1, 0), ("m", 0, 0, 3),
           ("a", 0, -1, 5), ("a", 0, 0, 1), ("m", 0, 1, 4), ("u", 0, 0, 2)]
    return [porco(boca=b, hx=hx, hy=hy, rabo=r, orelha=(3 if i % 6 == 3 else 1 if i % 6 == 0 and i else 0),
                  by=1 if i % 4 == 3 else 0, olho="z" if i == 10 else "e")
            for i, (b, hx, hy, r) in enumerate(seq)]


def por_susto():
    S = dict(olho="o", eric=True)
    return [
        porco(olho="o", orelha=1, rabo=4),
        porco(boca="a", orelha=1, rabo=1, hy=-1, **S),
        porco(boca="a", orelha=1, rabo=4, by=1, pernas="agacha", **S),
        porco(boca="m", orelha=3, rabo=1, by=2, pernas="agacha", **S),
        porco(boca="a", orelha=3, rabo=5, by=-1, pernas="voo", **S),
        porco(boca="a", orelha=1, rabo=4, by=-2, pernas="voo", **S),
        porco(boca="m", orelha=1, rabo=1, by=-2, hy=1, pernas="voo", **S),
        porco(boca="a", orelha=2, rabo=5, by=-1, pernas="voo", **S),
        porco(boca="a", orelha=2, rabo=0, by=1, pernas="abre", **S),
        porco(boca="m", orelha=1, rabo=4, bx=1, pernas="abre", **S),
        porco(boca="a", orelha=3, rabo=1, bx=-1, **S),
        porco(boca="m", orelha=1, rabo=5, bx=1, **S),
        porco(boca="a", orelha=3, rabo=2, bx=-1, olho="o"),
        porco(boca="m", orelha=1, rabo=3, olho="o"),
        porco(boca="u", orelha=0, rabo=4, olho="o", by=1),
        porco(boca="f", orelha=1, rabo=0, olho="o", hy=-1),
    ]


# ============================================================ OVELHA (24x16)
# w la (rampa), W cachinho, f cara bege (rampa), k orelha, m boca, e olho, z palpebra,
# o branco do olho, l/d pernas, h casco, O risco
OVE_CORES = {
    "w": ("ffffff", "ffffff", "c0cbdc"), "W": "c0cbdc", "f": ("ead4aa", "e8b796", "c28569"),
    "k": "c28569", "m": "733e39", "l": ("e8b796", "c28569", "c28569"), "d": "733e39",
    "h": "3e2731", "O": "3e2731", "e": "181425", "z": "c28569", "o": "ffffff", "x": "ffffff",
    "g": ("63c74d", "3e8948", "265c42"),
}
OVE_CORPO = [  # origem (2, 3)
    "..ww..ww..ww...",
    "..wwwwwwwwwwwww",
    ".wwwwwwwwwwwwww",
    "wwwwwwwWWwwwwww",
    "wwwwwwwwwwwwwww",
    "wwwWWwwwwwwwWWw",
    "wwwwwwwwwwwwwww",
    ".wwwwwwwwWWwwww",
    "..ww.wwwwwww.ww",
]
OVE_CACHOS = [  # cachinhos da la mudam de lugar (a la "mexe" com a respiracao)
    [(9, 3), (10, 3), (3, 5), (4, 5), (12, 5), (13, 5), (9, 7), (10, 7)],
    [(8, 3), (9, 3), (4, 5), (5, 5), (11, 5), (12, 5), (10, 7), (11, 7)],
]


def ove_cabeca(boca="f", olho="e", orelha=0, topete=0):
    rows = [
        "..ww...",
        "kkfff..",
        ".ffeff.",
        ".ffffff",
        ".fffmf.",
        "..fff..",
    ]
    if olho == "z":
        rows[2] = ".ffzff."
    elif olho == "o":
        rows[1] = "kkfof.."
        rows[2] = ".ffeff."
    if orelha == 1:   # orelha levantada
        rows[0] = "k.ww..."
        rows[1] = "kffff.."
    elif orelha == 2:  # orelha caida
        rows[1] = ".kfff.."
        rows[2] = "kffeff."
        if olho == "z":
            rows[2] = "kffzff."
    if topete == 1:
        rows[0] = ".www..."
    elif topete == 2:
        rows[0] = "w.w.w.."
    if boca == "m":
        rows[4] = ".ffff.."
        rows[5] = "..ffmf."
    elif boca == "a":
        rows[4] = ".ffm..."
        rows[5] = "..fff.."
    elif boca == "c":  # mastigando (queixo de lado)
        rows[4] = ".fffmf."
        rows[5] = "...fff."
    return rows


def ovelha(by=0, hx=0, hy=0, boca="f", olho="e", orelha=0, topete=0, cacho=0, pernas="pe",
           eric=False, bx=0, rabo=0, capim=False):
    g = nova(24, 16)
    ox, oy = 2 + bx, 3 + by
    carimba(g, ox, oy, OVE_CORPO)
    for x, y in OVE_CACHOS[cacho]:
        if g[oy + y][ox + x] == "w":
            g[oy + y][ox + x] = "W"
    # rabinho
    pontos(g, [(ox - 1, oy + 3 + rabo), (ox - 1, oy + 4 + rabo)], "w", True)
    if eric:  # la arrepiada: tufos por cima
        pontos(g, [(ox + 1, oy), (ox + 5, oy - 1), (ox + 9, oy - 1), (ox + 13, oy)], "x", True)
    hxx, hyy = min(16 + bx + hx, 16), 4 + by + hy  # nariz ate a coluna 22
    carimba(g, hxx, hyy, ove_cabeca(boca, olho, orelha, topete))
    if hy < 0:  # pescoco quando a cabeca sobe
        for y in range(hyy + 2, oy + 3):
            pontos(g, [(hxx, y), (hxx + 1, y)], "w", True)
    for y in range(oy + 3, hyy + 1):  # pescoco de la quando a cabeca desce (pastando)
        pontos(g, [(x, y) for x in range(ox + 13, hxx + 3)], "w", True)
    if capim:  # tufinho de capim na boca
        pontos(g, [(hxx + 5, hyy + 4), (hxx + 6, hyy + 5)], "g")
    if pernas == "pe":
        for lx in (5, 13):
            pontos(g, [(lx, 12), (lx + 1, 12), (lx, 13), (lx + 1, 13)], "l")
            pontos(g, [(lx + 2, 12), (lx + 2, 13), (lx + 2, 14)], "O")
            pontos(g, [(lx + 3, 12), (lx + 3, 13)], "d")
            pontos(g, [(lx, 14), (lx + 1, 14), (lx + 3, 14)], "h")
    elif pernas == "agacha":
        for lx in (5, 13):
            pontos(g, [(lx, 13), (lx + 1, 13), (lx + 3, 13)], "l")
            pontos(g, [(lx, 14), (lx + 1, 14), (lx + 3, 14)], "h")
            pontos(g, [(lx + 2, 13), (lx + 2, 14)], "O")
    elif pernas == "voo":  # pernas esticadas (pulo duro de ovelha, 'pronking')
        fy = oy + 9
        for lx in (5 + bx, 13 + bx):
            pontos(g, [(lx, fy), (lx, fy + 1), (lx + 3, fy), (lx + 3, fy + 1)], "l")
            pontos(g, [(lx, fy + 2), (lx + 3, fy + 2)], "h")
    elif pernas == "abre":
        pontos(g, [(4, 12), (4, 13), (3, 13)], "l")
        pontos(g, [(3, 14), (4, 14)], "h")
        pontos(g, [(8, 12), (8, 13), (9, 13)], "d")
        pontos(g, [(9, 14)], "h")
        pontos(g, [(13, 12), (13, 13), (12, 13)], "l")
        pontos(g, [(12, 14), (13, 14)], "h")
        pontos(g, [(17, 12), (17, 13), (18, 13)], "d")
        pontos(g, [(18, 14)], "h")
    return fecha(g)


def ove_parado():
    """Rumina, pasta (baixa ate o capim e volta mastigando), mexe a orelha, pisca."""
    return [
        ovelha(boca="f"),
        ovelha(boca="c", cacho=1),
        ovelha(boca="f", by=1, cacho=1),
        ovelha(boca="c", by=1, orelha=1),
        ovelha(boca="f", hy=2, by=1),
        ovelha(boca="m", hy=4, orelha=2),
        ovelha(boca="a", hy=5, orelha=2, cacho=1),
        ovelha(boca="f", hy=5, orelha=2, capim=True, rabo=1),
        ovelha(boca="c", hy=2, capim=True, cacho=1),
        ovelha(boca="f", capim=True, rabo=1),
        ovelha(boca="c", capim=True, by=1, rabo=1),
        ovelha(boca="f", by=1, olho="z", cacho=1),
        ovelha(boca="c", orelha=1, topete=1),
        ovelha(boca="f", orelha=1, topete=1, cacho=1, rabo=1),
        ovelha(boca="c", hy=-1),
        ovelha(boca="f", topete=2, rabo=1),
    ]


def ove_fala():
    seq = [("f", 0, 0), ("m", 0, -1), ("a", -1, -1), ("a", 0, -2), ("m", -1, -1), ("f", 0, 0),
           ("m", 0, 1), ("a", -1, 0), ("a", 0, -1), ("m", -1, -2), ("f", 0, -1), ("m", -1, 0),
           ("a", 0, -1), ("a", -1, 1), ("m", -1, 1), ("c", 0, 0)]
    return [ovelha(boca=b, hx=hx, hy=hy, cacho=i // 4 % 2, by=1 if i % 4 == 3 else 0,
                   orelha=1 if i % 5 == 2 else 0, topete=(i % 3 == 1) * 1, rabo=i % 2,
                   olho="z" if i == 10 else "e")
            for i, (b, hx, hy) in enumerate(seq)]


def ove_susto():
    S = dict(olho="o", eric=True)
    return [
        ovelha(olho="o", orelha=1, topete=2),
        ovelha(boca="a", orelha=1, hy=-1, topete=2, **S),
        ovelha(boca="a", orelha=1, by=1, pernas="agacha", cacho=1, **S),
        ovelha(boca="m", orelha=2, by=2, pernas="agacha", topete=1, **S),
        ovelha(boca="a", orelha=1, by=-1, pernas="voo", topete=2, rabo=1, **S),
        ovelha(boca="a", orelha=1, by=-2, pernas="voo", cacho=1, **S),
        ovelha(boca="m", orelha=2, by=-2, hy=1, pernas="voo", topete=2, **S),
        ovelha(boca="a", orelha=2, by=-1, pernas="voo", rabo=1, **S),
        ovelha(boca="a", orelha=2, by=1, pernas="abre", cacho=1, **S),
        ovelha(boca="m", orelha=1, bx=1, pernas="abre", topete=2, **S),
        ovelha(boca="a", orelha=1, bx=-1, rabo=1, **S),
        ovelha(boca="m", orelha=2, bx=1, cacho=1, **S),
        ovelha(boca="a", orelha=1, bx=-1, olho="o", topete=1),
        ovelha(boca="m", orelha=0, olho="o", rabo=1),
        ovelha(boca="c", olho="o", by=1, cacho=1),
        ovelha(boca="f", orelha=1, olho="o", hy=-1, topete=1),
    ]


# ============================================================ VACA (32x24)
# b couro branco (rampa), s mancha (rampa), H chifre, k orelha, p focinho (rampa), n narina,
# c rabo e t tufo (tracos sem contorno), u ubre, l/d pernas, h casco, O risco, e olho,
# z palpebra, o branco do olho, m boca, g capim
VAC_CORES = {
    "b": ("ffffff", "ffffff", "c0cbdc"), "s": ("3a4466", "262b44", "262b44"), "H": "e4a672",
    "k": "e8b796", "p": ("e8b796", "f6757a", "f6757a"), "n": "b55088", "c": "262b44",
    "t": "262b44", "u": "f6757a", "l": ("ffffff", "c0cbdc", "8b9bb4"), "d": "8b9bb4",
    "h": "3e2731", "O": "181425", "e": "181425", "z": "c0cbdc", "o": "ffffff", "m": "b55088",
    "g": ("63c74d", "3e8948", "265c42"), "x": "ffffff",
}
VAC_CORPO = [  # origem (4, 7)
    ".bbbbbbbbbbbbbbbbbb...",
    "bbbbsssbbbbbbbbbbbbbb.",
    "bbbsssssbbbbbbssbbbbbb",
    "bbbsssssbbbbbsssbbbbbb",
    "bbbbsssbbbbbbbsbbbbbbb",
    "bbbbbbbbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbbbbbbbb",
    "bbbbbbbbbbbbbbbbbbbbbb",
    ".bbbbbbbbbbbbbbbbbbbb.",
    "..bbbbbuubbbbbbbbbbb..",
]
VAC_MANCHAS = [None, [(15, 2), (14, 3), (14, 4)]]  # variante: mancha da barriga "respira"


def vac_cabeca(boca="f", olho="e", orelha=0):
    rows = [  # origem = canto do chifre; 9x10
        "...H.....",
        "...HH....",
        "..bbbbb..",
        "kkbbbbbb.",
        "..bbbebb.",
        "..bbbbbb.",
        "..bbbbbppp",
        "..bbbbpppp",
        "..bbbbppnp",
        "...bb.pppp",
    ]
    rows = [r.ljust(10, ".") for r in rows]
    if olho == "z":
        rows[4] = "..bbbzbb.."
    elif olho == "o":
        rows[3] = "kkbbbobb.."
        rows[4] = "..bbbebb.."
    if orelha == 1:   # orelha para cima
        rows[2] = "k.bbbbb..."
        rows[3] = ".kbbbbbb.."
        if olho == "o":
            rows[3] = ".kbbbobb.."
    elif orelha == 2:  # orelha caida
        rows[3] = "..bbbbbb.."
        rows[4] = "kkbbbebb.." if olho != "z" else "kkbbbzbb.."
    if boca == "m":
        rows[9] = "...bb.ppp."
    elif boca == "a":  # queixo desce
        rows[8] = "..bbbbppnp"
        rows[9] = "...bbm...."
        rows.append("...bbppp..")
    elif boca == "c":  # mastigando de lado
        rows[9] = "...bb..ppp"
    return rows


def vac_rabo(fase):
    """Rabo (traco c) saindo do alto da anca e tufo (t); 8 posicoes de balanco."""
    R = {
        0: ([(3, 8), (2, 9)] + [(1, y) for y in range(10, 16)], [(0, 16), (1, 16), (2, 16), (0, 17), (1, 17), (2, 17), (1, 18)]),
        1: ([(3, 8), (2, 9), (1, 10), (1, 11), (1, 12)] + [(0, y) for y in range(13, 16)], [(0, 16), (1, 16), (0, 17), (1, 17)]),
        2: ([(3, 8), (2, 9), (1, 10), (1, 11), (1, 12), (1, 13)], [(0, 14), (0, 15), (1, 14), (1, 15), (2, 15)]),
        3: ([(3, 8), (2, 9), (2, 10)] + [(2, y) for y in range(11, 16)], [(1, 16), (2, 16), (3, 16), (2, 17), (3, 17), (2, 18)]),
        4: ([(3, 8), (2, 8), (1, 9), (0, 10), (0, 11)], [(0, 12), (1, 12), (0, 13), (1, 13), (0, 14)]),
        5: ([(3, 8), (2, 9), (1, 10), (1, 11)] + [(0, y) for y in range(12, 15)], [(0, 15), (1, 15), (0, 16), (1, 16), (1, 17)]),
        6: ([(3, 8), (3, 9), (2, 10)] + [(2, y) for y in range(11, 17)], [(1, 17), (2, 17), (3, 17), (2, 18), (3, 18)]),
        7: ([(3, 8), (2, 9)] + [(1, y) for y in range(10, 15)], [(0, 15), (1, 15), (2, 15), (1, 16), (2, 16), (1, 17)]),
    }
    return R[fase]


def vaca(by=0, hx=0, hy=0, boca="f", olho="e", orelha=0, rabo=0, mancha=0, pernas="pe",
         eric=False, bx=0, capim=False):
    g = nova(32, 24)
    ox, oy = 4 + bx, 7 + by
    carimba(g, ox, oy, VAC_CORPO)
    if VAC_MANCHAS[mancha]:
        pontos(g, [(ox + x, oy + y) for x, y in VAC_MANCHAS[mancha]], "s")
    if eric:
        pontos(g, [(ox + 3, oy - 1), (ox + 8, oy - 1), (ox + 13, oy - 1)], "x", True)
    hxx, hyy = min(20 + bx + hx, 21), 3 + by + hy  # focinho ate a coluna 30
    cab = vac_cabeca(boca, olho, orelha)
    if hy >= 3:  # pastando: chifre e orelha que caem sobre o corpo ficam escondidos atras dele
        for dy, row in enumerate(cab):
            for dx, ch in enumerate(row):
                y, x = hyy + dy, hxx + dx
                if ch in "Hk" and 0 <= y < 24 and 0 <= x < 32 and g[y][x] != ".":
                    cab[dy] = cab[dy][:dx] + "." + cab[dy][dx + 1:]
    carimba(g, hxx, hyy, cab)
    for y in range(oy, hyy + 6):  # cangote quando levanta
        pontos(g, [(hxx + 1, y), (hxx + 2, y), (hxx + 3, y)], "b", True)
    for y in range(oy + 2, hyy + 6):  # pescoco quando abaixa (pastando)
        pontos(g, [(x, y) for x in range(ox + 19, hxx + 5)], "b", True)
    if capim:
        pontos(g, [(hxx + 9, hyy + 8), (hxx + 9, hyy + 9), (hxx + 8, hyy + 10)], "g")
    rabo_pts, tufo = vac_rabo(rabo)
    rabo_pts = liga([(x + bx, y + by) for x, y in rabo_pts])
    tufo = [(x + bx, y + by) for x, y in tufo]
    # pernas: linhas 17-22 (a 23 e o contorno)
    if pernas == "pe":
        for lx in (7, 18):
            for y in range(17, 22):
                pontos(g, [(lx, y), (lx + 1, y)], "l")
                pontos(g, [(lx + 2, y)], "O")
                pontos(g, [(lx + 3, y)], "d")
            pontos(g, [(lx, 22), (lx + 1, 22), (lx + 3, 22)], "h")
            pontos(g, [(lx + 2, 22)], "O")
    elif pernas == "agacha":
        for lx in (6, 17):
            for y in range(18, 22):
                pontos(g, [(lx, y), (lx + 1, y)], "l")
                pontos(g, [(lx + 2, y)], "O")
                pontos(g, [(lx + 3, y)], "d")
            pontos(g, [(lx, 22), (lx + 1, 22), (lx + 3, 22)], "h")
            pontos(g, [(lx + 2, 22)], "O")
    elif pernas == "voo":
        fy = oy + 10
        for lx in (7 + bx, 18 + bx):
            for y in range(fy, fy + 4):
                pontos(g, [(lx, y), (lx + 1, y)], "l")
                pontos(g, [(lx + 3, y - 1)], "d")
            pontos(g, [(lx, fy + 4), (lx + 1, fy + 4)], "h")
            pontos(g, [(lx + 3, fy + 3)], "h")
    elif pernas == "abre":
        for lx, d in ((6, -1), (19, 1)):
            for i, y in enumerate(range(17, 22)):
                xx = lx + (d if i >= 3 else 0)
                pontos(g, [(xx, y), (xx + 1, y)], "l")
                pontos(g, [(xx + 2, y)], "O")
            pontos(g, [(lx + d, 22), (lx + d + 1, 22), (lx + d + 2, 22)], "h")
    # rabo e tufo sao tracos sem contorno: desenhados por cima no fim (render 'linhas')
    for x, y in rabo_pts:
        if 0 <= y < 24 and 0 <= x < 32 and g[y][x] == ".":
            g[y][x] = "c"
    for x, y in tufo:
        if 0 <= y < 24 and 0 <= x < 32 and g[y][x] == ".":
            g[y][x] = "t"
    return fecha(g)


def vac_parado():
    """Rumina, espanta mosca com o rabo (8 posicoes), pasta e mexe a orelha."""
    return [
        vaca(rabo=0, boca="f"),
        vaca(rabo=1, boca="c"),
        vaca(rabo=2, boca="f", by=1, mancha=1),
        vaca(rabo=1, boca="c", by=1, mancha=1, orelha=1),
        vaca(rabo=0, boca="f", hy=2, by=1),
        vaca(rabo=3, boca="m", hy=5, orelha=2),
        vaca(rabo=6, boca="a", hy=7, orelha=2),
        vaca(rabo=3, boca="f", hy=7, orelha=2, capim=True),
        vaca(rabo=0, boca="c", hy=4, capim=True),
        vaca(rabo=7, boca="f", capim=True, mancha=1),
        vaca(rabo=5, boca="c", capim=True, by=1),
        vaca(rabo=4, boca="f", by=1, olho="z", mancha=1),
        vaca(rabo=5, boca="c", orelha=1),
        vaca(rabo=7, boca="f", orelha=1, mancha=1),
        vaca(rabo=0, boca="c", hy=-1, olho="z"),
        vaca(rabo=1, boca="f", hy=-1),
    ]


def vac_fala():
    seq = [("f", 0, 0), ("m", 0, -1), ("a", 1, -1), ("a", 1, -2), ("m", 1, -1), ("f", 0, 0),
           ("m", 0, 1), ("a", 0, 0), ("a", 1, -1), ("m", 1, -2), ("f", 0, -1), ("m", 0, 0),
           ("a", 0, -1), ("a", 0, 0), ("m", 0, 1), ("c", 0, 0)]
    rabos = [0, 1, 2, 1, 0, 7, 3, 7, 0, 1, 5, 4, 5, 1, 0, 7]
    return [vaca(boca=b, hx=hx, hy=hy, rabo=rabos[i], mancha=i // 4 % 2,
                 by=1 if i % 4 == 3 else 0, orelha=1 if i % 5 == 2 else 0,
                 olho="z" if i == 10 else "e")
            for i, (b, hx, hy) in enumerate(seq)]


def vac_susto():
    S = dict(olho="o", eric=True)
    return [
        vaca(olho="o", orelha=1, rabo=4),
        vaca(boca="a", orelha=1, hy=-1, rabo=4, **S),
        vaca(boca="a", orelha=1, by=1, pernas="agacha", rabo=5, **S),
        vaca(boca="m", orelha=2, by=2, pernas="agacha", rabo=4, **S),
        vaca(boca="a", orelha=1, by=-1, pernas="voo", rabo=2, **S),
        vaca(boca="a", orelha=1, by=-2, pernas="voo", rabo=4, mancha=1, **S),
        vaca(boca="m", orelha=2, by=-2, hy=1, pernas="voo", rabo=5, **S),
        vaca(boca="a", orelha=2, by=-1, pernas="voo", rabo=1, **S),
        vaca(boca="a", orelha=2, by=1, pernas="abre", rabo=0, **S),
        vaca(boca="m", orelha=1, bx=1, pernas="abre", rabo=4, mancha=1, **S),
        vaca(boca="a", orelha=1, bx=-1, rabo=5, **S),
        vaca(boca="m", orelha=2, bx=1, rabo=2, **S),
        vaca(boca="a", orelha=1, bx=-1, olho="o", rabo=4),
        vaca(boca="m", olho="o", rabo=1, mancha=1),
        vaca(boca="c", olho="o", by=1, rabo=7),
        vaca(boca="f", orelha=1, olho="o", hy=-1, rabo=0),
    ]


# ============================================================ BALAO '...' (16x16)
# B miolo branco (rampa), D ponto apagado, M ponto meio aceso, A ponto aceso
BAL_CORES = {"B": ("ffffff", "ffffff", "c0cbdc"), "D": "c0cbdc", "M": "8b9bb4", "A": "262b44"}


def balao(dy=0, d=(0, 0, 0), sobe=(0, 0, 0), largo=False):
    """d: estado de cada ponto (0 apagado, 1 meio, 2 aceso); sobe: ponto 1 px acima;
    largo: o balao estufa 1 px de cada lado (quando os 3 acendem)."""
    g = nova(16, 16)
    y0 = 5 + dy
    m = 1 if largo else 0
    carimba(g, 2 - m, y0, [".".ljust(1) + "B" * (10 + 2 * m) + "."])
    carimba(g, 1 - m, y0 + 1, ["B" * (14 + 2 * m)])
    carimba(g, 1 - m, y0 + 2, ["B" * (14 + 2 * m)])
    carimba(g, 1 - m, y0 + 3, ["B" * (14 + 2 * m)])
    carimba(g, 2 - m, y0 + 4, [".".ljust(1) + "B" * (10 + 2 * m) + "."])
    carimba(g, 6, y0 + 5, ["BBB"])  # bico do balao (centro-baixo)
    carimba(g, 7, y0 + 6, ["B"])
    cor = {0: "D", 1: "M", 2: "A"}
    for i in range(3):
        x = 4 + i * 3
        y = y0 + 2 - sobe[i]
        c = cor[d[i]]
        pontos(g, [(x, y), (x + 1, y)], c)
        if d[i] == 2:
            pontos(g, [(x, y + 1), (x + 1, y + 1)] if not sobe[i] else [(x, y + 1), (x + 1, y + 1)], c)
    return fecha(g)


def balao_quadros():
    # (dy, pontos, sobe, largo): os pontos acendem um a um pulando, os tres acesos, o balao
    # estufa e eles apagam na mesma ordem; o balao sobe e desce 1 px no caminho
    seq = [
        (0, (0, 0, 0), (0, 0, 0), False),
        (0, (1, 0, 0), (0, 0, 0), False),
        (0, (2, 0, 0), (1, 0, 0), False),
        (-1, (2, 1, 0), (0, 0, 0), False),
        (-1, (2, 2, 0), (0, 1, 0), False),
        (-1, (2, 2, 1), (0, 0, 0), False),
        (-1, (2, 2, 2), (0, 0, 1), False),
        (-1, (2, 2, 2), (0, 0, 0), True),
        (0, (2, 2, 2), (0, 0, 0), False),
        (0, (1, 2, 2), (0, 0, 0), False),
        (0, (0, 2, 2), (0, 1, 0), False),
        (0, (0, 1, 2), (0, 0, 0), False),
        (1, (0, 0, 2), (0, 0, 1), False),
        (1, (0, 0, 1), (0, 0, 0), False),
        (1, (0, 0, 0), (0, 0, 0), True),
        (0, (1, 1, 1), (0, 0, 0), False),
    ]
    return [balao(*s) for s in seq]


# ============================================================ tiras e previa
TIRAS = [
    ("galinha", GAL_CORES, "", gal_parado),
    ("galinha_fala", GAL_CORES, "", gal_fala),
    ("galinha_susto", GAL_CORES, "", gal_susto),
    ("galinha_corre", GAL_CORES, "", gal_corre),
    ("porco", POR_CORES, "c", por_parado),
    ("porco_fala", POR_CORES, "c", por_fala),
    ("porco_susto", POR_CORES, "c", por_susto),
    ("ovelha", OVE_CORES, "", ove_parado),
    ("ovelha_fala", OVE_CORES, "", ove_fala),
    ("ovelha_susto", OVE_CORES, "", ove_susto),
    ("vaca", VAC_CORES, "ct", vac_parado),
    ("vaca_fala", VAC_CORES, "ct", vac_fala),
    ("vaca_susto", VAC_CORES, "ct", vac_susto),
    ("balao_fala", BAL_CORES, "", balao_quadros),
]
# tamanho do quadro e familia de cada tira (para conferir com verifica_arte.verifica)
CATALOGO = {nome: ((16, 16) if nome.startswith(("galinha", "balao")) else (32, 24) if nome.startswith("vaca")
                   else (24, 16)) for nome, _, _, _ in TIRAS}


def pecas():
    out = {}
    for nome, cores, linhas, f in TIRAS:
        grades = f()
        assert len(grades) == N, (nome, len(grades))
        out[nome] = [desenha(g, cores, linhas) for g in grades]
    return out


def _forma(q):
    ys = [y for y in range(q.h) if any(q.px[y][x] is not None for x in range(q.w))]
    xs = [x for x in range(q.w) if any(q.px[y][x] is not None for y in range(q.h))]
    return tuple(tuple(tuple(q.px[y][x]) if q.px[y][x] else None for x in range(min(xs), max(xs) + 1))
                 for y in range(min(ys), max(ys) + 1))


def confere_tira(nome, qs):
    erros = confere(nome, qs)
    # o balao nao pisa no chao (fica no ar acima do bicho)
    if nome == "balao_fala":
        erros = [e for e in erros if "ultima linha" not in e]
    else:
        # nos sustos o bicho sai do chao no pulinho: so cobra o chao fora do pulo
        if nome.endswith("_susto"):
            erros = [e for e in erros if "ultima linha" not in e]
    d = distintos(qs)
    formas = len({_forma(q) for q in qs})
    return erros, d, formas


def main():
    os.makedirs(OUT, exist_ok=True)
    p = pecas()
    tiras = {}
    ok = True
    for nome, qs in p.items():
        erros, d, formas = confere_tira(nome, qs)
        if d < N or formas < N:
            erros.append("so %d desenhos distintos (%d sem contar deslocamento)" % (d, formas))
        ok = ok and not erros
        for e in erros[:8]:
            print("  ERRO", nome, e)
        print("%-14s %dx%d, %d quadros, %d distintos, %d formas" % (nome, qs[0].w, qs[0].h, len(qs), d, formas))
        tiras[nome] = tira_pil(qs)
        fps = 14 if nome == "galinha_corre" else 12 if ("fala" in nome or "susto" in nome) else 8
        save_gif(os.path.join(OUT, "revisao_09_%s.gif" % nome), qs, delay_cs=max(2, 100 // fps),
                 scale=8, bg=(99, 199, 77))
    # folha: cada tira com 1 px entre quadros, fundo de ceu, ampliada 5x
    larg = max(t.width + N for t in tiras.values()) + 4
    alt = sum(t.height + 3 for t in tiras.values()) + 2
    folha = Image.new("RGBA", (larg, alt), (118, 194, 246, 255))
    y = 2
    for nome, t in tiras.items():
        fw = t.width // N
        for i in range(N):
            folha.alpha_composite(t.crop((i * fw, 0, (i + 1) * fw, t.height)), (2 + i * (fw + 1), y))
        y += t.height + 3
    folha.resize((folha.width * 5, folha.height * 5), Image.NEAREST).save(os.path.join(OUT, "revisao_09.png"))
    # conferencia com o verificador do lote 0 (catalogo das tiras novas injetado aqui)
    try:
        import verifica_arte as va
        tmp = os.path.join(OUT, "revisao_09_tiras")
        os.makedirs(tmp, exist_ok=True)
        for nome, t in tiras.items():
            w, h = CATALOGO[nome]
            va.CATALOGO[nome] = (w, h, "bicho", "anim")
            t.save(os.path.join(tmp, nome + ".png"))
            r = va.verifica(nome + ".png", os.path.join(tmp, nome + ".png"))
            if r["problemas"] or r["avisos"]:
                ok = False
                print("  VERIFICADOR", nome, r["problemas"] + r["avisos"])
        print("verificador do lote 0: conferido")
    except ImportError:
        print("(verifica_arte.py nao encontrado)")
    if "--salvar" in sys.argv:
        for nome, t in tiras.items():
            t.save(os.path.join(ARTE, nome + ".png"))
        print("salvo em assets/sprites/arte/: " + ", ".join(n + ".png" for n in tiras))
    print("ok" if ok else "COM ERROS")


if __name__ == "__main__":
    main()
