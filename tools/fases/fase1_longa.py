"""Fase 1 longa (A FAZENDA, scenes/tutorial.tscn): monta a fase inteira a partir deste script.

A fase ensina, em secoes curtas com um mini desafio cada (placa so na PRIMEIRA vez de cada
mecanica nova; pedido 2026-11-28d):
  movimento do pato  andar e pular o murinho, pulo duplo, olhar (CIMA/BAIXO), queda alta x
                     descer pelos degraus, laguinho raso (nadar e mergulhar), pisar na raposa,
                     subir os degraus de pulo duplo (sem escalada: pedido 2026-12-13);
  caixas             empurrar o feno ate o paredao, carregar a caixa por cima do murinho e
                     pousar, arremessar a caixa na raposa (no cercado), caixa para alcancar a
                     flor alta, empilhar duas caixas (arremessando uma em cima da outra);
  inimigos leves     raposas e uma aguia (com caixa por perto), depois do aprendizado.
Sem placa de pressao, porta nem chave (isso fica so na torre).

O comeco (colunas 0..75: moinho, murinho, pulo duplo, escada, penhasco com degraus, feno e
paredao) e copiado do Terreno que ja esta na cena, menos as celulas de TIRA_COPIA (murinho e
paredao do feno mais baixos para o pulo de 30 px); o resto e montado aqui.
Pulo do pato (spd_pulo -3.75): o simples sobe 1 bloco e o duplo 3 (60 px); revalidado com
tools/fases/revalida_fases.py tutorial. No fim fica o mesmo trecho final de antes, deslocado: placa de saida (Saida),
estrada da camada ChaoSeguinte (tools/fases/mescla_fim.py, chamado daqui com as colunas novas)
e o Parallax com tema_seguinte.

Idempotente: pode rodar de novo (so le as colunas 0..75 da cena atual).
Uso: python tools/fases/fase1_longa.py          grava scenes/tutorial.tscn e mostra o mapa
     python tools/fases/fase1_longa.py --previa  so mostra o mapa ascii e confere (nao grava)
As partes ficam em tools/fases/fase1_longa_partes/ (tabelas, terreno, cena, conferencia, mapa).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cena_util as cu  # noqa: E402
from fase1_longa_partes.cena import monta_cena  # noqa: E402
from fase1_longa_partes.conferencia import confere  # noqa: E402
from fase1_longa_partes.dados import ANIMAIS, COLS, DICAS, ESTRADA, FASE, FLORES, GUARDAS, ROWS, T  # noqa: E402
from fase1_longa_partes.mapa import mapa  # noqa: E402
from fase1_longa_partes.terreno import monta_terreno  # noqa: E402
from guardas_caixa import poe_guardas  # noqa: E402
from mescla_fim_partes.config import FASES as FASES_MESCLA  # noqa: E402
from mescla_fim_partes.mescla import mescla  # noqa: E402


def principal(gravar):
    antiga = cu.ler(FASE)
    _, _, antigo = cu.celulas(antiga)
    cells = monta_terreno(antigo)
    for c0 in range(0, COLS, 110):
        print("colunas %d..%d" % (c0, min(COLS, c0 + 110) - 1))
        print(mapa(cells, c0, min(COLS, c0 + 110) - 1))
    erros = confere(cells)
    for e in erros:
        print("ERRO:", e)
    print("flores: %d  placas: %d  animais: %d  sala: %dx%d" % (len(FLORES), len(DICAS), len(ANIMAIS),
                                                               COLS * T, ROWS * T))
    if not gravar:
        return
    if erros:
        sys.exit("nao gravei: corrija os erros acima")
    cu.gravar(FASE, poe_guardas(monta_cena(antiga, cells), GUARDAS))
    # estrada do fim (ChaoSeguinte) nas colunas novas, com o mesmo codigo de antes
    entrada, tema, seguinte, (tipo, _, _), aberturas = FASES_MESCLA[FASE]
    FASES_MESCLA[FASE] = (entrada, tema, seguinte, (tipo, ESTRADA[0], ESTRADA[1]), aberturas)
    mescla(FASE)
    print("gravado:", cu.caminho(FASE))


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
