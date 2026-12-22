"""Revisao de arte, lote 54: O JACARE GIGANTE alongado (fase 4, fase3.tscn).

  estacada.png   3 estados (inteira, rachada, quase caindo) x 2 linhas (ponta, meio) de 16x16 (estacada.gd)
  sono.png       16 quadros de 16x16: os "z" subindo de quem dorme (jacare_dormindo.gd)

Uso: python tools/arte/revisao_54_caca.py [--salvar]   (sem argumento: so a previa em saida/)"""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import bloco, cor, folha, ponto, tira  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
CONTORNO, ESCURO, MADEIRA, CLARO = "3e2731", "733e39", "b86f50", "e4a672"
CORDA, CORDA_ESCURA = "ead4aa", "c28569"
MUSGO = "3e8948"
T, QUADROS = 16, 16
Z_NASCE, Z_SOME = 4, 4  # quadros que cada "z" do sono leva para se escrever e para se apagar
# rachaduras de cada estado: (x, y) dentro do bloco
RACHADURAS = [(), ((3, 5), (4, 6), (4, 7), (11, 9), (12, 10), (11, 11)),
              ((3, 3), (4, 4), (3, 5), (4, 6), (5, 7), (4, 8), (10, 6), (11, 7), (12, 8), (11, 9), (10, 10), (4, 11),
               (3, 12), (12, 12), (11, 13))]


def _estaca(img, x, y0, y1, ponta):
    bloco(img, x, y0, x + 6, y1, CONTORNO)
    bloco(img, x + 1, y0, x + 5, y1, MADEIRA)
    bloco(img, x + 1, y0, x + 1, y1, CLARO)
    bloco(img, x + 5, y0, x + 5, y1, ESCURO)
    if not ponta:
        return
    for i in range(3):  # ponta apontada a machado
        for dx, y in itertools.product((i, 6 - i), range(y0, y0 + 3 - i)):
            img.putpixel((x + dx, y), (0, 0, 0, 0))
        ponto(img, x + i, y0 + 3 - i, CONTORNO)
        ponto(img, x + 6 - i, y0 + 3 - i, CONTORNO)
    ponto(img, x + 3, y0, CONTORNO)


def _bloco_da_estacada(estado, ponta):
    img = folha(T, T)
    for x, recuo in ((0, 0), (8, 2)):
        _estaca(img, x, recuo if ponta else 0, T - 1, ponta)
    if not ponta:
        bloco(img, 0, 6, T - 1, 8, CORDA)
        bloco(img, 0, 8, T - 1, 8, CORDA_ESCURA)
        ponto(img, 2, 13, MUSGO)
        ponto(img, 13, 3, MUSGO)
    for x, y in RACHADURAS[estado]:
        if img.getpixel((x, y))[3]:
            ponto(img, x, y, CONTORNO)
    return img


def estacada():
    img = folha(3 * T, 2 * T)
    for estado in range(3):
        img.paste(_bloco_da_estacada(estado, True), (estado * T, 0))
        img.paste(_bloco_da_estacada(estado, False), (estado * T, T))
    return img


def _letra_z(img, x, y, lado, passo):
    """Um "z" que se escreve ao nascer (de baixo para cima) e se apaga ao sumir (tambem)."""
    traco = [(x + i, y + lado - 1, "ffffff") for i in range(lado)]
    traco += [(x + i, y + lado - 1 - i, "c0cbdc") for i in range(1, lado - 1)]
    traco += [(x + i, y, "ffffff") for i in range(lado)]
    escritos = len(traco) * (passo + 1) // Z_NASCE
    apagados = len(traco) * (passo - QUADROS + Z_SOME) // Z_SOME
    for px, py, tinta in traco[max(0, apagados):escritos]:
        ponto(img, px, py, tinta)


def sono():
    quadros = []
    for q in range(QUADROS):
        img = folha(T, T)
        for desvio, lado in ((0, 3), (8, 4)):  # meio laco um do outro no mesmo caminho: nunca se tocam
            passo = (q + desvio) % QUADROS
            _letra_z(img, 1 + passo // 2, 15 - lado - passo * 2 // 3, lado, passo)
        quadros.append(img)
    return tira(quadros)


def main():
    imagens = {"estacada": estacada(), "sono": sono()}
    previa = folha(256, 60)
    previa.paste(cor("193c3e"), (0, 0, previa.width, previa.height))
    previa.alpha_composite(imagens["estacada"], (0, 0))
    previa.alpha_composite(imagens["sono"], (0, 40))
    previa.resize((1024, 240), 0).save(os.path.join(HERE, "saida", "revisao_54_caca.png"))
    if "--salvar" not in sys.argv:
        return
    for nome, imagem in imagens.items():
        imagem.save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
