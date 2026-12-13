"""Exclamacao de susto (16x16, 16 quadros).

'!' amarelo (fee761, sombra feae34 a direita, luz branca no alto/esquerda) com contorno 3e2731.
0-3 surge com estalo (estica, achata, assenta), 4-11 treme, 12-15 encolhe e some."""
from revisao_08_cutscene_partes.cores import AMAR, AMAR_L, CONT, LARANJA, c
from revisao_08_cutscene_partes.grade import mapa, pinta, vazio

EXC_COR = {"W": c("ffffff"), "Y": AMAR_L, "O": AMAR, "o": LARANJA}
EXC_FORMAS = {  # (linhas, ajuste de x)
    "normal": (["WYO", "YYO", "YYO", "YYO", ".YO", ".Yo", "...", ".YO", ".Oo"], 0),
    "alta": ([".YO", "WYO", "YYO", "YYO", "YYO", ".YO", ".Yo", "...", ".YO", ".Oo"], 0),
    "larga": (["WYYO", "YYYO", "YYYO", ".YYo", "....", ".YO.", ".Oo."], 0),
    "magra": ([".W", ".Y", "YO", "YO", "YO", ".o", "..", "YO", "Oo"], 1),
    "tomba_e": (["WYO.", "YYO.", ".YYO", ".YYO", "..YO", "..Yo", "....", "..YO", "..Oo"], -1),
    "tomba_d": ([".WYO", ".YYO", "YYO.", "YYO.", "YO..", "Yo..", "....", "YO..", "Oo.."], 0),
    "media": (["WYO", "YYO", "YYO", ".Yo", "...", ".YO", ".Oo"], 0),
    "pequena": (["WO", "Yo", "..", "YO"], 1),
    "ponto": (["WO", "Oo"], 1),
}
EXC_SEQ = [  # (forma, dx, dy, estalo, brilho)
    ("ponto", 0, 0, 0, None),
    ("alta", 0, -1, 1, None),
    ("larga", 0, 0, 2, None),
    ("normal", 0, 0, 3, None),
    ("normal", -1, 0, 0, (0, 2)),
    ("tomba_d", 1, 0, 0, None),
    ("normal", 1, 0, 0, (0, 1)),
    ("tomba_e", -1, 0, 0, None),
    ("normal", 0, -1, 0, (1, 2)),
    ("magra", 0, 0, 0, None),
    ("normal", 0, 0, 0, (1, 0)),
    ("tomba_d", 0, 0, 0, None),
    ("media", 0, 0, 0, None),
    ("pequena", 0, 0, 0, None),
    ("ponto", 0, -1, 4, None),
    (None, 0, 0, 5, None),
]
# tracinhos do estalo em volta (1 = perto, 2 = meio, 3 = longe, 4 = so faiscas finais)
ESTALO = {
    1: [(4, 3), (11, 3), (3, 8), (12, 8)],
    2: [(3, 2), (12, 2), (2, 8), (13, 8), (4, 2), (11, 2)],
    3: [(2, 1), (13, 1), (1, 8), (14, 8)],
    4: [(6, 11), (10, 11)],
    5: [(7, 9), (9, 11), (6, 12)],
}


def _aplica_brilho(cel, ox, oy, brilho):
    for (x, y) in list(cel):
        if (x - ox, y - oy) == brilho and cel[(x, y)] != EXC_COR["o"]:
            cel[(x, y)] = EXC_COR["W"]


def _pinta_forma(g, forma, dx, dy, brilho):
    linhas, ajx = EXC_FORMAS[forma]
    w = max(len(r) for r in linhas)
    ox = 8 - (w + 1) // 2 + dx + ajx
    oy = 15 - len(linhas) + dy  # a base fica na linha 14 (o contorno na 15)
    cel = mapa(linhas, EXC_COR, ox, oy)
    if brilho:
        _aplica_brilho(cel, ox, oy, brilho)
    pinta(g, cel, CONT)


def _pinta_estalo(g, estalo):
    for (x, y) in ESTALO.get(estalo, []):
        if g[y][x] is None:
            g[y][x] = AMAR_L if estalo < 3 else AMAR


def exclamacao():
    qs = []
    for forma, dx, dy, estalo, brilho in EXC_SEQ:
        g = vazio(16, 16)
        if forma:
            _pinta_forma(g, forma, dx, dy, brilho)
        _pinta_estalo(g, estalo)
        qs.append(g)
    return qs
