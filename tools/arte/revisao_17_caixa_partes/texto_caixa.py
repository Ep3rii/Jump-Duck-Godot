"""Medidas e quebra de texto iguais as de scripts/interface/caixa_texto/texto_caixa.gd e
scripts/interface/ui/legenda_ui.gd (a previa mostra o que o jogo desenha)."""
from revisao_17_caixa_partes.fonte import escreve
from revisao_17_caixa_partes.glifos_dados import F_TOP

LINHA, PAD_X, PAD_Y, PAD_BAIXO = 9, 8, 8, 9
LEGENDA_LARGURA, LEGENDA_LARG_MIN = 264, 160  # FilaLegendas.LEGENDA_LARGURA, LegendaUi.LEGENDA_LARG_MIN
LARGURA_BALAO = 200  # dica.gd


def largura(larguras, s):
    """FontePequena.largura: soma das larguras + 1 px entre letras (letra sem glifo = 2 px)."""
    if not s:
        return 0
    return sum(larguras[c][1] if c in larguras else 2 for c in s) + len(s) - 1


def _quebra_bloco(larguras, bloco, max_w, out):
    linha = ""
    for pal in bloco.split():
        tenta = pal if not linha else linha + " " + pal
        if not linha or largura(larguras, tenta) <= max_w:
            linha = tenta
            continue
        out.append(linha)
        linha = pal
    out.append(linha)


def quebra(larguras, texto, max_w):
    """TextoCaixa.quebra."""
    out = []
    for bloco in texto.replace("\n", "|").split("|"):
        _quebra_bloco(larguras, bloco, max_w, out)
    return out


def tamanho_caixa(larguras, linhas, largura_min=0):
    """TextoCaixa.medida + tamanho_caixa."""
    mw = max(largura(larguras, l) for l in linhas)
    mh = max(1, len(linhas)) * LINHA - (LINHA - 7)
    return max(largura_min, mw + PAD_X * 2 + 1), mh + PAD_Y + PAD_BAIXO


def desenha_linhas(cena, fonte, larguras, x, y, linhas, centro):
    """TextoCaixa.desenha_linhas: o topo da letra de 5 px fica em y + i * LINHA."""
    for i, l in enumerate(linhas):
        lx = x - largura(larguras, l) // 2 if centro else x
        cena.alpha_composite(escreve(fonte, larguras, l), (lx, y + i * LINHA - F_TOP))
