"""Revisao de arte, lote 53: O CORREDOR DO REI alongado (fase 5, fase4.tscn).

  estante_deslizante.png  2 desenhos de 48x48: estante baixa sobre rodas (estante_deslizante.gd)
  trilho.png              16x4: o trilho dela, repetido
  alavanca.png            16 quadros de 16x24: 0 para um lado .. 15 para o outro (acionador_toque.gd)

Uso: python tools/arte/revisao_53_corredor.py [--salvar]   (sem argumento: so a previa em saida/)"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import bloco, contorna, cor, folha, ponto, tira  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
CONTORNO, ESCURO, MADEIRA, CLARO, BRILHO = "3e2731", "733e39", "b86f50", "c28569", "e4a672"
FERRO_ESCURO, FERRO, FERRO_CLARO = "3a4466", "5a6988", "8b9bb4"
LIVROS = ("a22633", "0099db", "3e8948", "f77622", "68386c", "ead4aa", "124e89", "e43b44")
# (largura, altura) dos livros de cada prateleira, na ordem
FILEIRAS = [((4, 10), (3, 8), (5, 11), (3, 9), (4, 11), (3, 7), (5, 10), (4, 9), (3, 11), (4, 8)),
            ((3, 9), (5, 11), (4, 8), (3, 11), (4, 10), (5, 9), (3, 8), (4, 11), (4, 9), (3, 10))]
QUADROS = 16


def _prateleira(img, base, fileira, desloca):
    x = 4
    for i, (largura, altura) in enumerate(fileira):
        if x + largura > 44:
            break
        tinta = LIVROS[(i + desloca) % len(LIVROS)]
        bloco(img, x, base - altura, x + largura - 1, base - 1, tinta)
        bloco(img, x + largura - 1, base - altura, x + largura - 1, base - 1, ESCURO)
        x += largura
    bloco(img, 3, base, 44, base + 1, MADEIRA)


def _estante(desenho):
    img = folha(48, 48)
    bloco(img, 0, 0, 47, 43, CONTORNO)
    bloco(img, 1, 1, 46, 42, MADEIRA)
    bloco(img, 1, 1, 46, 2, BRILHO)
    bloco(img, 3, 4, 44, 41, ESCURO)
    bloco(img, 1, 3, 1, 42, CLARO)
    _prateleira(img, 20, FILEIRAS[desenho], desenho * 3)
    _prateleira(img, 38, FILEIRAS[1 - desenho], 4 + desenho)
    for x in (6, 37):
        bloco(img, x, 43, x + 4, 47, CONTORNO)
        bloco(img, x + 1, 44, x + 3, 46, FERRO)
        ponto(img, x + 2, 45, FERRO_CLARO)
    return img


def trilho():
    img = folha(16, 4)
    bloco(img, 0, 0, 15, 0, FERRO_CLARO)
    bloco(img, 0, 1, 15, 1, FERRO)
    bloco(img, 0, 2, 15, 2, FERRO_ESCURO)
    for x in (3, 11):
        bloco(img, x, 1, x + 1, 3, CONTORNO)
    return img


def _alavanca(quadro):
    img = folha(16, 24)
    angulo = -math.pi / 2 + math.radians(-26 + 52 * quadro / (QUADROS - 1))
    for passo in range(12):
        x, y = 7.5 + math.cos(angulo) * passo, 19 + math.sin(angulo) * passo
        bloco(img, int(x), int(y), int(x) + 1, int(y) + 1, FERRO_CLARO if passo % 3 else FERRO)
    px, py = round(7.5 + math.cos(angulo) * 13), round(19 + math.sin(angulo) * 13)
    bloco(img, max(1, px - 1), py - 1, min(14, px + 2), py + 2, "e43b44")
    ponto(img, max(1, px), py - 1, "f6757a")
    bloco(img, 3, 19, 12, 22, FERRO_ESCURO)
    bloco(img, 3, 19, 12, 19, FERRO)
    return contorna(img, CONTORNO)


def main():
    imagens = {"estante_deslizante": tira([_estante(0), _estante(1)]), "trilho": trilho(),
               "alavanca": tira([_alavanca(q) for q in range(QUADROS)])}
    previa = folha(256, sum(i.height + 4 for i in imagens.values()))
    previa.paste(cor("3a4466"), (0, 0, previa.width, previa.height))
    y = 0
    for imagem in imagens.values():
        previa.alpha_composite(imagem, (0, y))
        y += imagem.height + 4
    previa.resize((previa.width * 4, previa.height * 4), 0).save(os.path.join(HERE, "saida", "revisao_53_corredor.png"))
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
