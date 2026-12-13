"""Os dois tilesets do lote: brejo (lama e musgo ralo) e grama umida (transicao fazenda -> brejo)."""
from revisao_19_brejo_tiles_partes.blocos import T, bloco, coluna_de_grama
from revisao_19_brejo_tiles_partes.cores import c, hx
from revisao_19_brejo_tiles_partes.mapas import MAPA_BREJO, MAPA_UMIDA
from revisao_19_brejo_tiles_partes.pintura import manchas, pinta, poca, raiz
from revisao_19_brejo_tiles_partes.recolore import recolore

# blocos com terra/lama por dentro (a ordem conta: as manchas de um bloco nao mexem nos outros,
# mas fica a mesma da versao aprovada)
BLOCOS_DE_TERRA = (12, 13, 14, 15, 20, 21, 22, 23, 26, 27, 28, 29, 30, 11, 24, 1, 2, 3, 4, 5, 6, 7,
                   8, 9, 10, 16, 17, 18, 19, 25, 31)
BLOCOS_COM_GOTA = (21, 22, 23, 20)
BLOCOS_COM_MUSGO_NO_TOPO = (4, 5, 6, 16, 17, 18, 19, 1, 2, 3, 25)
RAIZ_21 = [(1, 4), (2, 4), (3, 5), (4, 5), (5, 6), (6, 6), (7, 7), (8, 7), (9, 8),
           (10, 9), (11, 9), (12, 10), (13, 11)]
RAIZ_23 = [(14, 2), (13, 3), (12, 4), (11, 5), (10, 6), (9, 6), (8, 7), (7, 8), (6, 9),
           (5, 10), (4, 11), (10, 7), (11, 8), (11, 9), (12, 10)]
ULTIMO_BLOCO_UMIDO = 38


def brejo(src):
    im = recolore(src, MAPA_BREJO, rala=True, salt=5)
    # lama com grumos escuros e alguns brilhos de agua no interior e nos lados
    for i in BLOCOS_DE_TERRA:
        manchas(im, i, "733e39", "3e2731", 17, 11, largura=2)
        manchas(im, i, "733e39", "265c42", 53, 31)  # musgo miudo na lama
    for i in BLOCOS_COM_GOTA:
        manchas(im, i, "733e39", "5a6988", 211, 3)  # gotinha de agua presa na lama
    # musgo se espalhando na lama logo embaixo do topo
    for i in BLOCOS_COM_MUSGO_NO_TOPO:
        manchas(im, i, "733e39", "265c42", 5, 23, so_y=(5, 10))
    # variacoes
    poca(im, 17, 4, 11)
    raiz(im, 21, RAIZ_21)
    raiz(im, 23, RAIZ_23)
    pinta(im, 22, [(6, 6), (7, 6), (8, 7), (5, 7), (6, 7), (7, 7)], "265c42")
    pinta(im, 22, [(6, 5), (8, 6)], "3e8948")
    pinta(im, 22, [(4, 8), (5, 8), (6, 8), (7, 8), (8, 8), (9, 8)], "3e2731")
    return im


def umida(src):
    im = recolore(src, MAPA_UMIDA, rala=False, salt=7)
    px = im.load()
    # grama um tom mais escuro abaixo da primeira linha clara
    for i in range(1, ULTIMO_BLOCO_UMIDO):
        x0, y0 = bloco(i)
        for x in range(T):
            _escurece_grama_de_baixo(src, px, x0, y0, x)
    # manchas de umidade na terra
    for i in BLOCOS_DE_TERRA:
        manchas(im, i, "b86f50", "733e39", 13, 29)
    poca(im, 17, 4, 11)
    # cogumelo do 19: o vermelho virou marrom no mapa
    return im


def _escurece_grama_de_baixo(src, px, x0, y0, x):
    for k, y in enumerate(coluna_de_grama(src, x0, y0, x)):
        if k >= 2 and hx(px[x0 + x, y0 + y]) == "63c74d":
            px[x0 + x, y0 + y] = c("3e8948")
