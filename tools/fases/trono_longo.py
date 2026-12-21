"""Fase 6 do jogo (A SALA DO TRONO, scenes/fase5.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21: pelo menos 5 minutos na primeira jogada sem contar o duelo, sem aguia
nem texto que entregue a solucao. Quatro trechos antes do duelo de sempre:
  1. banquete    mesas compridas (pulo duplo para subir), lajes soltas sobre os fossos;
  2. adega       desce ao andar de baixo e sobe em degraus enquanto os barris rolam (1 coracao,
                 empurrando e derrubando, decisao do dono; o aviso toca antes); um barril quebra a
                 parede fragil da prateleira e mostra a pena;
  3. claustro    patio a ceu aberto com garoa fina (decisao do dono): a fonte so se atravessa
                 mergulhando por baixo do pedestal; o Rei passa voando e provoca;
  4. antessala   galeria de retratos, ultimo checkpoint e a ultima vida; depois a arena e o duelo.

Idempotente. Uso: python tools/fases/trono_longo.py            grava scenes/fase5.tscn
                  python tools/fases/trono_longo.py --previa   so mostra o mapa ascii e confere
As partes ficam em tools/fases/trono_longo_partes/; a montagem da torre em gerar_partes/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_partes.fase import Fase  # noqa: E402
from gerar_partes.gravacao import erros_da_fase, gravar  # noqa: E402
from gerar_partes.previa_ascii import ascii  # noqa: E402
from gerar_partes.tiles import px  # noqa: E402
from gerar_partes.tochas import tochas_auto  # noqa: E402
from gerar_partes.valores_godot import V2  # noqa: E402
from trono_longo_partes.enfeites import enfeita  # noqa: E402
from trono_longo_partes.medidas import ARENA, CLAUSTRO, COLUNAS, F, LINHAS  # noqa: E402
from trono_longo_partes.objetos import monta_objetos  # noqa: E402
from trono_longo_partes.terreno import monta_terreno  # noqa: E402

TEMA_TRONO, TEMA_TOPO = 6, 10  # TemasFundo.Tema: a sala por dentro e o ceu do claustro


def trono_longo():
    f = Fase("fase5", COLUNAS, LINHAS, tema=TEMA_TRONO)
    f.fundo_extra = {"ceu_aberto": V2((px(CLAUSTRO[0]), px(CLAUSTRO[1] + 1))), "tema_do_ceu": TEMA_TOPO}
    monta_terreno(f)
    monta_objetos(f)
    # nada de tocha na arena nem no claustro (sem parede atras)
    tochas_auto(f, evita=[(px(CLAUSTRO[0]), 0, px(CLAUSTRO[1] + 1), px(F + 6)),
                          (px(ARENA[0]), 0, px(ARENA[1] + 1), px(F))])
    enfeita(f)
    return f


def principal(grava):
    f = trono_longo()
    print(ascii(f))
    erros = erros_da_fase(f)
    if erros:
        sys.exit("ERRO, nada gravado:\n  " + "\n  ".join(erros))
    if grava:
        gravar(f)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
