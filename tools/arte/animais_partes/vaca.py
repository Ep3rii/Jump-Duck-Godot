"""Vaca (32x24) do lote antigo: corpo, rabo em 3 posicoes, mastigando e orelha."""
from animais_partes.bicho import Bicho
from animais_partes.mapa import remenda

# b couro branco com luz, s mancha preta, H chifre, k orelha, p focinho rosa, n narina,
# c rabo e t tufo (tracos sem contorno), u ubre, l/d pernas, h casco, O risco escuro
VACA_CORPO = [
    "................................",
    "................................",
    "................................",
    ".........................H......",
    ".........................HH.....",
    "........................bbbbb...",
    "......................kkbbbbbb..",
    ".....bbbbbbbbbbbbbbbbbbbbbbebb..",
    "....bbbbsssbbbbbbbbbbbbbbbbbbb..",
    "....bbbsssssbbbbbbssbbbbbbbbppp.",
    "....bbbsssssbbbbbsssbbbbbbbpppp.",
    "....bbbbsssbbbbbbbsbbbbbbbbppnp.",
    "....bbbbbbbbbbbbbbbbbbbbbb.pppp.",
    "....bbbbbbbbbbbbbbbbbbbbbb......",
    "....bbbbbbbbbbbbbbbbbbbbbb......",
    ".....bbbbbbbbbbbbbbbbbbbb.......",
    "......bbbbbuubbbbbbbbbbb........",
    "......bbllOd.uu..llOdbb.........",
    ".......llOd......llOd...........",
    ".......llOd......llOd...........",
    ".......llOd......llOd...........",
    ".......llOd......llOd...........",
    ".......hhOh......hhOh...........",
    "................................",
]


def vaca_rabo(grade, rabo, tufo):
    """Rabo = traco de 1 px (c) saindo do alto da anca, com folga do contorno; tufo (t)."""
    return remenda(grade, [(x, y, ["c"]) for x, y in rabo] + [(x, y, ["t"]) for x, y in tufo])


# parado / balanco para fora / tufo dobrado para cima
VACA_BASE = vaca_rabo(VACA_CORPO, [(3, 8), (2, 9)] + [(1, y) for y in range(10, 16)],
                      [(0, 16), (1, 16), (2, 16), (0, 17), (1, 17), (2, 17), (1, 18)])
VACA_RABO1 = vaca_rabo(VACA_CORPO, [(3, 8), (2, 9), (1, 10), (1, 11), (1, 12)] + [(0, y) for y in range(13, 16)],
                       [(0, 16), (1, 16), (0, 17), (1, 17)])
VACA_RABO2 = vaca_rabo(VACA_CORPO, [(3, 8), (2, 9), (1, 10), (1, 11), (1, 12), (1, 13)],
                       [(0, 14), (0, 15), (1, 14), (1, 15), (2, 15)])
VACA_MASTIGA = remenda(VACA_BASE, [(26, 11, [",,,,,", ",,,,.", ",ppp,"])])
VACA_ORELHA = remenda(VACA_BASE, [(22, 5, ["k,", ".k"])])
VACA = Bicho(
    "vaca",
    {"b": ("ffffff", "ffffff", "c0cbdc"), "s": ("3a4466", "262b44", "262b44"),
     "H": "e4a672", "k": "e8b796", "p": ("e8b796", "f6757a", "f6757a"), "n": "b55088",
     "c": "262b44", "t": "262b44", "u": "f6757a", "l": ("ffffff", "c0cbdc", "8b9bb4"),
     "d": "8b9bb4", "h": "3e2731", "O": "181425", "e": "181425", "z": "c0cbdc"},
    "181425", "ct", 16,
    {"base": VACA_BASE, "mastiga": VACA_MASTIGA, "rabo1": VACA_RABO1, "rabo2": VACA_RABO2,
     "orelha": VACA_ORELHA},
    ["base", "mastiga", "base", "mastiga+r", "base+r", "mastiga", "base", "rabo1",
     "rabo2", "rabo1", "base", "base+p", "mastiga", "base+r", "orelha", "base"],
)
