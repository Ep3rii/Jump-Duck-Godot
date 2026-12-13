"""Tileset de grama: contorno do topo na familia vegetacao e a linha 9 (escadas) refeita."""
from itertools import product

from PIL import Image
from revisao_11_fundos_partes.cores import c, hex_de

T = {h: c(h) for h in ("265c42", "193c3e", "63c74d", "3e8948", "733e39", "b86f50", "3e2731")}
TAMANHO_DA_FOLHA = (64, 160)
ALTURA_SEM_ESCADAS = 144  # linhas 0-8 de blocos de 16


def _troca_contorno_do_topo(topo):
    d = topo.load()
    for y, x in product(range(ALTURA_SEM_ESCADAS), range(64)):
        p = d[x, y]
        if p[3] and hex_de(p) == "265c42":
            d[x, y] = T["193c3e"]


def _cor_da_grama_do_degrau(k, dd):
    if k == 0:
        return T["193c3e"]                  # quina (espelho do degrau)
    if dd == 3:
        return T["3e8948"]                  # fio de sombra da grama
    if k == 3 and dd == 1:
        return T["265c42"]                  # sombra interna no canto do degrau
    return T["63c74d"]


def _cor_do_degrau(x, y, yt, interior, franja):
    dd = y - yt
    k = x % 4
    if dd == 0:
        return T["193c3e"]                      # contorno do topo
    if dd < 4:
        return _cor_da_grama_do_degrau(k, dd)
    if dd >= 6:
        return interior[x, y]
    # franja serrilhada copiada do bloco 16 (linha 6 e 7)
    if k == 0 and dd == 4:
        return T["3e8948"]
    p = franja[x, 6 + dd - 4]
    return p if p[3] else interior[x, y]


def _bloco_da_escada(sheet):
    interior = sheet.crop((16, 48, 32, 64)).load()   # bloco 13 (terra)
    franja = sheet.crop((0, 64, 16, 80)).load()      # bloco 16: linhas 6-7 = a franja da grama
    blk = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    b = blk.load()
    for x in range(16):
        yt = 12 - 4 * (x // 4)       # topo do degrau (mesma conta da colisao em solids.gd)
        for y in range(yt, 16):
            b[x, y] = _cor_do_degrau(x, y, yt, interior, franja)
    return blk


def tileset(caminho_tileset):
    sheet = Image.open(caminho_tileset).convert("RGBA")
    assert sheet.size == TAMANHO_DA_FOLHA, sheet.size
    novo = Image.new("RGBA", TAMANHO_DA_FOLHA, (0, 0, 0, 0))
    topo = sheet.crop((0, 0, 64, ALTURA_SEM_ESCADAS))
    _troca_contorno_do_topo(topo)
    novo.paste(topo, (0, 0))
    blk = _bloco_da_escada(sheet)
    novo.paste(blk, (0, ALTURA_SEM_ESCADAS))
    novo.paste(blk.transpose(Image.FLIP_LEFT_RIGHT), (16, ALTURA_SEM_ESCADAS))
    return novo
