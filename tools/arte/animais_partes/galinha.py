"""Galinha (16x16) do lote antigo: base, cabeca a meio caminho, bicando, rabo levantado."""
from animais_partes.bicho import Bicho
from animais_partes.mapa import remenda

# b corpo marrom com luz, w asa, W risco da asa, t rabo, r crista, y/q bico, k barbela,
# e olho, z palpebra, f pernas
GALINHA_BASE = [
    "................",
    "................",
    "................",
    ".........r.r....",
    "........rrrr....",
    "..t.....bbbb....",
    ".ttt...bbbebyy..",
    ".tttb..bbbbbq...",
    ".ttbbb.bbbbk....",
    "..bbbbbbbbbk....",
    "..bbWwwwbbbb....",
    "..bbbWwwwbb.....",
    "...bbbbbbbb.....",
    ".....f..f.......",
    ".....ff.ff......",
    "................",
]
# cabeca a meio caminho do chao
GALINHA_MEIO = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "..t.......r.r...",
    ".ttt.....rrrr...",
    ".tttb....bbbb...",
    ".ttbbb..bbbebyy.",
    "..bbbbbbbbbbq...",
    "..bbWwwwbbbbk...",
    "..bbbWwwwbbk....",
    "...bbbbbbbb.....",
    ".....f..f.......",
    ".....ff.ff......",
    "................",
]
# bicando o chao: corpo inclina, rabo sobe, bico encosta no chao
GALINHA_BICA = [
    "................",
    "................",
    "................",
    "..t.............",
    ".ttt............",
    ".tttb...........",
    ".ttbbb..........",
    "..bbbbbbbb......",
    "..bbbbbbbbbrr...",
    "..bbWwwwbbbbbr..",
    "..bbbWwwwbbbebk.",
    "...bbbbbbbbbbbk.",
    "...........yq...",
    ".....f..f..yq...",
    ".....ff.ff......",
    "................",
]
GALINHA_RABO = remenda(GALINHA_BASE, [(0, 4, ["t...", ".t..", "ttt,", "tt,,"])])
GALINHA = Bicho(
    "galinha",
    {"b": ("e4a672", "d77643", "b86f50"), "w": "b86f50", "W": "733e39",
     "t": ("b86f50", "733e39", "733e39"), "r": ("e43b44", "e43b44", "a22633"),
     "y": "feae34", "q": "f77622", "k": "a22633", "e": "181425", "z": "b86f50", "f": "f77622"},
    "3e2731", "", 12,
    {"base": GALINHA_BASE, "meio": GALINHA_MEIO, "bica": GALINHA_BICA, "rabo": GALINHA_RABO},
    ["base", "base", "base+r", "base+r", "base", "base+p", "base", "meio",
     "bica", "bica", "meio", "base", "rabo", "rabo", "base+r", "base"],
)
