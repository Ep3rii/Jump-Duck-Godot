"""Fase 7 do jogo (A ESCADARIA, scenes/fase6.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21, com a duracao de 5 minutos que o dono quer em todas as fases. De baixo
para cima, quatro trechos, cada um sobre um piso inteiro:
  1. pe da torre    a escadaria de sempre: lances vai-e-volta e passarelas de pedras que caem;
  2. contrapesos    o prato pesado desce e ergue o outro; a caixa pesa mais que o pato;
  3. relogio        rodas com estrados levam ao andar de cima ou cruzam os fossos;
  4. campanario     a badalada derruba as pedras soltas e empurra o pato (decisao do dono), com aviso.

Idempotente. Uso: python tools/fases/escadaria_longa.py            grava scenes/fase6.tscn
                  python tools/fases/escadaria_longa.py --previa   so mostra o mapa ascii e confere
As partes ficam em tools/fases/escadaria_longa_partes/; a montagem da torre em gerar_partes/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from escadaria_longa_partes.andar import COLUNAS, LINHAS, pisos  # noqa: E402
from escadaria_longa_partes.campanario import monta_campanario  # noqa: E402
from escadaria_longa_partes.contrapesos import monta_contrapesos  # noqa: E402
from escadaria_longa_partes.enfeites import enfeita  # noqa: E402
from escadaria_longa_partes.relogio import monta_relogio  # noqa: E402
from escadaria_longa_partes.torre_baixa import monta_torre_baixa, objetos_da_torre_baixa  # noqa: E402
from gerar_partes.fase import Fase  # noqa: E402
from gerar_partes.gravacao import erros_da_fase, gravar  # noqa: E402
from gerar_partes.previa_ascii import ascii  # noqa: E402
from gerar_partes.tochas import tochas_auto  # noqa: E402

TEMA_ESCADARIA = 7  # TemasFundo.Tema


def escadaria_longa():
    f = Fase("fase6", COLUNAS, LINHAS, tema=TEMA_ESCADARIA)
    f.mapa.moldura()
    monta_torre_baixa(f)
    pisos(f)
    objetos_da_torre_baixa(f)
    monta_contrapesos(f)
    monta_relogio(f)
    monta_campanario(f)
    tochas_auto(f, dist_min=160.0, evita=f.sem_enfeite)
    enfeita(f)
    return f


def principal(grava):
    f = escadaria_longa()
    print(ascii(f))
    erros = erros_da_fase(f)
    if erros:
        sys.exit("ERRO, nada gravado:\n  " + "\n  ".join(erros))
    if grava:
        gravar(f)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
