"""Imagens gravadas: a tira do jogo (PNG 1:1) e as previas em tools/arte/saida/."""
import os
from itertools import product

from PIL import Image
from revisao_32_jacare_partes.medidas import B, BLOCOS, ESTAGIOS, H, QUADROS, VAO_PRESO, W

FUNDO_PREVIA = (58, 68, 102, 255)
VAZIO_PREVIA = (70, 82, 120, 255)
LINHAS_NA_PREVIA = (0, 4)        # sem marcas e com todas as marcas
# cena do preso: 150x50 com a superficie da agua na linha 30
CENA_W, CENA_H, SUPERFICIE = 150, 50, 30
CENA_JX = 10                     # canto do quadro do jacare na cena
AGUA_VEU = (24, 78, 110, 255)
PE_DO_PATO = (255, 0, 255, 255)
LINHAS_DO_TRONCO = (0, 3, 2)     # linhas da tira tronco_boiando.png: ponta, meio, ponta


def png_da_tira(linhas, path):
    img = Image.new("RGBA", (W * QUADROS, H * ESTAGIOS), (0, 0, 0, 0))
    px = img.load()
    for d, linha in enumerate(linhas):
        for q, cv in enumerate(linha):
            _cola_quadro(px, cv, q * W, d * H)
    img.save(path)


def _cola_quadro(px, cv, ox, oy):
    for y, x in product(range(H), range(W)):
        c = cv.px[y][x]
        if c is not None:
            px[ox + x, oy + y] = tuple(c[:3]) + (255,)


def previa(linhas, path, escala=3):
    img = Image.new("RGBA", (16 * (W + 2), len(BLOCOS) * (H + 2) * 2), FUNDO_PREVIA)
    for (k, d), b, i in product(enumerate(LINHAS_NA_PREVIA), range(len(BLOCOS)), range(16)):
        cv = linhas[d][b * 16 + i]
        ox, oy = i * (W + 2), (k * len(BLOCOS) + b) * (H + 2)
        for y, x in product(range(H), range(W)):
            c = cv.px[y][x]
            img.putpixel((ox + x, oy + y), tuple(c[:3]) + (255,) if c else VAZIO_PREVIA)
    img = img.resize((img.width * escala, img.height * escala), Image.NEAREST)
    img.save(path)


def _tronco_png(caminho_tronco):
    return Image.open(caminho_tronco).convert("RGBA") if os.path.exists(caminho_tronco) else None


def previa_preso(linhas, path, caminho_tronco):
    """O preso no jogo: tronco de 3 blocos afundado 3 px (mordido), jacare com a barriga 8 px
    abaixo da origem do tronco e a ponta do focinho 14 px por cima da ponta esquerda do tronco;
    agua cobrindo (veu) o que esta abaixo da superficie. Como em jacare_chefe.gd (_frente), so
    as linhas da cabeca entre o topo do tronco (a linha do pe do pato) e a agua vao na frente do
    tronco (os dentes sobre a madeira); a maxila e os olhos ficam atras (e atras do pato). A
    silhueta magenta e o pe do pato parado na ponta do tronco: nada da cabeca passa na frente."""
    tr = _tronco_png(caminho_tronco)
    quadros = [_cena_do_preso(linhas[0][48 + i], i, tr) for i in range(16)]
    tira_img = Image.new("RGBA", (CENA_W * 4, CENA_H * 4), (0, 0, 0, 255))
    for i in range(16):
        tira_img.paste(quadros[i], ((i % 4) * CENA_W, (i // 4) * CENA_H))
    tira_img = tira_img.resize((tira_img.width * 3, tira_img.height * 3), Image.NEAREST)
    tira_img.save(path)


def _cena_do_preso(cv, i, tr):
    img = Image.new("RGBA", (CENA_W, CENA_H), (40, 60, 80, 255))
    tx = CENA_JX + VAO_PRESO
    ty = SUPERFICIE + 3  # origem do tronco mordido (afundado 3 px)
    jy = ty + 8 - B
    _cola_jacare(img, cv, jy, range(W), lambda y: True)   # corpo atras de tudo
    # agua (veu quadriculado) abaixo da superficie: cobre o corpo submerso (Entidades)
    for y, x in product(range(SUPERFICIE, CENA_H), range(CENA_W)):
        if (x + y) % 2 == 0:
            img.putpixel((x, y), AGUA_VEU)
    # o tronco fica na frente da agua (-475 contra -480)
    if tr is not None:
        for k, lin in enumerate(LINHAS_DO_TRONCO):
            q = (i + k * 5) % 16
            peca = tr.crop((q * 16, lin * 16, q * 16 + 16, lin * 16 + 16))
            img.alpha_composite(peca, (tx + k * 16, ty - 10))
    # dentes na frente do tronco: so entre o topo do tronco (ty - 6) e a agua
    _cola_jacare(img, cv, jy, range(56, W), lambda y: ty - 6 <= jy + y < SUPERFICIE)
    _pe_do_pato(img, tx + 4, ty)
    return img


def _cola_jacare(img, cv, jy, colunas, linha_vale):
    for y, x in product(range(H), colunas):
        c = cv.px[y][x]
        if c is not None and linha_vale(y):
            img.putpixel((CENA_JX + x, jy + y), tuple(c[:3]) + (255,))


def _pe_do_pato(img, px0, ty):
    """Pe do pato parado na ponta do tronco (Jogador -500: atras do tronco e do _frente, na
    frente do resto da cabeca): so o contorno da mascara de 15x15, acima de ty - 6."""
    for k in range(15):
        for (xx, yy) in ((px0 + k, ty - 21), (px0 + k, ty - 7), (px0, ty - 21 + k), (px0 + 14, ty - 21 + k)):
            img.putpixel((xx, yy), PE_DO_PATO)
