"""Grade levadica (fase 5): 16 quadros de 16x48, 0 = fechada (pontas no chao) e 15 = erguida
(so as pontas aparecem no alto). scripts/objetos/porta.gd (estilo_grade) desenha por tile de 16 px
de largura, como a porta_abrir.png."""
from revisao_47_palafitas_partes.tinta import bloco, contorna, folha, ponto, tira

T, ALTURA = 16, 48
CONTORNO = "181425"
FERRO_ESCURO, FERRO, FERRO_CLARO = "262b44", "5a6988", "8b9bb4"
BARRAS = (2, 7, 12)  # x da barra de 2 px
TRAVESSAS = (6, 22, 38)


def _grade_inteira():
    """A grade fechada, com as pontas embaixo."""
    img = folha(T, ALTURA)
    for x in BARRAS:
        bloco(img, x, 0, x + 1, ALTURA - 4, FERRO)
        bloco(img, x, 0, x, ALTURA - 4, FERRO_CLARO)
        ponto(img, x, ALTURA - 3, FERRO)
        ponto(img, x + 1, ALTURA - 3, FERRO_ESCURO)
        ponto(img, x, ALTURA - 2, FERRO_CLARO)
    for y in TRAVESSAS:
        bloco(img, 1, y, T - 2, y + 1, FERRO)
        bloco(img, 1, y + 1, T - 2, y + 1, FERRO_ESCURO)
    contorna(img, CONTORNO)
    return img


def _quadro(inteira, quadro):
    """Sobe a grade 'quadro' passos (ate sobrar so 4 px das pontas no alto)."""
    sobe = round(quadro * (ALTURA - 4) / 15)
    img = folha(T, ALTURA)
    img.paste(inteira.crop((0, sobe, T, ALTURA)), (0, 0))
    return img


def grade_levadica():
    inteira = _grade_inteira()
    return tira([_quadro(inteira, q) for q in range(16)])
