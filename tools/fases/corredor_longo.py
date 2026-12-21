"""Fase 5 do jogo (O CORREDOR DO REI, scenes/fase4.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21: pelo menos 5 minutos na primeira jogada, sem aguia nem texto que
entregue a solucao. A primeira fase por dentro da torre cresce para os lados, em quatro trechos:
  1. portaria     o brejo, o arco, a chave do ressalto e a sala da guarda (a segunda chave no nicho);
  2. biblioteca   estantes em degraus de pulo duplo, a estante macica, a galeria e as duas caixas
                  que empilhadas alcancam a flor da prateleira alta; a pena atras de uma estante;
  3. lustres      fosso atravessado por lustres que balancam (so plataformas, decisao do dono) e a
                  primeira grade levadica, que segura 4 s depois que a placa solta;
  4. antecamara   a escadaria grande, a segunda grade (longe demais para correr: a caixa segura) e a
                  porta da placa ate a sala do trono.

Idempotente. Uso: python tools/fases/corredor_longo.py            grava scenes/fase4.tscn
                  python tools/fases/corredor_longo.py --previa   so mostra o mapa ascii e confere
As partes ficam em tools/fases/corredor_longo_partes/; a montagem da torre em gerar_partes/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corredor_longo_partes.enfeites import brejo_e_arco, enfeita  # noqa: E402
from corredor_longo_partes.medidas import COLUNAS, FACHADA, LINHAS, F  # noqa: E402
from corredor_longo_partes.objetos import monta_objetos  # noqa: E402
from corredor_longo_partes.terreno import monta_terreno  # noqa: E402
from fases_torre_partes.comum import pena_escondida  # noqa: E402
from gerar_partes.fase import Fase  # noqa: E402
from gerar_partes.gravacao import erros_da_fase, gravar  # noqa: E402
from gerar_partes.previa_ascii import ascii  # noqa: E402
from gerar_partes.tiles import px  # noqa: E402
from gerar_partes.tochas import tochas_auto  # noqa: E402


def corredor_longo():
    f = Fase("fase4", COLUNAS, LINHAS, tema=5, fora_ate=px(FACHADA[0]))
    monta_terreno(f)
    brejo_e_arco(f)
    monta_objetos(f)
    tochas_auto(f, evita=[(0, 0, px(FACHADA[1] + 1), px(F))])
    # nicho ao pe da estante macica, pelo lado de baixo (o pato passa por cima dela)
    pena_escondida(f, col_de=130, col_ate=134, acima_de=F + 1)
    enfeita(f)
    return f


def principal(grava):
    f = corredor_longo()
    print(ascii(f))
    erros = erros_da_fase(f)
    if erros:
        sys.exit("ERRO, nada gravado:\n  " + "\n  ".join(erros))
    if grava:
        gravar(f)


if __name__ == "__main__":
    principal("--previa" not in sys.argv)
