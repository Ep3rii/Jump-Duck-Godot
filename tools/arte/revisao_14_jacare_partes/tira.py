"""Os 3 blocos novos por linha de dano, a leitura dos quadros antigos do PNG gravado e a
gravacao da tira de 144 quadros."""
from itertools import product

from PIL import Image
from chefes_partes.jacare_cores import JG_ESTAGIOS
from pixelkit.canvas import Canvas
from revisao_05_chefes_partes.cores import JH, JW
from revisao_14_jacare_partes.dano import dano_quadro
from revisao_14_jacare_partes.desmaio import desmaiado_quadro, desmaio_quadro
from revisao_14_jacare_partes.medidas import QUADROS, QUADROS_ANTES

TRONCO_COLUNAS = range(22, 51)  # o dorso do desmaiado onde o pato pisa
TRONCO_LINHAS = range(16, 28)


def blocos_novos(dano):
    return ([dano_quadro(i, dano) for i in range(16)]
            + [desmaio_quadro(i, dano) for i in range(16)]
            + [desmaiado_quadro(i, dano) for i in range(16)])


def canvas_de(im, x0, y0):
    cv = Canvas(JW, JH)
    p = im.load()
    for y, x in product(range(JH), range(JW)):
        c = p[x0 + x, y0 + y]
        if c[3]:
            cv.px[y][x] = (c[0], c[1], c[2], 255)
    return cv


def tronco(cv):
    return tuple(tuple(cv.px[y][x] for x in TRONCO_COLUNAS) for y in TRONCO_LINHAS)


def _pinta(pix, cv, x0, y0):
    for y, x in product(range(JH), range(JW)):
        c = cv.px[y][x]
        if c is not None:
            pix[x0 + x, y0 + y] = (c[0], c[1], c[2], 255)


def grava(antigo, novos, caminho):
    """Os quadros 0..95 copiados do PNG antigo e os 48 novos depois deles, em cada linha."""
    im = Image.new("RGBA", (JW * QUADROS, JH * JG_ESTAGIOS), (0, 0, 0, 0))
    im.paste(antigo.crop((0, 0, JW * QUADROS_ANTES, antigo.height)), (0, 0))
    pix = im.load()
    for li in range(JG_ESTAGIOS):
        for qi, cv in enumerate(novos[li]):
            _pinta(pix, cv, (QUADROS_ANTES + qi) * JW, li * JH)
    im.save(caminho)
