"""As duas fases do brejo (fase2 e fase3.tscn): cada funcao recebe o texto da cena e
devolve o texto montado (ver a docstring do brejo_fases.py)."""
import cena_util as cu
from brejo_fases_partes.alarga_arena import alarga_arena
from brejo_fases_partes.dados import (ANIMAL, F2_COLUNA, F2_DECOR, F2_GUARDAS, F2_MECANICAS, F2_SAPO,
                                      F2_SAPO_FALAS, F2_SEM_FLORES, F3_DECOR, F3_DICA, F3_JACARE,
                                      F3_MECANICAS, F3_SEM_FLORES, F3_TIRA_CELULAS)
from brejo_fases_partes.terreno import (mexe_celulas, poe_decoracao, poe_mecanicas,
                                        terreno_do_brejo, tira_terreno_das_camadas, todas_celulas)
from brejo_fases_partes.texto_cena import garante_ext, poe_no, pos, tira_filhos
from guardas_caixa import poe_guardas


def fase2(s):
    s = cu.tira_no(s, "Pilar1")
    s = tira_filhos(s, "Decoracao")
    s = mexe_celulas(s, tira=F2_COLUNA)
    s = terreno_do_brejo(s)
    s = _sapo_no_lugar_da_placa(s)
    s = poe_decoracao(s, todas_celulas(s), F2_DECOR)
    s = poe_mecanicas(s, F2_MECANICAS)
    s = poe_guardas(s, F2_GUARDAS)
    return _tira_nos(s, F2_SEM_FLORES)


def _tira_nos(s, nomes):
    for nome in nomes:
        s = cu.tira_no(s, nome)
    return s


def _sapo_no_lugar_da_placa(s):
    """Bicho-dica (animal.gd, bicho "sapo") onde ficava a placa dos jacares."""
    s = cu.tira_no(s, "Dica1")
    s, aid = garante_ext(s, "PackedScene", ANIMAL, "brejo_animal")
    falas = "PackedStringArray(%s)" % ", ".join('"%s"' % f for f in F2_SAPO_FALAS)
    return poe_no(s, "Sapo", "Dicas", inst=aid, props=[
        ("position", pos(*F2_SAPO)), ("bicho", '"sapo"'), ("falas", falas)])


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


FASES = {"fase2": fase2, "fase3": fase3}
