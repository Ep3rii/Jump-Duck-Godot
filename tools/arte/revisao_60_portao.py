"""Revisao de arte, lote 60: o PORTAO DE FERRO do alto do poco (fase 9, fase8.tscn), visto de PERFIL (pedido do
dono de 2026-12-22): o pato anda de lado, entao a grade corta o caminho dele em vez de ficar de frente.

  portao_ferro.png          16 quadros de 48x64: a passagem, com a grade de fechada (0) a erguida (15)
  portao_ferro_torre.png    16 quadros de 56x96: a torre em cima, com a grade e os contrapesos nas janelas
  portao_ferro_cadeado.png  16 quadros de 48x64: cadeado com correntes, preso (0), aberto e caindo

Quem mostra no jogo e scenes/portao_de_ferro.tscn.
Uso: python tools/arte/revisao_60_portao.py [--salvar]   (sem argumento: so a previa em saida/)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from revisao_47_palafitas_partes.tinta import cor, folha, tira  # noqa: E402
from revisao_60_portao_partes.cadeado import quadro_do_cadeado  # noqa: E402
from revisao_60_portao_partes.grade import grade  # noqa: E402
from revisao_60_portao_partes.medidas import ALTURA, BEIRA, LARGURA, QUADROS, TORRE  # noqa: E402
from revisao_60_portao_partes.passagem import passagem  # noqa: E402
from revisao_60_portao_partes.torre import torre  # noqa: E402

ARTE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "arte")
MOMENTOS = ((0, 0), (0, 4), (0, 9), (0, 14), (4, None), (9, None), (15, None))  # quadro da grade e do cadeado


def _previa(passagens, torres, cadeados):
    passo = LARGURA + 8
    previa = folha(len(MOMENTOS) * passo, ALTURA)
    previa.paste(cor("181425"), (0, 0, previa.width, previa.height))
    for i, (q, tranca) in enumerate(MOMENTOS):
        previa.alpha_composite(torres[q], (i * passo, 0))
        previa.alpha_composite(passagens[q], (i * passo + BEIRA, TORRE))
        if tranca is not None:
            previa.alpha_composite(cadeados[tranca], (i * passo + BEIRA, TORRE))
    previa.resize((previa.width * 4, previa.height * 4), 0).save(os.path.join(HERE, "saida", "revisao_60_portao.png"))


def main():
    ferro = grade()
    pecas = {"portao_ferro": [passagem(ferro, q) for q in range(QUADROS)],
             "portao_ferro_torre": [torre(ferro, q) for q in range(QUADROS)],
             "portao_ferro_cadeado": [quadro_do_cadeado(q) for q in range(QUADROS)]}
    _previa(*pecas.values())
    if "--salvar" not in sys.argv:
        return
    for nome, quadros in pecas.items():
        tira(quadros).save(os.path.join(ARTE, nome + ".png"))
        print("gravado", nome)


if __name__ == "__main__":
    main()
