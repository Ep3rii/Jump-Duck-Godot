"""Os 6 icones de 9x9 de ui/icones_mini.png, na ordem em que o jogo recorta. Contorno 181425,
como os icones da tela FASES (lote 36)."""
from PIL import Image

from revisao_45_premios_partes.mapas import imagem_do_mapa, lado_a_lado

LADO = 9
CORES = {
    "O": "181425",  # contorno
    "p": "f6757a", "v": "ff0044", "r": "e43b44", "R": "a22633",  # flor e coracao
    "g": "63c74d", "G": "3e8948",  # caule e folhas
    "Y": "fee761", "y": "feae34", "f": "f77622",  # pena dourada e aro do relogio
    "W": "ffffff", "C": "c0cbdc",  # mostrador e interrogacao
    "s": "5a6988", "S": "3a4466",  # pena apagada
}
PENA = [
    ".....OOOO",
    "...OOYYfO",
    "..OYYYfyO",
    ".OYYYfyyO",
    "..OYfyyO.",
    ".OYfyyO..",
    ".OfyOO...",
    "OfOO.....",
    "OOO......"]
# a mesma pena, so a silhueta cinza: "ainda nao tem"
PENA_APAGADA = [linha.translate(str.maketrans("Yyf", "ssS")) for linha in PENA]
ICONES = [
    ("flor", [
        "..OOOOO..",
        ".OpvvvRO.",
        ".OpvvRRO.",
        "..OvRRO..",
        "OOOOGOOO.",
        "OgOOGOggO",
        ".OggGgOO.",
        "..OOGOO..",
        "...OOO..."]),
    ("pena dourada", PENA),
    ("pena apagada", PENA_APAGADA),
    ("relogio", [
        "..OOOOO..",
        ".OYYYYyO.",
        "OYWWOWWyO",
        "OYWWOWWyO",
        "OYWWOOWyO",
        "OYWWWWWyO",
        "OYCWWWCyO",
        ".OyyyyyO.",
        "..OOOOO.."]),
    ("coracao", [
        ".OOO.OOO.",
        "OpprOrrRO",
        "OprrrrrRO",
        "OrrrrrrRO",
        ".OrrrrRO.",
        "..OrrRO..",
        "...ORO...",
        "....O....",
        "........."]),
    ("interrogacao", [
        "..OOOOO..",
        ".OOWWWOO.",
        ".OWWOWWO.",
        ".OOOOWWO.",
        "...OWWO..",
        "...OWO...",
        "...OOO...",
        "...OWO...",
        "...OOO..."]),
]


def icones_mini() -> Image.Image:
    return lado_a_lado([imagem_do_mapa(nome, mapa, CORES, (LADO, LADO)) for nome, mapa in ICONES])
