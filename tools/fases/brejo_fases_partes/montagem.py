"""A arena do brejo (fase3.tscn): a funcao recebe o texto da cena e devolve o texto montado (ver a docstring do brejo_fases.py)."""
import cena_util as cu
from brejo_fases_partes.alarga_arena import alarga_arena
from brejo_fases_partes.dados import (F3_DECOR, F3_DICA, F3_JACARE, F3_MECANICAS, F3_SEM_FLORES,
                                      F3_TIRA_CELULAS)
from brejo_fases_partes.terreno import (mexe_celulas, poe_decoracao, poe_mecanicas,
                                        terreno_do_brejo, tira_terreno_das_camadas, todas_celulas)
from brejo_fases_partes.texto_cena import pos, tira_filhos


def _tira_nos(s, nomes):
    for nome in nomes:
        s = cu.tira_no(s, nome)
    return s


def fase3(s):
    s = alarga_arena(s)
    s = cu.tira_no(s, "Pilar1")
    s = tira_filhos(s, "Decoracao")
    s = mexe_celulas(s, tira=F3_TIRA_CELULAS)
    s = tira_terreno_das_camadas(s, F3_TIRA_CELULAS)
    s = terreno_do_brejo(s)
    s = cu.poe_prop(s, "ArenaChefe", "portoes_invisiveis", "true")
    s = _tira_nos(s, F3_SEM_FLORES)
    s = cu.poe_prop(s, "JacareGigante", "position", pos(*F3_JACARE))
    s = cu.poe_prop(s, "Dica1", "texto", '"%s"' % F3_DICA)
    s = poe_decoracao(s, todas_celulas(s), F3_DECOR)
    for nome, _, _, _, _ in F3_MECANICAS:
        s = cu.tira_no(s, nome)
    s = poe_mecanicas(s, F3_MECANICAS)
    return s


FASES = {"fase3": fase3}
