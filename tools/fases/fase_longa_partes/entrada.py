"""O que os scripts brejo_longo.py e jacare_longo.py fazem igual: mostrar, conferir e gravar."""
import sys

import cena_util as cu
from fase_longa_partes.conferencia import confere, mergulhos
from fase_longa_partes.mapa import mostra
from guardas_caixa import poe_guardas
from mescla_fim_partes.mescla import mescla


def gera(fase, relevo, objetos, celulas, monta_cena, gravar):
    """celulas: todas as solidas (so para o mapa e as conferencias); monta_cena(antiga) -> texto."""
    mostra(celulas, relevo, objetos)
    print("folego:", ", ".join("%s %.0f%% (%.0f%%)" % (nome, 100 * parte, 100 * sobra)
                               for nome, parte, sobra in mergulhos(relevo)))
    erros = confere(celulas, relevo, objetos)
    for erro in erros:
        print("ERRO:", erro)
    if not gravar:
        return
    if erros:
        sys.exit("nao gravei: corrija os erros acima")
    cu.gravar(fase, poe_guardas(monta_cena(cu.ler(fase)), objetos.GUARDAS))
    mescla(fase)
    print("gravado:", cu.caminho(fase))
