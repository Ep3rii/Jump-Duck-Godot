"""As tres fases do brejo (fase1, fase2 e fase3.tscn): cada funcao recebe o texto da cena e
devolve o texto montado (ver a docstring do brejo_fases.py)."""
import cena_util as cu
from brejo_fases_partes.alarga_arena import alarga_arena
from brejo_fases_partes.dados import (F1_ARVORE2, F1_CAIXA2, F1_DECOR, F1_GUARDAS, F1_MURO,
                                      F1_POSICOES, F1_RESSALTO, F1_TIRA, F1_TIRA_CEL, F1_VACA,
                                      ANIMAL, COBRA, F1_COBRA, F2_COLUNA, F2_DECOR, F2_MECANICAS, F2_SAPO,
                                      F2_SAPO_FALAS, F3_DECOR,
                                      F3_DICA, F3_JACARE, F2_SEM_FLORES, F3_SEM_FLORES, F3_MECANICAS, F3_TIRA_CELULAS, GUARDA)
from brejo_fases_partes.terreno import (mexe_celulas, poe_decoracao, poe_mecanicas,
                                        terreno_do_brejo, tira_terreno_das_camadas, todas_celulas)
from brejo_fases_partes.texto_cena import garante_ext, poe_no, pos, tira_filhos


def _guardas_de_caixa(s):
    s, gid = garante_ext(s, "Script", GUARDA, "brejo_guarda")
    for nome, caixas, alc, lado in F1_GUARDAS:
        caminhos = ", ".join('NodePath("../../Itens/%s")' % c for c in caixas)
        s = poe_no(s, nome, "Mecanicas", tipo="Node2D", props=[
            ("script", 'ExtResource("%s")' % gid),
            ("caixas", "Array[NodePath]([%s])" % caminhos),
            ("alcance", "Rect2(%d, %d, %d, %d)" % alc),
            ("lado", "Rect2(%d, %d, %d, %d)" % lado)])
    return s


def fase1(s):
    for n in F1_TIRA:
        s = cu.tira_no(s, n)
    s = mexe_celulas(s, poe=F1_MURO + F1_RESSALTO, tira=F1_TIRA_CEL)
    s = tira_terreno_das_camadas(s, F1_TIRA_CEL)
    for nome, x, y in F1_POSICOES:
        s = cu.poe_prop(s, nome, "position", pos(x, y))
    s = cu.poe_prop(s, "Caixa2", "position", pos(*F1_CAIXA2))
    s = cu.poe_prop(s, "Arvore2", "position", pos(*F1_ARVORE2))
    # menos placas (pedido 2026-11-28d): a da fase 2 saiu (a Vaca ja avisa do brejo)
    s = cu.tira_no(s, "Dica1")
    s = cu.poe_prop(s, "Vaca", "falas", "PackedStringArray(%s)" % ", ".join('"%s"' % f for f in F1_VACA))
    for nome, _, _, _ in F1_DECOR:
        s = cu.tira_no(s, nome)
    s = poe_decoracao(s, todas_celulas(s), F1_DECOR)
    s = _cobra_no_lugar_da_raposa(s)
    # pedido 2026-12-13: a plataforma que anda (grama com margaridas) destoava do chao umido
    # do caminho para o brejo: usa o tileset do brejo (plataforma.gd tema 3)
    s = cu.poe_prop(s, "PlataformaMovel", "tema", "3")
    return _guardas_de_caixa(s)


def _cobra_no_lugar_da_raposa(s):
    raposa, (x, y) = F1_COBRA
    s = cu.tira_no(s, raposa)
    s, cid = garante_ext(s, "PackedScene", COBRA, "brejo_cobra")
    return poe_no(s, "Cobra1", "Entidades", inst=cid, props=[("position", pos(x, y))])


def fase2(s):
    s = cu.tira_no(s, "Pilar1")
    s = tira_filhos(s, "Decoracao")
    s = mexe_celulas(s, tira=F2_COLUNA)
    s = terreno_do_brejo(s)
    s = _sapo_no_lugar_da_placa(s)
    s = poe_decoracao(s, todas_celulas(s), F2_DECOR)
    s = poe_mecanicas(s, F2_MECANICAS)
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


FASES = {"fase1": fase1, "fase2": fase2, "fase3": fase3}
