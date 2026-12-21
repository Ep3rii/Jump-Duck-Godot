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
    (CASA, 199, 3, CASA_INTEIRA), (LAMPIAO, 195, 3, {}), (CASA, 218, 3, CASA_INTEIRA), (LAMPIAO, 214, 3, {}),
    (LAMPIAO, 235, 7, {}), (ARVORE_MORTA, 242, None, {}), (TABOA, 245, None, {}), (JUNCO, 250, None, {}),
    (VITORIA, 253, 0, NA_AGUA), (CASA, 261, None, CASA_SEM_TELHADO), (CASA, 286, 5, CASA_INTEIRA),
    (LAMPIAO, 282, 5, {}), (LAMPIAO, 274, 6, {}), (VITORIA, 292, 0, NA_AGUA), (TOCO, 302, None, {}),
    (ARVORE_MORTA, 306, None, {}),
    # canal: um lampiao em cada terra firme e vaga-lumes onde ha ar
    (LAMPIAO, 313, None, {}), (VAGALUMES, 322, 1, {}), (VAGALUMES, 330, 1, {}), (VAGALUMES, 341, 1, {}),
    (VAGALUMES, 353, 1, {}), (VAGALUMES, 361, 1, {}), (LAMPIAO, 367, None, {}), (COGUMELOS, 370, None, {}),
    (VAGALUMES, 376, 1, {}), (VAGALUMES, 384, 1, {}), (VAGALUMES, 395, 1, {}), (VAGALUMES, 402, 1, {}),
    (LAMPIAO, 406, None, {}), (COGUMELOS, 409, None, {}), (TABOA, 414, None, {}), (JUNCO, 417, None, {}),
]
FLORES = [
    ("Flor1", 21, 2), ("Flor2", 59, None), ("Flor3", 124, 0), ("Flor4", 160, 0), ("Flor5", 222, 3),
    ("Flor6", 261, 7), ("Flor7", 289, 5), ("Flor8", 340, 0),
]
VIDAS = [("Vida1", 137, None), ("Vida2", 238, None)]
CHECKPOINTS = [("Checkpoint1", 58), ("Checkpoint2", 109), ("Checkpoint3", 183), ("Checkpoint4", 264),
               ("Checkpoint5", 310), ("Checkpoint6", 368)]
CAIXAS = [("Caixa1", 247)]
# (no, cena, coluna, altura): jacares na agua (altura 0)
INIMIGOS = [
    ("Jacare1", "jacare", 75, 0), ("Jacare2", "jacare", 177, 0), ("Jacare3", "jacare", 205, 0),
    ("Jacare4", "jacare", 226, 0), ("Jacare5", "jacare", 284, 0), ("Jacare6", "jacare", 361, 0),
    ("Jacare7", "jacare", 399, 0), ("Cobra1", "cobra", 220, 3), ("Cobra2", "cobra", 286, 5),
]
MERGULHADOS = ("Jacare3", "Jacare5", "Jacare7")  # defasados dos outros
# so historia: nada do que ele diz conta como passar pelos jacares (decisao de 2026-12-21)
SAPO = ("Sapo", 7, ["CROAC! ESTE BREJO ERA|UMA ALDEIA...", "ATÉ O REI GAVIÃO PASSAR.|AGORA SÓ SOBROU A CHUVA."])
PLAYER = (2 * T + 8, pe(0))
SAIDA = (COLS * T - 120, pe(0))

# guardas_caixa.py: a caixa serve do cais ate encostar no barranco (muro - 8 + 1); sem ela nao se sobe
_BARRANCO = 259 * T
GUARDAS = [("GuardaCaixa1", ["Caixa1"], (244 * T, 0, _BARRANCO - 7 - 244 * T, 576), (0, 0, _BARRANCO, 576))]
