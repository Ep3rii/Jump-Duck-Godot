"""O texto inteiro de scenes/fase3.tscn a partir das tabelas."""
from fase1_longa_partes.texto_cena import fmt, pos
from fase_longa_partes.montador import Montador
from jacare_longo_partes import objetos, relevo
from jacare_longo_partes.relevo import T, pe
from jacare_longo_partes.terreno import monta_paredoes, monta_pedras

TEMA_BREJO_FUNDO = 4
FUNDO_SOBE = 3
CAMERA_Y = 0.0
PLATAFORMA_DE_PEDRA = 2  # plataforma.gd tema
CENAS = ("arena_chefe", "jacare_chefe", "plataforma", "sombra_jacare", "emboscada_jacare")


def _mecanicas_da_fase(m):
    for nome, coluna, altura, (dx, sobe) in relevo.PLATAFORMAS:
        m.cena.no(nome, None, "Mecanicas", "cena_plataforma", props=[
            ("position", pos(coluna * T, pe(altura) + T)), ("deslocamento", pos(dx * T, -sobe * T)),
            ("espera", 40), ("tema", PLATAFORMA_DE_PEDRA)])
    for nome, modo, c0, c1, gatilho in relevo.SOMBRAS:
        m.cena.no(nome, None, "Mecanicas", "cena_sombra_jacare", props=[
            ("position", pos(c0 * T, pe(0))), ("modo", fmt(modo)), ("faixa", pos(c0 * T, c1 * T)),
            ("gatilho", "%d.0" % (gatilho * T))])
    lagos = {nome: (c0, c1) for nome, c0, c1 in relevo.LAGOS}
    for nome, lago, descanso in relevo.EMBOSCADAS:
        c0, c1 = lagos[lago]
        m.cena.no(nome, None, "Mecanicas", "cena_emboscada_jacare", props=[
            ("position", pos(c0 * T, pe(0))), ("largura", "%d.0" % ((c1 - c0 + 1) * T)), ("descanso", descanso)])


def _arena(m):
    arena = objetos.ARENA
    m.cena.no("ArenaChefe", None, "Mecanicas", "cena_arena_chefe", props=[
        ("retangulo", "Rect2(%d, %d, %d, %d)" % arena["retangulo"]),
        ("portoes_entrada", "PackedVector2Array(%d, %d)" % (arena["entrada"], pe(0))),
        ("portoes_saida", "PackedVector2Array(%d, %d)" % (arena["saida"], pe(0))),
        ("chefe", 'NodePath("../../Entidades/JacareGigante")'), ("reabrir_entrada", "true"),
        ("portoes_invisiveis", "true")])


def monta_cena(antiga, celulas):
    """'antiga': a cena atual (so os unique_id dos nos que continuam)."""
    m = Montador("fase3", relevo, objetos, antiga, CENAS, {"pedra": "res://assets/tilesets/pedra_solida.tres"})
    m.cabecalho()
    m.level_e_fundo(TEMA_BREJO_FUNDO, FUNDO_SOBE, CAMERA_Y)
    m.camada("Terreno", celulas, "lama", -800)
    m.camada("Ruinas", monta_pedras(), "pedra", -470)  # na frente da agua, como a parede do covil
    m.camada("ParedeDoCovil", monta_paredoes(), "lama", -470)
    m.agua_e_decoracao()
    m.mecanicas()
    _mecanicas_da_fase(m)
    _arena(m)
    m.itens()
    m.entidades()
    m.poe("Entidades", "jacare_chefe", "JacareGigante", *objetos.ARENA["chefe"])
    m.pato_e_camera()
    return m.texto()
