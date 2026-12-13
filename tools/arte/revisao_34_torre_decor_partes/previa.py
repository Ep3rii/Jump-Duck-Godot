"""Previa do lote: as pecas montadas numa sala da torre (3x) e a lamina dos quadros animados (4x)."""
import os

from PIL import Image

from revisao_34_torre_decor_partes.cores import N

CENA_W, CENA_H = 384, 216
CHAO = 192
NO_CHAO = [("cenario/estante", 24, 0), ("cenario/estante", 58, 1), ("cenario/barril", 84, 0),
           ("cenario/barril", 100, 1), ("cenario/barris_pilha", 132, 0),
           ("cenario/armadura", 172, 0), ("cenario/caixotes", 214, 0),
           ("cenario/caixotes", 248, 1), ("cenario/velas", 278, 0),
           ("cenario/candelabro", 300, 0), ("cenario/armadura", 330, 6),
           ("cenario/barril", 360, 0)]
NA_PAREDE = [("cenario/tapecaria", 92, 40, 3), ("cenario/retrato_rei", 140, 70, 0),
             ("cenario/janela_grade", 214, 60, 4), ("cenario/escudo", 262, 70, 0),
             ("cenario/escudo", 292, 70, 1), ("cenario/escudo", 322, 70, 2)]


def _quadro(ps, nome, i=0):
    return ps[nome][0][i].img()


def _sala(arte):
    """Parede de fundo e as fileiras de blocos de pedra no chao e no teto."""
    parede = Image.open(os.path.join(arte, "fundo", "parede.png")).convert("RGBA")
    tiles = Image.open(os.path.join(arte, "tileset_pedra.png")).convert("RGBA")
    cena = Image.new("RGBA", (CENA_W, CENA_H), (0, 0, 0, 255))
    for y in range(0, CENA_H, 64):
        for x in range(0, CENA_W, 64):
            cena.alpha_composite(parede, (x, y))
    bloco = tiles.crop((16, 0, 32, 16))
    for x in range(0, CENA_W, 16):
        cena.alpha_composite(bloco, (x, CHAO))
        cena.alpha_composite(tiles.crop((16, 16, 32, 32)), (x, CHAO + 16))
        cena.alpha_composite(bloco, (x, 0))
    return cena


def _cena(ps, arte, out):
    cena = _sala(arte)
    for nome, x, i in NO_CHAO:
        im = _quadro(ps, nome, i)
        # a armadura assenta pelo meio do pedestal (x 12 do quadro), nao pelo meio do quadro
        cena.alpha_composite(im, (x - im.width // 2 if nome != "cenario/armadura" else x - 12, CHAO - im.height))
    for nome, x, y, i in NA_PAREDE:
        im = _quadro(ps, nome, i)
        cena.alpha_composite(im, (x - im.width // 2, y))
    cena.alpha_composite(_quadro(ps, "cenario/corrente_elo"), (172 - 12, 16))
    cena.alpha_composite(_quadro(ps, "cenario/correntes", 2), (172 - 12, 32))
    cena.alpha_composite(_quadro(ps, "cenario/teia", 0), (0, 16))
    cena.alpha_composite(_quadro(ps, "cenario/teia", 16 + 5), (CENA_W - 32, 16))
    pato = Image.open(os.path.join(arte, "pato_parado.png")).convert("RGBA").crop((0, 0, 16, 16))
    cena.alpha_composite(pato, (150, CHAO - 16))
    cena.resize((CENA_W * 3, CENA_H * 3), Image.NEAREST).save(os.path.join(out, "revisao_34_torre_decor.png"))


def _lamina(ps, out):
    """Quadros das animadas, ampliados 4x num fundo de parede escura."""
    animadas = [n for n, (gs, l, a) in ps.items() if a]
    alt = sum(ps[n][0][0].h + 4 for n in animadas)
    larg = max(ps[n][0][0].w + 2 for n in animadas) * N
    lam = Image.new("RGBA", (larg, alt), (38, 43, 68, 255))
    y = 0
    for n in animadas:
        gs = ps[n][0]
        for i in range(N):
            lam.alpha_composite(gs[i].img(), (i * (gs[0].w + 2), y))
        y += gs[0].h + 4
    lam.resize((lam.width * 4, lam.height * 4), Image.NEAREST).save(
        os.path.join(out, "revisao_34_torre_decor_quadros.png"))


def previa(ps, arte, out):
    _cena(ps, arte, out)
    _lamina(ps, out)
