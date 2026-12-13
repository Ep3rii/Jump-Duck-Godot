"""Celeiro de fundo: o mesmo celeiro, menor e um tom abaixo, para a camada de parallax."""
from itertools import product

from cenario_partes.celeiro import CONTORNOS_CELEIRO, JUNTAS_CELEIRO, celeiro16, sombra_da_aba
from estilo import Desenho, P
from pixelkit.paleta import hexc

# Cores do celeiro de fundo: um tom abaixo das do celeiro do jogo (como as colinas de perto,
# mais escuras que a grama da fase), todas da Endesga 32; o contorno fica igual.
CELEIRO_FUNDO_CORES = {
    "e43b44": "be4a2f", "f6757a": "d77643", "be4a2f": "a22633",  # parede (cor, luz, sombra)
    "b86f50": "733e39", "c28569": "b86f50", "733e39": "3e2731",  # telhado
    "ffffff": "c0cbdc", "c0cbdc": "8b9bb4",  # friso, portao e janela
    "3a4466": "262b44",  # vidro
}


def _portao_e_janela_fundo(d, H):
    # portao de duas folhas com X
    d.rect(68, 88, 72, H - 88, P["branco"], "friso")
    for px in (72, 106):
        d.rect(px, 92, 30, H - 92, P["vermelho_sombra"], "porta")
        d.linha(px, 92, px + 29, H - 2, P["branco"], so=["porta"], grossura=2)
        d.linha(px + 29, 92, px, H - 2, P["branco"], so=["porta"], grossura=2)
    # janela do sotao
    d.rect(90, 36, 28, 26, P["branco"], "friso")
    d.rect(94, 40, 20, 18, P["janela"], "vidro")
    d.rect(102, 40, 4, 18, P["branco"], "friso")


def celeiro_fundo():
    """O mesmo celeiro, menor (cerca de 2/3: 104x76 px do jogo) e com menos detalhe, para a
    camada de parallax mais perto da tela (scripts/cenario/parallax.gd). Desenhado de novo nesta
    medida (nada de reduzir a peca grande): tabuas, friso, portao com X e janela do sotao."""
    W, H = 208, 152
    d = Desenho(W, H)
    d.poli([(2, 86), (28, 32), (104, 0), (180, 32), (206, 86), (196, 86), (196, 78), (12, 78),
            (12, 86)], P["madeira"], "telhado")
    d.poli([(12, 78), (40, 46), (104, 18), (168, 46), (196, 78)], P["vermelho"], "parede")
    d.rect(12, 78, 184, H - 78, P["vermelho"], "parede")
    for x in range(26, 196, 16):
        d.rect(x, 16, 1, H, P["vermelho_sombra"], None, so=["parede"])
    d.sombra("parede", P["vermelho_sombra"], dx=8, dy=0)
    d.luz("parede", P["vermelho_luz"], dx=4, dy=0)
    sombra_da_aba(d.cv, W, H, 4)
    d.sombra("telhado", P["madeira_sombra"], dx=0, dy=4)
    d.luz("telhado", P["madeira_luz"], dx=0, dy=2)
    d.rect(13, 78, 182, 4, P["branco"], "friso")
    _portao_e_janela_fundo(d, H)
    d.contorno(CONTORNOS_CELEIRO, juntas=JUNTAS_CELEIRO)
    return d


def celeiro_fundo16():
    cv = celeiro16(celeiro_fundo())
    troca = {hexc(a)[:3]: hexc(b) for a, b in CELEIRO_FUNDO_CORES.items()}
    for y, x in product(range(cv.h), range(cv.w)):
        c = cv.px[y][x]
        if c is not None and c[:3] in troca:
            cv.px[y][x] = troca[c[:3]]
    return cv
