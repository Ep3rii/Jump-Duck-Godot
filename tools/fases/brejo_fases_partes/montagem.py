"""As tres fases do brejo (fase1, fase2 e fase3.tscn): cada funcao recebe o texto da cena e
devolve o texto montado (ver a docstring do brejo_fases.py)."""
import cena_util as cu
from brejo_fases_partes.dados import (F1_ARVORE2, F1_CAIXA2, F1_DECOR, F1_GUARDAS, F1_MURO,
                                      F1_POSICOES, F1_RESSALTO, F1_TIRA, F1_TIRA_CEL, F1_VACA,
                                      F2_COLUNA, F2_DECOR, F2_DICA, F2_MECANICAS, F3_DECOR,
                                      F3_DICA, F3_FLOR3, F3_MECANICAS, F3_TIRA_CELULAS, GUARDA)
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
    return _guardas_de_caixa(s)


def fase2(s):
    s = cu.tira_no(s, "Pilar1")
    s = tira_filhos(s, "Decoracao")
    s = mexe_celulas(s, tira=F2_COLUNA)
    s = terreno_do_brejo(s)
    s = cu.poe_prop(s, "Dica1", "texto", '"%s"' % F2_DICA)
    s = poe_decoracao(s, todas_celulas(s), F2_DECOR)
    s = poe_mecanicas(s, F2_MECANICAS)
    return s


def fase3(s):
    s = cu.tira_no(s, "Pilar1")
    s = tira_filhos(s, "Decoracao")
    s = mexe_celulas(s, tira=F3_TIRA_CELULAS)
    s = tira_terreno_das_camadas(s, F3_TIRA_CELULAS)
    s = terreno_do_brejo(s)
    s = cu.poe_prop(s, "ArenaChefe", "portoes_invisiveis", "true")
    s = cu.poe_prop(s, "Flor3", "position", pos(*F3_FLOR3))
    s = cu.poe_prop(s, "Dica1", "texto", '"%s"' % F3_DICA)
    s = poe_decoracao(s, todas_celulas(s), F3_DECOR)
    for nome, _, _, _, _ in F3_MECANICAS:
        s = cu.tira_no(s, nome)
    s = poe_mecanicas(s, F3_MECANICAS)
    return s


FASES = {"fase1": fase1, "fase2": fase2, "fase3": fase3}
