"""Ovelha (24x16) do lote antigo: base, mastigando e orelha."""
from animais_partes.bicho import Bicho
from animais_partes.mapa import remenda

# w la com luz, W cachinho, f cara bege, k orelha, m boca, l/d pernas, h casco
OVELHA_BASE = [
    "........................",
    "........................",
    "........................",
    "....ww..ww..ww...ww.....",
    "....wwwwwwwwwwwwwwww....",
    "...wwwwwwwwwwwwwkkfff...",
    "..wwwwwwwWWwwwwwwffeff..",
    "..wwwwwwwwwwwwwwwffffff.",
    "..wwwWWwwwwwwwWWwwfffmf.",
    "..wwwwwwwwwwwwwwwwwfff..",
    "...wwwwwwwwWWwwwwww.....",
    "....ww.wwwwwww.ww.......",
    ".....llOd....llOd.......",
    ".....llOd....llOd.......",
    ".....hhOh....hhOh.......",
    "........................",
]
OVELHA_MASTIGA = remenda(OVELHA_BASE, [(18, 8, [",,,,.", ",ffmf"])])
OVELHA_ORELHA = remenda(OVELHA_BASE, [(15, 4, ["k,", "wk"])])
OVELHA = Bicho(
    "ovelha",
    {"w": ("ffffff", "ffffff", "c0cbdc"), "W": "c0cbdc", "f": ("ead4aa", "e8b796", "c28569"),
     "k": "c28569", "m": "733e39", "l": ("e8b796", "c28569", "c28569"), "d": "733e39", "h": "3e2731", "O": "3e2731",
     "e": "181425", "z": "c28569"},
    "262b44", "", 11,
    {"base": OVELHA_BASE, "mastiga": OVELHA_MASTIGA, "orelha": OVELHA_ORELHA},
    ["base", "mastiga", "base", "mastiga", "base+r", "mastiga+r", "base+r", "base",
     "base+p", "base", "orelha", "base", "mastiga", "base+r", "mastiga+r", "base"],
)
