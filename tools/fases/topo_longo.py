"""Fase 10 do jogo (O TOPO DA TORRE, scenes/fase_final.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-22: o pato solta as aves que o Rei prendeu, e o bando vira caminho.
  1. terraco     a caixa quebra o cadeado da gaiola; o primeiro bando faz a ponte, o segundo leva o pato;
  2. telhados    o Rei caca o pato: o mergulho fura as telhas podres e abre os sotaos;
  3. viveiro     tres trancas em qualquer ordem; a grade e o teto abrem e a revoada sai;
  4. revoada     dois bandos lado a lado levam o pato pelo ceu, e o Rei espanta o que ele marcar;
  5. arena       a luta final, igual a de antes.
Decisoes do dono: o mergulho tira 1 coracao (a sombra avisa 1 s antes) e as aves soltas aparecem na cena final.

Idempotente. Uso: python tools/fases/topo_longo.py            grava scenes/fase_final.tscn
                  python tools/fases/topo_longo.py --previa   so mostra o mapa ascii e confere
As partes ficam em tools/fases/topo_longo_partes/; a montagem da torre em gerar_partes/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_partes.fase import Fase  # noqa: E402
from gerar_partes.gravacao import erros_da_fase, gravar  # noqa: E402
from gerar_partes.previa_ascii import ascii  # noqa: E402
from topo_longo_partes.arena import monta_arena  # noqa: E402
from topo_longo_partes.enfeites import enfeita  # noqa: E402
from topo_longo_partes.medidas import COLUNAS, F, LINHAS, SOBE_O_FUNDO  # noqa: E402
from topo_longo_partes.revoada import monta_revoada  # noqa: E402
from topo_longo_partes.telhados import monta_telhados  # noqa: E402
from topo_longo_partes.terraco import monta_terraco  # noqa: E402
from topo_longo_partes.viveiro import monta_viveiro  # noqa: E402

TEMA_TOPO = 10  # TemasFundo.Tema


def topo_longo():
    f = Fase("fase_final", COLUNAS, LINHAS, tema=TEMA_TOPO)
    f.fundo_extra = {"sobe": SOBE_O_FUNDO}
    f.mapa.moldura()
    f.mapa.vazio(1, 0, COLUNAS - 2, 1)  # ceu aberto
    monta_terraco(f)
    f.abertura(0, F)
    monta_telhados(f)
    monta_viveiro(f, monta_revoada(f))
    monta_arena(f)
    enfeita(f)
    return f


def principal(grava):
    f = topo_longo()
    print(ascii(f))
    erros = erros_da_fase(f)
    if erros:
        sys.exit("ERRO, nada gravado:\n  " + "\n  ".join(erros))
    if grava:
        gravar(f)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
