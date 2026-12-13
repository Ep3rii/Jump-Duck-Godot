"""Porco (24x16) do lote antigo: base, fungando, orelha e rabo."""
from animais_partes.bicho import Bicho
from animais_partes.mapa import remenda

# b corpo rosa com luz, p orelha, s focinho, n narina, c rabo enrolado (traco), l/d perna da
# frente/de tras, h casco, O risco escuro entre as pernas
PORCO_BASE = [
    "........................",
    "........................",
    "........................",
    "...............ppp......",
    "......bbbbbbbb.ppbb.....",
    "....bbbbbbbbbbbbpbbb....",
    "...bbbbbbbbbbbbbbbbeb...",
    "..cbbbbbbbbbbbbbbbbbOss.",
    ".c.bbbbbbbbbbbbbbbbbOns.",
    "..cbbbbbbbbbbbbbbbbbOss.",
    "...bbbbbbbbbbbbbbbbbb...",
    "...bbbbbbbbbbbbbbbbb....",
    "....bbbbbbbbbbbbbbb.....",
    ".....llOd....llOd.......",
    ".....hhOh....hhOh.......",
    "........................",
]
PORCO_FUNGA = remenda(PORCO_BASE, [(20, 6, ["Oss", "Ons", "Oss", ".,,"])])
PORCO_ORELHA = remenda(PORCO_BASE, [(15, 2, ["...p", ".ppp", "b,,,"])])
PORCO_RABO = remenda(PORCO_BASE, [(0, 6, [".c,", "..c", "..c", "..,"])])
PORCO = Bicho(
    "porco",
    {"b": ("e8b796", "f6757a", "b55088"), "p": "b55088", "s": "e8b796", "n": "b55088",
     "c": "b55088", "l": "f6757a", "d": "b55088", "h": "733e39", "O": "3e2731",
     "e": "181425", "z": "b55088"},
    "3e2731", "c", 12,
    {"base": PORCO_BASE, "funga": PORCO_FUNGA, "orelha": PORCO_ORELHA, "rabo": PORCO_RABO},
    ["base", "base", "base+r", "base+r", "base", "funga", "base", "funga",
     "base", "base+p", "base+r", "base+r", "orelha", "rabo", "rabo", "base"],
)
