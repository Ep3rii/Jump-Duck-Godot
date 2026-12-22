"""Fase 8 do jogo (VENTO FORTE, scenes/fase7.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21: o vento vira o caminho. De baixo para cima, quatro trechos:
  1. torre das janelas  a alavanca fecha umas venezianas e abre outras: o pato escolhe onde sopra;
  2. muralha            do lado de fora, o vendaval empurra para tras: corre-se de ameia em ameia;
  3. vao dos cestos     os cestos do cabo so andam na rajada, e o pato troca de um para o outro;
  4. chamine            dois tubos de vento que se alternam, com pedras soltas nos patamares.
Decisoes do dono: quem cai da muralha ou dos cestos perde 1 coracao num telhado e volta por uma escada
curta; do lado de fora e noite, com nuvens e lua.

Idempotente. Uso: python tools/fases/vento_longo.py            grava scenes/fase7.tscn
                  python tools/fases/vento_longo.py --previa   so mostra o mapa ascii e confere
As partes ficam em tools/fases/vento_longo_partes/; a montagem da torre em gerar_partes/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_partes.fase import Fase  # noqa: E402
from gerar_partes.gravacao import erros_da_fase, gravar  # noqa: E402
from gerar_partes.previa_ascii import ascii  # noqa: E402
from gerar_partes.tiles import meio, px  # noqa: E402
from gerar_partes.tochas import tochas_auto  # noqa: E402
from gerar_partes.valores_godot import PSA, V2  # noqa: E402
from vento_longo_partes.cestos import monta_cestos  # noqa: E402
from vento_longo_partes.chamine import monta_chamine, poe_paredes  # noqa: E402
from vento_longo_partes.enfeites import enfeita, lado_de_fora  # noqa: E402
from vento_longo_partes.janelas import monta_janelas  # noqa: E402
from vento_longo_partes.medidas import BASE, CEU, COLUNAS, LINHAS, pisos  # noqa: E402
from vento_longo_partes.muralha import monta_muralha  # noqa: E402

TEMA_VENTO, TEMA_NOITE = 8, 11  # TemasFundo.Tema: a torre por dentro e o ceu la fora


def vento_longo():
    f = Fase("fase7", COLUNAS, LINHAS, tema=TEMA_VENTO)
    f.fundo_extra = {"andares_abertos": V2((px(CEU[0]), px(CEU[1]))), "tema_do_ceu": TEMA_NOITE}
    f.mapa.moldura()
    poe_paredes(f)
    pisos(f)
    monta_janelas(f)
    monta_muralha(f)
    monta_cestos(f)
    monta_chamine(f)
    # a coruja so conta uma historia: bicho nenhum ensina comando (regra do dono)
    f.add("animal", meio(15), px(BASE), nome="Coruja", bicho="coruja",
          falas=PSA(["UH-UH... AQUI O VENTO|NUNCA DORME.", "DIZEM QUE É O REI|SUSPIRANDO LÁ NO ALTO."]))
    tochas_auto(f, dist_min=160.0, evita=f.sem_enfeite + [lado_de_fora()])
    enfeita(f)
    return f


def principal(grava):
    f = vento_longo()
    print(ascii(f))
    erros = erros_da_fase(f)
    if erros:
        sys.exit("ERRO, nada gravado:\n  " + "\n  ".join(erros))
    if grava:
        gravar(f)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
