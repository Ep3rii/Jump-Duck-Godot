"""Previa ampliada (falas, baloes de placa, icones, folha e fonte) e os GIFs dos icones."""
import os
from itertools import product

from PIL import Image
from revisao_17_caixa_partes.cores import AMAR_L, N
from revisao_17_caixa_partes.fonte import escreve
from revisao_17_caixa_partes.glifos_dados import F_TOP
from revisao_17_caixa_partes.nove_fatias import PECAS, nove
from revisao_17_caixa_partes.texto_caixa import (LARGURA_BALAO, LEGENDA_LARG_MIN, LEGENDA_LARGURA, PAD_X,
                                                 PAD_Y, desenha_linhas, largura, quebra, tamanho_caixa)

CEU = (0, 153, 219, 255)
ESCALA = 4
CENA_W, CENA_H = 420, 250
COR_PE_DA_PLACA = (115, 62, 57, 255)
FUNDO_GIF = (59, 39, 49, 255)
ESCALA_GIF = 12
BALOES = (("madeira", 340, "A FAZENDA DO PATO|E DA PATA"),
          ("pedra", 340, "BAIXO + PULO DESCE|PELOS DEGRAUS FINOS"))


def fala_previa(cena, folha, fonte, larguras, avancar, tema, cx, y0, nome, texto, q):
    """LegendaUi.desenha (fala que espera tecla, texto inteiro). Devolve a altura usada."""
    linhas = quebra(larguras, texto, LEGENDA_LARGURA)
    w, h = tamanho_caixa(larguras, linhas, LEGENDA_LARG_MIN)
    w = max(w, largura(larguras, nome) + 9 + 16)
    x0 = cx - w // 2
    cena.alpha_composite(nove(folha, "caixa_" + tema, w, h), (x0, y0))
    wa = largura(larguras, nome) + 9
    cena.alpha_composite(nove(folha, "aba_" + tema, wa, 15), (x0 + 6, y0 - 10))
    cena.alpha_composite(escreve(fonte, larguras, nome, AMAR_L), (x0 + 10, y0 - 10 + 8 - 2 - F_TOP))
    desenha_linhas(cena, fonte, larguras, x0 + PAD_X, y0 + PAD_Y, linhas, False)
    cena.alpha_composite(avancar[q], (x0 + w - 16, y0 + h - 10))
    return h


def placa_previa(cena, folha, fonte, larguras, tema, px, py, texto):
    """dica.gd _desenha_balao com o balao aberto; (px, py) = pe da placa."""
    linhas = quebra(larguras, texto, LARGURA_BALAO)
    w, h = tamanho_caixa(larguras, linhas)
    topo = py - 22
    x0 = px - w // 2
    y0 = topo - 4 - h
    cena.alpha_composite(nove(folha, "caixa_" + tema, w, h), (x0, y0))
    bx = min(max(-4, x0 - px + 2), x0 - px + w - 10)
    x1, y1, pw, ph = PECAS["bico_" + tema][:4]
    cena.alpha_composite(folha.crop((x1, y1, x1 + pw, y1 + ph)), (px + bx, y0 + h - 1))
    desenha_linhas(cena, fonte, larguras, x0 + w // 2, y0 + PAD_Y, linhas, True)
    return x0, y0, w, h


def _falas(cena, folha, fonte, larguras, avancar):
    """Falas como LegendaUi: caixa no alto, aba com o nome, texto quebrado em 264 px, seta de avancar."""
    cx = 150
    h1 = fala_previa(cena, folha, fonte, larguras, avancar, "madeira", cx, 14, "REI GAVIÃO",
                     "ORA, ORA... O PATINHO DA FAZENDA! VEIO BUSCAR A PATA? ANTES TERÁ QUE ME VENCER!", 4)
    fala_previa(cena, folha, fonte, larguras, avancar, "pedra", cx, 14 + h1 + 16, "REI GAVIÃO",
                "A PATA É MINHA! DESTA VEZ EU NÃO VOU FUGIR!|AÇÃO: ÁÀÂÃ ÉÊ Í ÓÔÕ Ú Ç 0123456789 ?!.,:()", 10)


def _baloes(cena, folha, fonte, larguras):
    """Baloes de placa (dica.gd), um de cada tema, com o pe da placa marcado."""
    for tema, px, texto in BALOES:
        py = 66 if tema == "madeira" else 124
        placa_previa(cena, folha, fonte, larguras, tema, px, py, texto)
        for xx, yy in product(range(px - 8, px + 8), range(py - 20, py)):
            cena.putpixel((xx, yy), COR_PE_DA_PLACA)


def _gifs(ler, avancar, out):
    for nome, qs in (("ler", ler), ("avancar", avancar)):
        fr = []
        for q in qs:
            bg = Image.new("RGBA", q.size, FUNDO_GIF)
            bg.alpha_composite(q)
            fr.append(bg.convert("RGB").resize((q.width * ESCALA_GIF, q.height * ESCALA_GIF), Image.NEAREST))
        fr[0].save(os.path.join(out, "revisao_17_%s.gif" % nome), save_all=True,
                   append_images=fr[1:], duration=70, loop=0, disposal=1)


def previa(folha, ler, avancar, fonte, larguras, caminho_fonte_antiga, out):
    cena = Image.new("RGBA", (CENA_W, CENA_H), CEU)
    _falas(cena, folha, fonte, larguras, avancar)
    _baloes(cena, folha, fonte, larguras)
    for i in range(N):
        cena.alpha_composite(ler[i], (10 + i * 12, 128))
        cena.alpha_composite(avancar[i], (10 + i * 12, 142))
    cena.alpha_composite(folha, (10, 158))
    cena.alpha_composite(fonte, (10, 195))
    # comparacao com a fonte antiga (7 px), se existir
    if os.path.exists(caminho_fonte_antiga):
        fa = Image.open(caminho_fonte_antiga).convert("RGBA")
        cena.alpha_composite(fa.crop((0, 0, min(fa.width, CENA_W - 20), fa.height)), (10, 210))
    cena.resize((CENA_W * ESCALA, CENA_H * ESCALA), Image.NEAREST).save(os.path.join(out, "revisao_17.png"))
    _gifs(ler, avancar, out)
