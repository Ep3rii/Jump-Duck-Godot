"""Fase 6 do jogo (A SALA DO TRONO, scenes/fase5.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21: pelo menos 5 minutos na primeira jogada sem contar o duelo, sem aguia
nem texto que entregue a solucao. Alongada no mesmo dia (todas
as fases tem de durar 5 minutos). Quatro trechos antes do duelo de sempre:
  1. banquete    tres andares: o salao das mesas, o mezanino de volta e a galeria;
  2. adega       desce tres andares e sobe pelo outro lado com os barris rolando (1 coracao, empurrando
                 e derrubando, decisao do dono; o aviso toca antes); so eles quebram os muros frageis;
  3. claustro    patio a ceu aberto com garoa fina (decisao do dono): tres tanques com comportas, a fonte
                 que so se cruza mergulhando e o Rei, que passa voando e provoca;
  4. antessala   a porta trancada e a chave no fundo da galeria de retratos; depois a arena e o duelo.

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
from trono_longo_partes.adega import monta_adega, objetos_da_adega  # noqa: E402
from trono_longo_partes.banquete import monta_banquete, objetos_do_banquete  # noqa: E402
from trono_longo_partes.claustro import monta_claustro, objetos_do_claustro  # noqa: E402
from trono_longo_partes.enfeites import enfeita  # noqa: E402
from trono_longo_partes.medidas import ARENA, CLAUSTRO, COLUNAS, ENTRADA, LINHAS, NOBRE  # noqa: E402
from trono_longo_partes.sala import monta_sala, objetos_da_sala  # noqa: E402

TEMA_TRONO, TEMA_TOPO = 6, 10  # TemasFundo.Tema: a sala por dentro e o ceu do claustro


def trono_longo():
    f = Fase("fase5", COLUNAS, LINHAS, tema=TEMA_TRONO)
    f.fundo_extra = {"ceu_aberto": V2((px(CLAUSTRO[0]), px(CLAUSTRO[1] + 1))), "tema_do_ceu": TEMA_TOPO,
                     "chao_do_patio": float(px(NOBRE))}
    f.mapa.moldura()
    for monta in (monta_banquete, monta_adega, monta_claustro, monta_sala):
        monta(f)
    f.abertura(0, ENTRADA)
    f.abertura(COLUNAS - 1, NOBRE - 3)
    for poe_objetos in (objetos_do_banquete, objetos_da_adega, objetos_do_claustro, objetos_da_sala):
        poe_objetos(f)
    # nada de tocha na arena nem no claustro (sem parede atras)
    tochas_auto(f, evita=[(px(CLAUSTRO[0]), 0, px(CLAUSTRO[1] + 1), px(LINHAS)),
                          (px(ARENA[0]), 0, px(ARENA[1] + 1), px(NOBRE))])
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
