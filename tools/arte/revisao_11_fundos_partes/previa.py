"""Previa ampliada (tools/arte/saida/revisao_11.png) e os GIFs das pecas animadas."""
import os
from itertools import product

from PIL import Image
from revisao_11_fundos_partes.catalogo import QUADRO
from revisao_11_fundos_partes.conferencia import quadros_de

CEU = (0, 153, 219, 255)
CEU_BAIXO = (44, 232, 245, 255)
PAREDE = (38, 43, 68, 255)
LARGURA_MINIMA = 1600
ESPACO_ENTRE_LINHAS = 12
# tileset: cena com escadas, (coluna, linha) -> bloco
CENA_DAS_ESCADAS = {(0, 3): 5, (1, 3): 5, (2, 3): 36, (3, 2): 36, (4, 1): 36, (5, 1): 5,
                    (6, 1): 37, (7, 2): 37, (8, 3): 37, (9, 3): 5}


def gif(out, nome, quadros, escala, fundo, dur):
    fr = []
    for q in quadros:
        bg = Image.new("RGBA", q.size, fundo)
        bg.alpha_composite(q)
        fr.append(bg.convert("RGB").resize((q.width * escala, q.height * escala), Image.NEAREST))
    fr[0].save(os.path.join(out, "revisao_11_%s.gif" % nome), save_all=True,
               append_images=fr[1:], duration=dur, loop=0, disposal=1)


def _amplia(im, esc):
    return im.resize((im.width * esc, im.height * esc), Image.NEAREST)


def _linhas_animadas(p):
    """Sol (2x), tocha (5x), bandeira (4x), passaro (10x), quadros lado a lado."""
    linhas = []
    for nome, esc, bg in (("fundo/sol", 2, CEU), ("fundo/tocha", 5, PAREDE),
                          ("fundo/bandeira", 4, PAREDE), ("fundo/passaro", 10, CEU)):
        im = p[nome]
        fw = QUADRO[nome]
        q = quadros_de(im, fw)
        sep = 2
        lin = Image.new("RGBA", ((fw + sep) * len(q), im.height), bg)
        for i, fr in enumerate(q):
            lin.alpha_composite(fr, (i * (fw + sep), 0))
        linhas.append(_amplia(lin, esc))
    return linhas


def _vistas_na_janela(p, caminho_janela):
    """Cada andar com o ceu de dia atras e a moldura da janela por cima."""
    jan = Image.open(caminho_janela).convert("RGBA")
    vis = Image.new("RGBA", (5 * 44, 60), PAREDE)
    for a in range(5):
        ox = a * 44 + 2
        fr = p["fundo/janela_vista"].crop((a * 24, 0, a * 24 + 24, 46))
        sky = Image.new("RGBA", (24, 46), (0, 0, 0, 0))
        for y, x in product(range(46), range(24)):
            sky.putpixel((x, y), CEU if y < 22 else CEU_BAIXO)
        sky.alpha_composite(fr)
        vis.alpha_composite(sky, (ox + 6, 2 + 8))
        vis.alpha_composite(jan, (ox, 2))
    return _amplia(vis, 4)


def _vista_crua(p):
    vista_cru = p["fundo/janela_vista"]
    cru = Image.new("RGBA", (vista_cru.width + 8, 46), CEU)
    cru.alpha_composite(vista_cru, (0, 0))
    return _amplia(cru, 4)


def _bloco(ts, t):
    return ts.crop(((t % 4) * 16, (t // 4) * 16, (t % 4) * 16 + 16, (t // 4) * 16 + 16))


def _tileset_e_cena(p):
    """Folha do tileset + cena com escadas (terra embaixo de cada bloco)."""
    ts = p["tileset_grama"]
    cena = Image.new("RGBA", (160, 64), CEU)
    for (tx, ty), t in CENA_DAS_ESCADAS.items():
        cena.alpha_composite(_bloco(ts, t), (tx * 16, ty * 16))
        for yy in range(ty + 1, 4):
            cena.alpha_composite(ts.crop((16, 48, 32, 64)), (tx * 16, yy * 16))
    folha = Image.new("RGBA", (64 + 8 + 160, 160), CEU)
    folha.alpha_composite(ts, (0, 0))
    folha.alpha_composite(cena, (72, 0))
    return _amplia(folha, 5)


def _empilha(linhas, caminho):
    H = sum(l.height + ESPACO_ENTRE_LINHAS for l in linhas)
    out = Image.new("RGBA", (max(LARGURA_MINIMA, max(l.width for l in linhas)), H),
                    (90, 90, 90, 255))
    y = 0
    for l in linhas:
        out.alpha_composite(l, (0, y))
        y += l.height + ESPACO_ENTRE_LINHAS
    out.save(caminho)


def previa(p, out, caminho_janela):
    """out: pasta tools/arte/saida; caminho_janela: fundo/janela.png (moldura por cima)."""
    linhas = _linhas_animadas(p)
    linhas.append(_vistas_na_janela(p, caminho_janela))
    linhas.append(_vista_crua(p))
    linhas.append(_tileset_e_cena(p))
    _empilha(linhas, os.path.join(out, "revisao_11.png"))
    gif(out, "sol", quadros_de(p["fundo/sol"], 48), 4, CEU, 220)
    gif(out, "tocha", quadros_de(p["fundo/tocha"], 16), 8, PAREDE, 80)
    gif(out, "bandeira", quadros_de(p["fundo/bandeira"], 20), 6, PAREDE, 125)
    gif(out, "passaro", quadros_de(p["fundo/passaro"], 8), 12, CEU, 62)
