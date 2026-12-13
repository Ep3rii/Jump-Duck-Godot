"""Revisao de arte, lote 37: o portao do topo vira a PORTA DO TERRACO (fim da fase 9 = fase8.tscn e
comeco da fase 10 = fase_final.tscn). Substitui as pecas dos lotes 30 e 35 com as MESMAS medidas,
quadros, origem e significados, entao scripts/objetos/portao_topo.gd e os modulos dele nao mudam.

A porta: madeira reforcada saindo para o terraco a ceu aberto no alto da torre, no MESMO vao de
pedra em arco (moldura do lote 30). Duas folhas de tabuas verticais com dobradicas compridas de
ferro, postigo gradeado no alto, placa da fechadura com aro de latao e o ferrolho; a LUZ DO
POENTE (hora 4) vaza pelas frestas entre as tabuas, pelo meio e por baixo da porta. Aberta, as
folhas giram para fora e mostram o terraco: ceu em faixas (roxo ao ouro), nuvens, o sol baixo
atras das ameias do parapeito e o piso de pedra com o reflexo do sol.

Pecas (1 px do arquivo = 1 px do jogo, so Endesga 32, alfa 0/255, contorno 181425 da pedra):
  portao_topo.png             768x64  16 quadros de 48x64 (fundo, atras do pato):
                                0-3  fechada, esperando a chave: uma faixa de luz desce pelas
                                     frestas e um brilho gira no aro da fechadura (laco de 4);
                                4-7  destrancando: 4 a chave de prata na fechadura, 5 a chave gira
                                     (estalo), 6 o ferrolho corre 7 px, 7 o ferrolho some na parede
                                     e as frestas acendem inteiras;
                                8    fechada e destrancada (a fase 10 para aqui depois de fechar);
                                9-15 abrindo: as folhas giram para fora e mostram o terraco.
                              Origem no jogo: o meio da soleira (pixel (24, 64) do quadro).
  portao_topo_frente.png      768x64  frente do LADO DIREITO (cobre o pato): copia exata do fundo
                              na ombreira direita, na folha direita e num pontilhado do terraco.
  portao_topo_frente_esq.png  768x64  o mesmo do LADO ESQUERDO.
  portao_topo_muro.png        16x64   muro de pedra que continua a ombreira (estatico).

Uso: python tools/arte/revisao_37_porta_terraco.py [--salvar]
  sem argumento: previa ampliada em tools/arte/saida/revisao_37.png (+ GIF revisao_37_porta.gif)
  --salvar: grava os 4 PNGs 1:1 (so se a paleta, os 16 quadros distintos e a copia da frente
  passarem).
As partes ficam em tools/arte/revisao_37_porta_terraco_partes/ (cores, tabuas, ferragens, estados,
terraco, quadros, frente, previa); aqui so a entrada e a ordem de gravacao.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_30_portao_partes.conferencia import checa_paleta, distintos, tira  # noqa: E402
from revisao_30_portao_partes.medidas import N  # noqa: E402
from revisao_37_porta_terraco_partes.frente import confere_copia, frente, muro  # noqa: E402
from revisao_37_porta_terraco_partes.previa import previa  # noqa: E402
from revisao_37_porta_terraco_partes.quadros import quadro  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")


def _confere_tira(nome, quadros, fundos):
    im = tira(quadros)
    n, idx = distintos(quadros)
    ok = checa_paleta(im) and n == N and confere_copia(quadros, fundos)
    print("%-24s %dx%d  %d distintos %s%s" % (nome, im.width, im.height, n, idx,
                                               "" if ok else "  !! reprovada"))
    return ok


def main():
    os.makedirs(OUT, exist_ok=True)
    fundos = [quadro(f) for f in range(N)]
    fr_dir = [frente(fundos[f], f, True) for f in range(N)]
    fr_esq = [frente(fundos[f], f, False) for f in range(N)]
    parede = muro()
    ok = _confere_tira("portao_topo", fundos, fundos)
    ok = _confere_tira("portao_topo_frente", fr_dir, fundos) and ok
    ok = _confere_tira("portao_topo_frente_esq", fr_esq, fundos) and ok
    ok = checa_paleta(parede) and ok
    previa((fundos, fr_dir, fr_esq, parede, ARTE), OUT)
    print("previa: tools/arte/saida/revisao_37.png (+ revisao_37_porta.gif)")
    if "--salvar" not in sys.argv:
        return
    if not ok:
        print("NAO gravei: corrija os avisos acima")
        return
    for nome, im in (("portao_topo", tira(fundos)), ("portao_topo_frente", tira(fr_dir)),
                     ("portao_topo_frente_esq", tira(fr_esq)), ("portao_topo_muro", parede)):
        dest = os.path.join(ARTE, nome + ".png")
        im.save(dest)
        print("gravado", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    main()
