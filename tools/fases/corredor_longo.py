"""Fase 5 do jogo (O CORREDOR DO REI, scenes/fase4.tscn): monta a fase inteira a partir deste script.

Proposta aprovada em 2026-12-21: pelo menos 5 minutos na primeira jogada, sem aguia nem texto que
entregue a solucao. Alongada em seguida
(todas as fases tem de durar 5 minutos). Quatro trechos:
  1. portaria     o brejo, o arco, a chave do ressalto e o porao com a segunda chave;
  2. biblioteca   tres andares com estantes sobre trilhos (o pato empurra e elas ficam onde ele deixou,
                  decisao do dono), o sotao das caixas empilhadas e a pena atras da estante falsa;
  3. lustres      ida por baixo, volta por cima ate a alavanca (lustres so plataformas, decisao do dono)
                  e a grade levadica, que segura 4 s depois que a placa solta;
  4. antecamara   a caixa do andar de cima cai na placa da grade do terreo; depois, a porta da placa.

Idempotente. Uso: python tools/fases/corredor_longo.py            grava scenes/fase4.tscn
                  python tools/fases/corredor_longo.py --previa   so mostra o mapa ascii e confere
As partes ficam em tools/fases/corredor_longo_partes/; a montagem da torre em gerar_partes/."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corredor_longo_partes.antecamara import monta_antecamara, objetos_da_antecamara  # noqa: E402
from corredor_longo_partes.biblioteca import monta_biblioteca, objetos_da_biblioteca  # noqa: E402
from corredor_longo_partes.enfeites import brejo_e_arco, enfeita  # noqa: E402
from corredor_longo_partes.lustres import monta_lustres, objetos_dos_lustres  # noqa: E402
from corredor_longo_partes.medidas import COLUNAS, F, FACHADA, LINHAS  # noqa: E402
from corredor_longo_partes.portaria import monta_portaria, objetos_da_portaria  # noqa: E402
from gerar_partes.fase import Fase  # noqa: E402
from gerar_partes.gravacao import erros_da_fase, gravar  # noqa: E402
from gerar_partes.previa_ascii import ascii  # noqa: E402
from gerar_partes.tiles import px  # noqa: E402
from gerar_partes.tochas import tochas_auto  # noqa: E402


def corredor_longo():
    f = Fase("fase4", COLUNAS, LINHAS, tema=5, fora_ate=px(FACHADA[0]))
    f.mapa.moldura()
    for monta in (monta_portaria, monta_biblioteca, monta_lustres, monta_antecamara):
        monta(f)
    f.abertura(COLUNAS - 1, F)
    brejo_e_arco(f)
    for poe_objetos in (objetos_da_portaria, objetos_da_biblioteca, objetos_dos_lustres, objetos_da_antecamara):
        poe_objetos(f)
    tochas_auto(f, evita=[(0, 0, px(FACHADA[1] + 1), px(F))])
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
