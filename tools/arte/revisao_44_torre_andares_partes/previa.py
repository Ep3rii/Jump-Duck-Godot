"""Previa do lote: as paredes repetidas ao lado da atual (2x), as decoracoes numa parede (6x) e a
lamina dos quadros animados (4x)."""
import os
from itertools import product

from PIL import Image

AREA_W, AREA_H = 256, 192
CHAO = AREA_H - 32
SEPARADOR = (255, 0, 68, 255)
FUNDO_LAMINA = (38, 43, 68, 255)
DECORACOES = (  # peca, quadro, x, y
    ("cenario/quadros", 0, 8, 12), ("cenario/quadros", 1, 36, 12), ("cenario/quadros", 2, 64, 12),
    ("cenario/janela_quebrada", 0, 100, 10), ("cenario/janela_quebrada", 7, 130, 10),
    ("cenario/gaiola", 0, 170, 8), ("cenario/gaiola", 4, 200, 8), ("cenario/gaiola", 12, 226, 8),
    ("cenario/vaso", 0, 60, 76), ("cenario/vaso", 1, 84, 76), ("cenario/mesa_mapa", 0, 116, 72))


def _abre(arte, nome):
    return Image.open(os.path.join(arte, nome + ".png")).convert("RGBA")


def _amplia_e_salva(img, vezes, caminho):
    img.resize((img.width * vezes, img.height * vezes), Image.NEAREST).save(caminho)


def _trecho(arte, parede, largura, altura):
    """Parede repetida com duas fileiras de tileset_pedra no chao e o pato."""
    cena = Image.new("RGBA", (largura, altura))
    for y, x in product(range(0, altura, 64), range(0, largura, 64)):
        cena.paste(parede, (x, y))
    bloco = _abre(arte, "tileset_pedra").crop((16, 0, 32, 16))
    chao = altura - 32
    for x, y in product(range(0, largura, 16), (chao, chao + 16)):
        cena.alpha_composite(bloco, (x, y))
    pato = _abre(arte, "pato_parado").crop((0, 0, 16, 16))
    cena.alpha_composite(pato, (24, chao - 16))
    return cena


def _paredes(ps, arte, out):
    """A atual e as cinco novas, cada uma com pato, chave, bloco solto e barril por cima."""
    paredes = [_abre(arte, "fundo/parede")]
    paredes += [gs[0].img() for nome, (gs, _, _) in ps.items() if nome.startswith("fundo/")]
    lamina = Image.new("RGBA", (AREA_W * 3 + 8, AREA_H * 2 + 4), SEPARADOR)
    extras = [(_abre(arte, "chave").crop((0, 0, 16, 16)), 60, CHAO - 40),
              (_abre(arte, "cenario/barril").crop((0, 0, 16, 18)), 200, CHAO - 18),
              (_abre(arte, "tileset_pedra").crop((16, 0, 32, 16)), 120, CHAO - 48)]
    for i, parede in enumerate(paredes):
        cena = _trecho(arte, parede, AREA_W, AREA_H)
        for img, x, y in extras:
            cena.alpha_composite(img, (x, y))
        lamina.paste(cena, ((i % 3) * (AREA_W + 4), (i // 3) * (AREA_H + 4)))
    _amplia_e_salva(lamina, 2, os.path.join(out, "revisao_44_paredes.png"))


def _decoracoes(ps, arte, out):
    cena = _trecho(arte, ps["fundo/parede_corredor"][0][0].img(), AREA_W, 128)
    for nome, quadro, x, y in DECORACOES:
        cena.alpha_composite(ps[nome][0][quadro].img(), (x, y))
    _amplia_e_salva(cena, 6, os.path.join(out, "revisao_44_decoracoes.png"))


def _lamina_dos_quadros(ps, out):
    animadas = [gs for gs, _, anim in ps.values() if anim]
    lamina = Image.new("RGBA", (max((gs[0].w + 2) * len(gs) for gs in animadas),
                                sum(gs[0].h + 4 for gs in animadas)), FUNDO_LAMINA)
    y = 0
    for gs in animadas:
        for i, quadro in enumerate(gs):
            lamina.alpha_composite(quadro.img(), (i * (quadro.w + 2), y))
        y += gs[0].h + 4
    _amplia_e_salva(lamina, 4, os.path.join(out, "revisao_44_quadros.png"))


def previa(ps, arte, out):
    _paredes(ps, arte, out)
    _decoracoes(ps, arte, out)
    _lamina_dos_quadros(ps, out)
