"""Os 3 chapeus de premio (12x9, parados, para o pato olhando para a direita).

Todos usam o MESMO deslocamento: o canto de cima a esquerda fica em DESLOCAMENTO em relacao aos
pes do pato ((8, 15) no quadro de 16x16). A ultima linha do chapeu cai na linha 2 do quadro: a
testa, logo acima do olho e do bico (os dois comecam na linha 3), que ficam livres."""
from PIL import Image

from revisao_45_premios_partes.mapas import imagem_do_mapa

TAMANHO = (12, 9)
PES_DO_PATO = (8, 15)
DESLOCAMENTO = (-4, -21)

CORES = {
    "#": "3e2731",  # contorno
    "p": "f6757a", "r": "e43b44", "R": "a22633",  # vermelhos: bone, pluma e flor
    "w": "ffffff", "c": "c0cbdc", "s": "8b9bb4",  # asa e aco
    "y": "fee761", "o": "feae34", "f": "f77622",  # dourados e flor amarela
    "g": "63c74d", "d": "265c42",  # folhas da coroa
}

CHAPEUS = {
    "chapeu_corredor": [
        "............",
        "##..#####...",
        "#w##pprrr#..",
        "#wwwwprrrr#.",
        ".#cwwwrrrr#.",
        "..#cwwrrrR#.",
        "..#RcwRRRR##",
        "..#RRRRRppr#",
        "...#########"],
    "chapeu_cavaleiro": [
        "..#####.....",
        ".#pprrr#....",
        "#prrRRrr#...",
        "#rR###rR#...",
        "#R#wwcccs#..",
        ".##wcccccs#.",
        "..#wcccccs#.",
        "..#yyoyyoo#.",
        "..#########."],
    "chapeu_flores": [
        "............",
        "............",
        "............",
        "....####....",
        ".###prrr###.",
        "#dydprrRdwd#",
        "#yfyrrRRwow#",
        "#dydgRRgdwd#",
        ".##########."],
}


def chapeus() -> dict[str, Image.Image]:
    return {nome: imagem_do_mapa(nome, mapa, CORES, TAMANHO) for nome, mapa in CHAPEUS.items()}
