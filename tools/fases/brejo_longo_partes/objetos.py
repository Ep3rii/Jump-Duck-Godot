"""Objetos do Brejo (brejo_longo.py): decoracao, itens, inimigos, sapo e guarda da caixa.

Posicao = (coluna, altura): altura None = em cima do chao da coluna; numero = em cima de laje, passarela
ou agua nessa altura. Nenhuma flor debaixo d'agua (pedido 2026-12-13)."""
from brejo_longo_partes.relevo import COLS, T, pe

# tipos de decoracao.gd
JUNCO, ARVORE_MORTA, MANGUE, TABOA, COGUMELOS, TOCO, VITORIA = 6, 17, 18, 19, 20, 21, 22
CASA, LAMPIAO, VAGALUMES = 43, 44, 45
CASA_INTEIRA, CASA_SEM_TELHADO = {"variacao": 0}, {"variacao": 1}
NA_AGUA = {"z_index": -476, "z_as_relative": False}  # na frente da agua (-480), atras do tronco (-475)

# (tipo, coluna, altura, propriedades extras)
DECORACAO = [
    # margem
    (ARVORE_MORTA, 3, None, {}), (JUNCO, 10, None, {}), (TABOA, 12, None, {}), (VITORIA, 25, 0, NA_AGUA),
    (COGUMELOS, 29, None, {}), (TOCO, 34, None, {}), (VITORIA, 45, 0, NA_AGUA), (TABOA, 55, None, {}),
    (VITORIA, 63, 0, NA_AGUA), (ARVORE_MORTA, 82, None, {}), (JUNCO, 86, None, {}), (TABOA, 89, None, {}),
    # raizes
    (MANGUE, 111, None, {"tiles_h": 3}), (COGUMELOS, 114, None, {}), (VITORIA, 117, 0, NA_AGUA),
    (VAGALUMES, 125, 1, {}), (ARVORE_MORTA, 139, None, {}), (TABOA, 141, None, {}), (VITORIA, 145, 0, NA_AGUA),
    (VAGALUMES, 161, 1, {}), (JUNCO, 163, 7, {}), (VITORIA, 177, 0, NA_AGUA), (TOCO, 182, None, {}),
    (TABOA, 185, None, {}),
    # aldeia
    (CASA, 243, 3, CASA_INTEIRA), (LAMPIAO, 239, 3, {}), (CASA, 262, 3, CASA_INTEIRA), (LAMPIAO, 258, 3, {}),
    (LAMPIAO, 279, 7, {}), (ARVORE_MORTA, 286, None, {}), (TABOA, 352, None, {}), (JUNCO, 357, None, {}),
    (VITORIA, 360, 0, NA_AGUA), (CASA, 368, None, CASA_SEM_TELHADO), (CASA, 393, 5, CASA_INTEIRA),
    (LAMPIAO, 389, 5, {}), (LAMPIAO, 381, 6, {}), (VITORIA, 399, 0, NA_AGUA), (TOCO, 409, None, {}),
    (ARVORE_MORTA, 413, None, {}),
    # tuneis, lago da canoa e braco fundo
    (VAGALUMES, 193, 1, {}), (VAGALUMES, 224, 1, {}), (MANGUE, 232, None, {"tiles_h": 3}), (LAMPIAO, 291, None, {}),
    (VITORIA, 300, 0, NA_AGUA), (CASA, 316, 3, CASA_SEM_TELHADO), (LAMPIAO, 319, 3, {}), (VITORIA, 327, 0, NA_AGUA),
    (LAMPIAO, 345, None, {}), (VAGALUMES, 522, 1, {}), (VAGALUMES, 549, 1, {}), (LAMPIAO, 518, None, {}),
    # canal: um lampiao em cada terra firme e vaga-lumes onde ha ar
    (LAMPIAO, 420, None, {}), (VAGALUMES, 429, 1, {}), (VAGALUMES, 437, 1, {}), (VAGALUMES, 448, 1, {}),
    (VAGALUMES, 460, 1, {}), (VAGALUMES, 468, 1, {}), (LAMPIAO, 474, None, {}), (COGUMELOS, 477, None, {}),
    (VAGALUMES, 483, 1, {}), (VAGALUMES, 491, 1, {}), (VAGALUMES, 502, 1, {}), (VAGALUMES, 509, 1, {}),
    (LAMPIAO, 554, None, {}), (COGUMELOS, 557, None, {}), (TABOA, 562, None, {}), (JUNCO, 565, None, {}),
]
FLORES = [
    ("Flor1", 21, 2), ("Flor2", 59, None), ("Flor3", 124, 0), ("Flor4", 160, 0), ("Flor5", 266, 3),
    ("Flor6", 368, 7), ("Flor7", 396, 5), ("Flor8", 447, 0),
    ("Flor9", 70, 7),
]
VIDAS = [("Vida1", 137, None), ("Vida2", 282, None), ("Vida3", 516, None)]
CHECKPOINTS = [("Checkpoint1", 58), ("Checkpoint2", 109), ("Checkpoint3", 183), ("Checkpoint4", 230),
               ("Checkpoint5", 290), ("Checkpoint6", 371), ("Checkpoint7", 417), ("Checkpoint8", 475),
               ("Checkpoint9", 514)]
CAIXAS = [("Caixa1", 354)]
# (no, cena, coluna, altura): jacares na agua (altura 0)
INIMIGOS = [
    ("Jacare1", "jacare", 75, 0), ("Jacare2", "jacare", 177, 0), ("Jacare3", "jacare", 249, 0),
    ("Jacare4", "jacare", 270, 0), ("Jacare5", "jacare", 391, 0), ("Jacare6", "jacare", 468, 0),
    ("Jacare7", "jacare", 506, 0), ("Jacare8", "jacare", 306, 0), ("Jacare9", "jacare", 332, 0),
    ("Cobra1", "cobra", 264, 3), ("Cobra2", "cobra", 393, 5),
]
MERGULHADOS = ("Jacare3", "Jacare5", "Jacare7", "Jacare9")
CHAVE = (316, 6)  # defasados dos outros
# so historia: nada do que ele diz conta como passar pelos jacares (decisao de 2026-12-21)
SAPO = ("Sapo", 7, ["CROAC! ESTE BREJO ERA|UMA ALDEIA...", "ATÉ O REI GAVIÃO PASSAR.|AGORA SÓ SOBROU A CHUVA."])
PLAYER = (2 * T + 8, pe(0))
SAIDA = (COLS * T - 120, pe(0))

# guardas_caixa.py: a caixa serve do cais ate encostar no barranco (muro - 8 + 1); sem ela nao se sobe
_BARRANCO = 366 * T
GUARDAS = [("GuardaCaixa1", ["Caixa1"], (351 * T, 0, _BARRANCO - 7 - 351 * T, 576), (0, 0, _BARRANCO, 576))]
