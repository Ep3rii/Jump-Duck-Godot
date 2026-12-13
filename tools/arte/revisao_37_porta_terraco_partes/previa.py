"""Previa da porta do terraco em tools/arte/saida/: revisao_37.png (os 16 quadros do fundo e as
duas frentes ampliados 4x, a porta na parede da torre e o pato atravessando) e o GIF
revisao_37_porta.gif (destranca, abre, o pato entra na luz e a porta fecha atras dele)."""
import os
from itertools import product

from PIL import Image

from revisao_30_portao_partes.cores import ESC, PEDRA
from revisao_30_portao_partes.medidas import H, W
from revisao_37_porta_terraco_partes.frente import MURO_W

ESCURO = (24, 20, 37, 255)
CINZA = (90, 90, 90, 255)
SEPARACAO = 2
AMPLIA = 4


def _grade(quadros, por_linha=8):
    linhas = (len(quadros) + por_linha - 1) // por_linha
    cw, ch = quadros[0].width + SEPARACAO, quadros[0].height + SEPARACAO
    im = Image.new("RGBA", (cw * por_linha, ch * linhas), ESCURO)
    for i, q in enumerate(quadros):
        im.alpha_composite(q, ((i % por_linha) * cw, (i // por_linha) * ch))
    return im


def _pato(arte, q):
    """Um quadro do pato correndo (pato_correndo.png, 16 quadros de 16x16), olhando a direita."""
    im = Image.open(os.path.join(arte, "pato_correndo.png")).convert("RGBA")
    fw = im.width // 16
    return im.crop((q % 16 * fw, 0, q % 16 * fw + fw, im.height))


def cena(pecas, f, pato_x, direita=True, pato_q=0):
    """Cena 1:1 com o chao: fundo, pato (pe na soleira), frente e 32 px de muro do lado da frente.
    pecas = (fundos, frentes_dir, frentes_esq, muro, arte); pato_x = meio do pato no quadro."""
    fundos, fr_dir, fr_esq, muro, arte = pecas
    muro_px = 2 * MURO_W
    ox = 0 if direita else muro_px
    im = Image.new("RGBA", (W + muro_px, H + 4), ESCURO)
    im.alpha_composite(fundos[f], (ox, 0))
    pato = _pato(arte, pato_q)
    im.alpha_composite(pato, (ox + int(pato_x) - pato.width // 2, H - pato.height))
    im.alpha_composite((fr_dir if direita else fr_esq)[f], (ox, 0))
    for k in range(0, muro_px, MURO_W):
        im.alpha_composite(muro, (ox + W + k if direita else muro_px - MURO_W - k, 0))
    for x, y in product(range(im.width), range(H, H + 4)):
        im.putpixel((x, y), PEDRA if y > H else ESC)
    return im


def _na_parede(fundos, arte):
    """A porta fechada e aberta na parede da torre."""
    parede = Image.open(os.path.join(arte, "fundo", "parede.png")).convert("RGBA")
    im = Image.new("RGBA", (128, 84), ESCURO)
    for y, x in product(range(0, 84, parede.height), range(0, 128, parede.width)):
        im.alpha_composite(parede, (x, y))
    im.alpha_composite(fundos[1], (8, 84 - 4 - H))
    im.alpha_composite(fundos[15], (72, 84 - 4 - H))
    for x, y in product(range(128), range(80, 84)):
        im.putpixel((x, y), PEDRA if y > 80 else ESC)
    return im


def _passos(pecas):
    """O pato entrando pela direita (fase 9) e saindo de dentro pela esquerda (fase 10)."""
    tiras = [cena(pecas, 15, x, True, i * 3) for i, x in enumerate((24, 32, 38, 44, 52, 62))]
    tiras += [cena(pecas, 15, x, False, i * 3) for i, x in enumerate((-6, 2, 8, 14, 22, 30))]
    return _grade(tiras, 6)


def _empilha(partes):
    largura = max(p.width for p in partes)
    altura = sum(p.height for p in partes) + 12 * (len(partes) - 1)
    out = Image.new("RGBA", (largura, altura), CINZA)
    y = 0
    for p in partes:
        out.alpha_composite(p, (0, y))
        y += p.height + 12
    return out


def _gif(pecas, caminho):
    fr = [cena(pecas, f % 4, 4) for f in range(8)]
    fr += [cena(pecas, f, 4) for f in range(4, 16)]
    fr += [cena(pecas, 15, 20 + k, True, k // 3) for k in range(0, 72, 3)]
    fr += [cena(pecas, f, 50, False) for f in range(15, 7, -1)]
    fr = [g.convert("RGB").resize((g.width * 5, g.height * 5), Image.NEAREST) for g in fr]
    fr[0].save(caminho, save_all=True, append_images=fr[1:], duration=110, loop=0, disposal=1)


def previa(pecas, pasta):
    """Grava revisao_37.png e revisao_37_porta.gif em 'pasta'."""
    fundos, fr_dir, fr_esq, _, arte = pecas
    partes = [_grade(fundos), _grade(fr_dir + fr_esq), _na_parede(fundos, arte), _passos(pecas)]
    out = _empilha([p.resize((p.width * AMPLIA, p.height * AMPLIA), Image.NEAREST) for p in partes])
    out.save(os.path.join(pasta, "revisao_37.png"))
    _gif(pecas, os.path.join(pasta, "revisao_37_porta.gif"))
