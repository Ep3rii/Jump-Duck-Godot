"""Lustre do Salao dos Lustres (fase 5): aro de ferro com velas e o elo da corrente.

lustre():      16 quadros de 48x24; o topo do aro (linha TOPO_ARO) e o chao em que o pato pisa
               (scripts/objetos/lustre.gd). As velas tremulam e um brilho corre pelo aro.
lustre_elo():  2 desenhos de 4x4 (elo de frente e de lado) que o jogo repete ao longo da corrente."""
from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

LARGURA, ALTURA, TOPO_ARO = 48, 24, 8
CONTORNO = "181425"
FERRO_ESCURO, FERRO, FERRO_CLARO, FERRO_BRILHO = "262b44", "3a4466", "5a6988", "8b9bb4"
OURO, OURO_ESCURO = "feae34", "f77622"
CERA, CERA_SOMBRA = "ead4aa", "e4a672"
CHAMA_FORA, CHAMA, CHAMA_MIOLO = "f77622", "feae34", "fee761"
VELAS = (5, 24, 42)
# chama de cada quadro: (altura 2..4, inclinacao -1..1) por vela; tabela fixa, sem sorteio
CHAMAS = [(4, 0), (3, 1), (4, 1), (3, 0), (2, -1), (3, -1), (4, -1), (4, 0),
          (3, 0), (2, 1), (3, 1), (4, 0), (3, -1), (2, 0), (3, 0), (4, 1)]


def _aro(img):
    bloco(img, 1, TOPO_ARO + 1, LARGURA - 2, TOPO_ARO + 1, FERRO_CLARO)
    bloco(img, 1, TOPO_ARO + 2, LARGURA - 2, TOPO_ARO + 2, FERRO)
    for x in range(3, LARGURA - 3, 6):
        ponto(img, x, TOPO_ARO + 2, OURO)


def _bracos(img):
    """Bracos curvos do aro ate o pingente do meio e duas gotas de cristal."""
    meio = LARGURA // 2
    for i in range(8):
        y = TOPO_ARO + 3 + i
        ponto(img, 4 + i * 2, y, FERRO)
        ponto(img, 5 + i * 2, y, FERRO_ESCURO)
        ponto(img, LARGURA - 5 - i * 2, y, FERRO)
        ponto(img, LARGURA - 6 - i * 2, y, FERRO_ESCURO)
    bloco(img, meio - 1, TOPO_ARO + 3, meio, TOPO_ARO + 11, FERRO)
    bloco(img, meio - 2, TOPO_ARO + 11, meio + 1, TOPO_ARO + 12, OURO_ESCURO)
    bloco(img, meio - 1, TOPO_ARO + 13, meio, ALTURA - 3, OURO)
    for x in (12, LARGURA - 13):
        bloco(img, x, TOPO_ARO + 3, x, TOPO_ARO + 5, FERRO_BRILHO)


def _vela(img, x, quadro, deslocado):
    altura, inclina = CHAMAS[(quadro + deslocado) % len(CHAMAS)]
    bloco(img, x - 1, TOPO_ARO - 4, x + 1, TOPO_ARO - 1, CERA)
    bloco(img, x + 1, TOPO_ARO - 4, x + 1, TOPO_ARO - 1, CERA_SOMBRA)
    base = TOPO_ARO - 5
    for i in range(altura):
        cx = x + (inclina if i >= altura - 2 else 0)
        ponto(img, cx, base - i, CHAMA_MIOLO if i == 0 else CHAMA)
        if i < altura - 1:
            ponto(img, cx - 1, base - i, CHAMA_FORA)
            ponto(img, cx + 1, base - i, CHAMA_FORA)


def _quadro(quadro):
    img = folha(LARGURA, ALTURA)
    _aro(img)
    _bracos(img)
    for i, x in enumerate(VELAS):
        bloco(img, x - 1, TOPO_ARO - 4, x + 1, TOPO_ARO - 1, CERA)
    contorna(img, CONTORNO)
    # brilho que corre pelo aro (um pixel claro por quadro, ida e volta)
    passo = quadro if quadro < 8 else 15 - quadro
    ponto(img, 3 + passo * 6, TOPO_ARO + 1, FERRO_BRILHO)
    for i, x in enumerate(VELAS):
        _vela(img, x, quadro, i * 5)
    return img


def lustre():
    return tira([_quadro(q) for q in range(16)])


def lustre_elo():
    img = folha(8, 4)
    bloco(img, 0, 0, 3, 3, CONTORNO)
    bloco(img, 1, 1, 2, 2, FERRO_CLARO)
    ponto(img, 1, 1, FERRO_BRILHO)
    bloco(img, 5, 0, 6, 3, CONTORNO)
    bloco(img, 5, 1, 5, 2, FERRO_CLARO)
    return img
