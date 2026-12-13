"""Emblema do gaviao: o grande (porta) e o pequeno (estandarte)."""
from torre_rei_partes.mascaras import espelha_meio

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
