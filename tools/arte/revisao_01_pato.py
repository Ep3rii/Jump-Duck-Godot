"""Revisao de arte, lote 1: o pato (16x16, 16 desenhos DISTINTOS por animacao, laco suave).

Todas as tiras saem de um so boneco parametrico desenhado direto na grade de 16 (1 px do arquivo
= 1 px do jogo), com as mesmas pecas do pato aprovado (tools/arte/pato16.py):
  - corpo e cabeca brancos (#ffffff) com sombra #c0cbdc no pescoco e na barriga;
  - contorno externo de 1 px #262b44 (pixelkit.CONTORNO_HEROI), 4 vizinhos, em TODAS as tiras
    (dano e morte inclusive: o flash e o cinza ficam so no miolo);
  - olho de 1 px #181425 cercado de branco; bico 3x2 laranja (#feae34 em cima, #f77622 embaixo)
    com contorno #be4a2f; perna/pe da frente #feae34 e de tras #f77622;
  - luz de cima/esquerda (sombras embaixo e a direita).
Cada quadro e um dicionario de pose (deslocamento do corpo, achatamento, cabeca, asa, pernas,
cauda, olho, bico e enfeites). As sequencias combinam ciclos de periodos diferentes (pernas,
asa, cauda, respiracao, piscada) para que os 16 quadros sejam desenhos realmente diferentes.

Uso: python tools/arte/revisao_01_pato.py [--salvar]
  previa: tools/arte/saida/revisao_01.png (+ revisao_01_<tira>.gif)
  --salvar grava os PNG 1:1 (256x16) em assets/sprites/arte/ (so as tiras deste lote).
As partes ficam em tools/arte/revisao_01_pato_partes/ (cores, asas, boneco, rosto, animacoes por
grupo, catalogo, conferencia, previa); aqui so a entrada e a ordem de gravacao."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_01_pato_partes.catalogo import PECAS  # noqa: E402
from revisao_01_pato_partes.conferencia import tira_conferida  # noqa: E402
from revisao_01_pato_partes.previa import salva_folha, salva_gif  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")


def main():
    os.makedirs(OUT, exist_ok=True)
    tiras = []
    ok = True
    for nome, fn, fps in PECAS:
        im, aprovada = tira_conferida(nome, fn)
        ok = ok and aprovada
        tiras.append((nome, im))
        salva_gif(os.path.join(OUT, "revisao_01_%s.gif" % nome), nome, im, fps)
    salva_folha(tiras, os.path.join(OUT, "revisao_01.png"))
    print("previa: tools/arte/saida/revisao_01.png" + ("" if ok else "  (ha tiras a rever)"))
    if "--salvar" in sys.argv:
        for nome, im in tiras:
            im.save(os.path.join(ARTE, nome + ".png"))
        print("salvo: %d tiras em assets/sprites/arte/" % len(tiras))


if __name__ == "__main__":
    main()
