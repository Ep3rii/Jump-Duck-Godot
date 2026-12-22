"""As pecas que entraram quando o Caminho foi alongado (2026-12-21): a carroca da ladeira, a toca das
raposas com a arvore oca, as tabuas que balancam na ponte e a lama funda."""
from caminho_longo_partes.relevo import (ARVORE_OCA, BALANCOS, CABO, CARROCA, DIVISORIA, FRESTAS, LAMAS, MORRO, PRATELEIRAS,
                                         RAIZES, SAIDA_DA_ARVORE, T, altura_em, pe)
from fase1_longa_partes.texto_cena import fmt, pos

CENAS_NOVAS = ("carroca", "lustre", "passarela", "lama_funda", "cabo_da_ponte", "arvore_oca", "facho_de_sol",
               "raizes_da_toca")
Z_ENFEITES_DA_TOCA = -795  # na frente do terreno (-800), atras dos itens
COMPRIMENTO_DA_CORDA = 144
AMPLITUDE = 28   # px para cada lado: com 116 px entre os meios, duas vizinhas nunca se tocam
PERIODO = 200    # quadros: mais lento que os lustres da fase 5 (150)


def _no(c, grupo, cena, nome, x, y, extras=()):
    c.no(nome, None, grupo, "cena_" + cena, props=[("position", pos(x, y))] + [(k, fmt(v)) for k, v in extras])


def _toca(c):
    c.no("Toca", "Node2D", ".", props=[("z_index", Z_ENFEITES_DA_TOCA)])
    c0, c1, chao = ARVORE_OCA
    primeira = chao + 1  # altura do bloco mais baixo do oco
    _no(c, "Toca", "arvore_oca", "ArvoreOca", c0 * T, pe(chao), [
        ("tiles_w", c1 - c0 + 1), ("tiles_h", MORRO[3] - chao + 1), ("casca_esquerda_desde", DIVISORIA[2] - primeira),
        ("saida_em", SAIDA_DA_ARVORE + 1 - primeira)])
    for i, (coluna, blocos) in enumerate(FRESTAS):
        _no(c, "Toca", "facho_de_sol", "Facho%d" % (i + 1), coluna * T, pe(MORRO[2] - 1), [("tiles_h", blocos)])
    pontas = ", ".join("%d, %d" % (coluna * T, pe(altura)) for coluna, altura in RAIZES)
    c.no("Raizes", None, "Toca", "cena_raizes_da_toca", props=[("pontas", "PackedVector2Array(%s)" % pontas)])
    # (origem no canto inferior esquerdo do bloco: o topo fica 1 bloco acima)
    for nome, coluna, largura, altura in PRATELEIRAS:
        _no(c, "Mecanicas", "passarela", nome, coluna * T, pe(altura) + T, [("tiles_w", largura), ("estaca_tiles", 0)])


def _ponte_de_cordas(c):
    coluna, vao, chao, blocos = CABO
    _no(c, "Decoracao", "cabo_da_ponte", "CaboDaPonte", coluna * T + T // 2, pe(chao + blocos),
        [("vao_tiles", vao), ("poste_tiles", blocos)])
    for nome, x, fase in BALANCOS:
        c.no(nome, None, "Mecanicas", "cena_lustre", props=[
            ("position", pos(x, pe(chao) - COMPRIMENTO_DA_CORDA)), ("aparencia", '"ponte"'),
            ("comprimento", "%.1f" % COMPRIMENTO_DA_CORDA), ("amplitude", "%.1f" % AMPLITUDE),
            ("periodo", PERIODO), ("fase_inicial", fase)])


def poe_novidades(c):
    _no(c, "Mecanicas", "carroca", "Carroca", CARROCA * T + T // 2, pe(altura_em(CARROCA)))
    _toca(c)
    _ponte_de_cordas(c)
    for nome, c0, c1 in LAMAS:
        _no(c, "Mecanicas", "lama_funda", nome, c0 * T, pe(altura_em(c0)), [("tiles_w", c1 - c0 + 1)])
