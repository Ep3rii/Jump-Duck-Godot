"""Tiles da torre por dentro: a janela de cada andar ja com o que se ve por ela, e o friso dourado."""
from PIL import Image

from revisao_46_tilesets_fundo_partes.atlas import T
from revisao_46_tilesets_fundo_partes.ceu import ESTRELAS, HORAS, NOITE, _cor

# (hora, andar) de cada andar da torre, na ordem de temas_fundo.gd: corredor, trono, escadaria,
# vento e poco
ANDARES = [(3, 0), (3, 1), (4, 2), (4, 3), (4, 3)]
JANELA_W, JANELA_H = 48, 64
FRISO = [("3e2731", 1), ("fee761", 1), ("feae34", 2), ("f77622", 1), ("3e2731", 1)]


def tiles_das_janelas(abre):
    atlas = Image.new("RGBA", (JANELA_W * len(ANDARES), JANELA_H), (0, 0, 0, 0))
    vista, moldura = abre("janela_vista"), abre("janela")
    for i, (hora, andar) in enumerate(ANDARES):
        janela = Image.new("RGBA", (JANELA_W, JANELA_H), (0, 0, 0, 0))
        cx, cy = JANELA_W // 2, JANELA_H // 2  # centro do vidro
        janela.paste(_cor(HORAS[hora][1]), (cx - 12, cy - 22, cx + 12, cy))
        janela.paste(_cor(HORAS[hora][3]), (cx - 12, cy, cx + 12, cy + 24))
        for x, y in ESTRELAS[2] if hora == NOITE else []:
            janela.putpixel((cx - 10 + x, cy - 20 + y), (255, 255, 255, 255))
        janela.alpha_composite(vista.crop((andar * 24, 0, andar * 24 + 24, 46)), (cx - 12, cy - 22))
        janela.alpha_composite(moldura, (cx - 18, cy - 30))
        atlas.paste(janela, (i * JANELA_W, 0))
    return atlas


def tile_do_friso():
    """Faixa de ouro nos 6 px de baixo do tile, com um rebite no meio."""
    tile = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    y = T - sum(altura for _, altura in FRISO)
    for cor, altura in FRISO:
        tile.paste(_cor(cor), (0, y, T, y + altura))
        y += altura
    tile.paste(_cor("fee761"), (7, T - 4, 9, T - 2))
    return tile
