"""Os 15 retratos de 16x16 do album de bichos (ui/album_bichos.png).

Quase todos sao recortes 1:1 da arte do proprio jogo: bicho de ate 16 px aparece inteiro e o maior
vira busto, com o contorno do bicho fechando o lado cortado. O jacare gigante (cabeca de 30 px) e
o desconhecido nao cabem num recorte e sao desenhados em mapa."""
import os
from itertools import product
from typing import NamedTuple

from PIL import Image
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA
from pixelkit.paleta import hexc

from revisao_45_premios_partes.mapas import imagem_do_mapa, lado_a_lado

LADO = 16


class Recorte(NamedTuple):
    """Janela da tira do jogo que vira retrato."""
    arquivo: str
    canto: tuple[int, int]
    tamanho: tuple[int, int] = (LADO, LADO)
    destino: tuple[int, int] = (0, 0)
    contorno: str = CONTORNO
    quadro: tuple[int, int] = (0, 0)    # (indice na tira, largura do quadro)


CORES = {
    "#": CONTORNO_FOLHA, "l": "63c74d", "g": "3e8948", "d": "265c42",  # verdes do jacare
    "y": "fee761", "k": "181425", "w": "ffffff",  # olho e dentes
    "t": "3e2731", "p": "f6757a", "m": "b55088", "b": "ead4aa",  # boca e barriga
    "O": "181425", "s": "3a4466", "S": "5a6988", "C": "c0cbdc",  # desconhecido
}
JACARE_CHEFE = [
    "................",
    "...####.........",
    "..#lyykl#...###.",
    ".##lyykll###lll#",
    "#llllggllllllgg#",
    "#lgggggggggllgg#",
    "#gggggggggggggg#",
    "#ggggg#########.",
    "#gggg#twttwttwt#",
    "#gdgg#ttttttttt#",
    "#gggg#mppptttt#.",
    "#gdggg#wmpwtwt#.",
    "#ggggg#########.",
    "#gdggggllllllg#.",
    ".#bbbbbbbbbbb#..",
    "..###########..."]
DESCONHECIDO = [
    "..OO........OO..",
    ".OSSO......OSSO.",
    ".OSssOOOOOOssSO.",
    ".OsssssssssssSO.",
    "..OsssCCCCsssO..",
    ".OsssCCssCCsssO.",
    ".OssssssssCCssO.",
    ".OssssssCCCsssO.",
    ".OsssssCCsssssO.",
    ".OssssssssssssO.",
    "..OssssCCssssO..",
    "...OsssCCsssO...",
    "..OssssssssssO..",
    ".OssssssssssssO.",
    ".OssssssssssssO.",
    ".OOOOOOOOOOOOOO."]
RETRATOS: list[tuple[str, Recorte | list[str]]] = [
    ("galinha", Recorte("galinha", (0, 0))),
    ("porco", Recorte("porco", (8, 0))),
    ("vaca", Recorte("vaca", (16, 1))),
    ("ovelha", Recorte("ovelha", (8, 0))),
    ("sapo", Recorte("sapo", (0, 0))),
    ("coruja", Recorte("coruja", (0, 0))),
    ("raposa", Recorte("raposa", (7, 1), (16, 13), (0, 2))),
    ("jacare", Recorte("jacare", (16, 0), (16, 14), (0, 1), CONTORNO_FOLHA)),
    ("gaviaozinho", Recorte("gaviaozinho", (11, 6), quadro=(12, 27))),
    ("aguia", Recorte("aguia", (21, 10))),
    ("cobra", Recorte("cobra", (2, 1), quadro=(20, 23))),
    ("corvo", Recorte("corvo", (10, 5), quadro=(12, 26))),
    ("jacare_chefe", JACARE_CHEFE),
    ("gaviao_chefe", Recorte("chefe_gaviao", (32, 10))),
    ("desconhecido", DESCONHECIDO),
]


def album(pasta_arte: str) -> Image.Image:
    return lado_a_lado([_retrato(pasta_arte, nome, fonte) for nome, fonte in RETRATOS])


def _retrato(pasta_arte: str, nome: str, fonte: Recorte | list[str]) -> Image.Image:
    if isinstance(fonte, Recorte):
        return _recorta(pasta_arte, fonte)
    return imagem_do_mapa(nome, fonte, CORES, (LADO, LADO))


def _recorta(pasta_arte: str, recorte: Recorte) -> Image.Image:
    with Image.open(os.path.join(pasta_arte, recorte.arquivo + ".png")) as arquivo:
        tira = arquivo.convert("RGBA")
    (largura, altura), (indice, largura_quadro) = recorte.tamanho, recorte.quadro
    x0, y0 = recorte.canto[0] + indice * largura_quadro, recorte.canto[1]
    peca = tira.crop((x0, y0, x0 + largura, y0 + altura))
    _fecha_o_corte(peca, hexc(recorte.contorno))
    retrato = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 0))
    retrato.paste(peca, recorte.destino)
    return retrato


def _fecha_o_corte(peca: Image.Image, contorno: tuple[int, int, int, int]) -> None:
    """O que encosta na borda da janela foi cortado (ou ja era contorno): vira contorno. Os
    cantos saem, para o busto ficar arredondado."""
    largura, altura = peca.size
    for x, y in product(range(largura), range(altura)):
        na_borda = x in (0, largura - 1) or y in (0, altura - 1)
        if na_borda and peca.getpixel((x, y))[3]:
            peca.putpixel((x, y), contorno)
    for canto in product((0, largura - 1), (0, altura - 1)):
        peca.putpixel(canto, (0, 0, 0, 0))
