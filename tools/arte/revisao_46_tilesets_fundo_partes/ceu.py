"""Tiles do ceu (uma linha por hora) e das nuvens, com o teto de nuvens da chuva."""
import math
from itertools import product

from PIL import Image

from pixelkit.canvas import BAYER4
from revisao_46_tilesets_fundo_partes.atlas import T, encaixa

# as 5 faixas de cada hora, de cima para baixo (mesma ordem de horas_ceu.gd): manha, dia, tarde,
# entardecer, noite, brejo, tarde sombria
HORAS = [("0099db", "0099db", "2ce8f5", "c0cbdc", "ffffff"), ("0099db", "0099db", "0099db", "2ce8f5", "c0cbdc"),
         ("0099db", "0099db", "c0cbdc", "ead4aa", "e8b796"), ("3a4466", "68386c", "b55088", "f77622", "feae34"),
         ("181425", "181425", "262b44", "262b44", "3a4466"), ("262b44", "3a4466", "5a6988", "8b9bb4", "3e8948"),
         ("262b44", "3a4466", "5a6988", "c28569", "d77643")]
NOITE = 4
ESTRELAS = [[(3, 4), (12, 11)], [(8, 2)], [(5, 9), (13, 3), (1, 14)]]  # px em cada tile com estrela
COLUNAS = 5 + 4 + len(ESTRELAS)  # faixas lisas, passagens entre elas e o ceu com estrelas
CHUVA = {(255, 255, 255): (139, 155, 180), (192, 203, 220): (90, 105, 136)}  # branco e gelo -> chumbo
TETO_W, TETO_H = 192, 64
# barrigas da base do teto de chuva: (x do meio, meia largura, y mais baixo)
BARRIGAS = [(14, 26, 50), (56, 30, 54), (100, 24, 49), (140, 28, 55), (178, 24, 51)]
CORPO_DO_TETO_Y, BARRIGA_Y, SOMBRA_DO_TETO = 29, 42, 4


def _cor(hexa):
    return tuple(int(hexa[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def tiles_do_ceu():
    atlas = Image.new("RGBA", (COLUNAS * T, len(HORAS) * T))
    for linha, faixas in enumerate(HORAS):
        cores = [_cor(c) for c in faixas]
        for i, cor in enumerate(cores):
            atlas.paste(cor, (i * T, linha * T, (i + 1) * T, (linha + 1) * T))
        for i in range(4):
            _passagem(atlas, (5 + i) * T, linha * T, cores[i], cores[i + 1])
        for i, pontos in enumerate(ESTRELAS):
            _com_estrelas(atlas, (9 + i) * T, linha * T, cores[0], pontos if linha == NOITE else [])
    return atlas


def _passagem(atlas, x0, y0, de_cima, de_baixo):
    """De uma faixa para a outra em quadriculado (Bayer), sem cor fora da paleta."""
    for y, x in product(range(T), range(T)):
        limiar = (BAYER4[y % 4][x % 4] + 0.5) / 16.0
        atlas.putpixel((x0 + x, y0 + y), de_baixo if (y + 0.5) / T > limiar else de_cima)


def _com_estrelas(atlas, x0, y0, fundo, pontos):
    atlas.paste(fundo, (x0, y0, x0 + T, y0 + T))
    for i, (x, y) in enumerate(pontos):
        atlas.putpixel((x0 + x, y0 + y), (255, 255, 255, 255) if i == 0 else (139, 155, 180, 255))


def tiles_das_nuvens(abre):
    """Linhas: grande (6x2 tiles), media (4x2) ao lado, pequena (3x1); embaixo o teto de chuva (12x4)."""
    grande, media, pequena = (encaixa(abre("nuvem_%s" % n)) for n in ("grande", "media", "pequena"))
    atlas = Image.new("RGBA", (16 * T, 6 * T), (0, 0, 0, 0))
    atlas.paste(grande, (0, 0))
    atlas.paste(media, (6 * T, 0))
    atlas.paste(pequena, (10 * T, T))
    atlas.paste(_teto_de_chuva(abre("nuvem_grande"), abre("nuvem_media")), (0, 2 * T))
    return atlas


def _teto_de_chuva(grande, media):
    """Nuvens carregadas coladas umas nas outras, cheias em cima; emenda dos lados."""
    teto = Image.new("RGBA", (TETO_W, TETO_H), (0, 0, 0, 0))
    teto.paste((90, 105, 136, 255), (0, 0, TETO_W, 42))
    for peca, x, y in ((grande, -20, 14), (grande, 60, 10), (grande, 118, 18), (media, 30, 30), (media, 100, 26)):
        carregada = _troca_cores(peca)
        for volta in (-TETO_W, 0, TETO_W):
            _cola(teto, carregada, x + volta, y)
    _arredonda_base(teto)
    return teto


def _arredonda_base(teto):
    """Uma base so, em barrigas arredondadas: sem ela o ceu aparecia em buracos retos entre as nuvens."""
    claro, sombra = (cor + (255,) for cor in CHUVA.values())
    for x in range(TETO_W):
        fim = max(_fim_da_barriga(x + volta, *barriga) for volta in (-TETO_W, 0, TETO_W) for barriga in BARRIGAS)
        for y in range(CORPO_DO_TETO_Y, TETO_H):
            cor = claro if y < fim - SOMBRA_DO_TETO else sombra
            teto.putpixel((x, y), cor if y < fim else (0, 0, 0, 0))


def _fim_da_barriga(x, meio, meia_largura, fundo):
    lado = min(1.0, abs(x + 0.5 - meio) / meia_largura)
    return round(BARRIGA_Y + (fundo - BARRIGA_Y) * math.sqrt(1 - lado * lado))


def _cola(base, peca, x, y):
    folha = Image.new("RGBA", base.size, (0, 0, 0, 0))
    folha.paste(peca, (x, y))
    base.alpha_composite(folha)


def _troca_cores(peca):
    nova = peca.copy()
    for y, x in product(range(peca.height), range(peca.width)):
        r, g, b, a = peca.getpixel((x, y))
        if a:
            nova.putpixel((x, y), CHUVA.get((r, g, b), (90, 105, 136)) + (255,))
    return nova
