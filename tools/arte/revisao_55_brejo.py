"""Revisao de arte, lote 55: O BREJO alongado (fase 3, fase2.tscn).

  coluna_bolhas.png  16 quadros de 16x16: bolhas subindo, emenda na vertical (coluna_de_bolhas.gd)
  canoa.png          16 quadros de 56x24: a remada; o fundo em que o pato pisa fica na linha 14 (canoa.gd)

Uso: python tools/arte/revisao_55_brejo.py [--salvar]   (sem argumento: so a previa em saida/)"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import bloco, contorna, cor, folha, ponto, tira  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
CONTORNO, ESCURO, MADEIRA, CLARO, BRILHO = "3e2731", "733e39", "b86f50", "c28569", "e4a672"
AGUA, AGUA_CLARA, BRANCO = "0099db", "2ce8f5", "ffffff"
QUADROS = 16
# (x, y inicial, raio, passo por quadro): o passo e inteiro para a tira fechar em 16 quadros
BOLHAS = [(3, 2, 1, 1), (10, 9, 2, 1), (6, 12, 1, 2), (13, 4, 1, 2), (5, 6, 0, 1)]


def _bolha(img, x, y, raio):
    if raio == 0:
        ponto(img, x, y % 16, BRANCO)
        return
    for dx, dy in ((-raio, 0), (raio, 0), (0, -raio), (0, raio)):
        ponto(img, x + dx, (y + dy) % 16, AGUA_CLARA)
    if raio == 2:
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            ponto(img, x + dx, (y + dy) % 16, AGUA_CLARA)
    ponto(img, x - raio + 1, (y - raio + 1) % 16, BRANCO)


def coluna_bolhas():
    quadros = []
    for q in range(QUADROS):
        img = folha(16, 16)
        for x, y, raio, passo in BOLHAS:
            _bolha(img, x, y - q * passo, raio)
        quadros.append(img)
    return tira(quadros)


def _casco(img):
    for y, (x0, x1) in enumerate(((1, 54), (2, 53), (3, 52), (5, 50), (8, 47))):
        bloco(img, x0, 14 + y, x1, 14 + y, (BRILHO, CLARO, MADEIRA, MADEIRA, ESCURO)[y])
    for x0, x1 in ((0, 3), (52, 55)):  # proa e popa levantadas
        bloco(img, x0, 7, x1, 14, MADEIRA)
        bloco(img, x0, 7, x1, 7, BRILHO)


def _remo(img, quadro):
    """O remo entra na agua atras do pato e varre para tras."""
    angulo = math.sin(quadro * math.tau / QUADROS)
    fora = 2 if math.cos(quadro * math.tau / QUADROS) > 0 else 0
    for passo in range(16):
        x = 28 + round(angulo * (passo - 5))
        ponto(img, x, 6 + passo - fora, CLARO if passo % 4 else BRILHO)
    ponta = 28 + round(angulo * 11)
    bloco(img, ponta - 1, 19 - fora, ponta + 1, 22 - fora, MADEIRA)
    ponto(img, ponta - 1, 19 - fora, BRILHO)


def canoa():
    quadros = []
    for q in range(QUADROS):
        img = folha(56, 24)
        _remo(img, q)
        _casco(img)
        quadros.append(contorna(img, CONTORNO))
    return tira(quadros)


def main():
    imagens = {"coluna_bolhas": coluna_bolhas(), "canoa": canoa()}
    previa = folha(480, 48)
    previa.paste(cor("193c3e"), (0, 0, previa.width, previa.height))
    previa.alpha_composite(imagens["coluna_bolhas"], (0, 0))
    previa.alpha_composite(imagens["canoa"].crop((0, 0, 448, 24)), (0, 20))
    previa.resize((1440, 144), 0).save(os.path.join(HERE, "saida", "revisao_55_brejo.png"))
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
