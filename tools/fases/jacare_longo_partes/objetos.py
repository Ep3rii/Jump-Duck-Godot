"""Objetos do Jacare Gigante (jacare_longo.py): decoracao, itens, inimigos e guarda da caixa.

Posicao = (coluna, altura): altura None = em cima do chao; numero = em cima de pedra, tabuleiro ou agua nessa
altura. Sem aguia e sem placa: os rastros contam a historia (proposta aprovada em 2026-12-21)."""
from jacare_longo_partes.relevo import ARENA_ANDOU, COLS, T, pe

# tipos de decoracao.gd
JUNCO, ARVORE_MORTA, MANGUE, TABOA, COGUMELOS, TOCO, VITORIA, NEVOA = 6, 17, 18, 19, 20, 21, 22, 23
LAMPIAO, VAGALUMES, OSSOS, MORDIDO = 44, 45, 46, 47
NA_AGUA = {"z_index": -476, "z_as_relative": False}  # na frente da agua (-480), atras do tronco (-475)
COSTELAS, CRANIO, ESPINHA = {"variacao": 0}, {"variacao": 1}, {"variacao": 2}


def _arena(coluna):
    return coluna + ARENA_ANDOU


# (tipo, coluna, altura, propriedades extras)
DECORACAO = [
    # territorio
    (ARVORE_MORTA, 4, None, {}), (MORDIDO, 9, None, {"variacao": 1}), (TABOA, 13, None, {}), (VITORIA, 25, 0, NA_AGUA),
    (OSSOS, 30, None, ESPINHA), (JUNCO, 33, None, {}), (MORDIDO, 40, None, {"variacao": 0}), (ARVORE_MORTA, 43, None, {}),
    (VITORIA, 46, 0, NA_AGUA), (OSSOS, 65, None, COSTELAS), (TABOA, 69, None, {}), (MORDIDO, 91, None, {"variacao": 1}),
    (ARVORE_MORTA, 95, None, {}), (JUNCO, 98, None, {}), (OSSOS, 102, None, CRANIO),
    # aqueduto
    (COGUMELOS, 117, 6, {}), (JUNCO, 134, 9, {}), (COGUMELOS, 149, 12, {}), (JUNCO, 158, 12, {}), (JUNCO, 187, 9, {}),
    # travessia
    (OSSOS, 206, None, COSTELAS), (ARVORE_MORTA, 211, None, {}), (MORDIDO, 242, None, {"variacao": 0}),
    (TABOA, 268, None, {}), (OSSOS, 299, None, ESPINHA),
    # covil
    (VAGALUMES, 304, 1, {}), (OSSOS, 306, None, CRANIO), (OSSOS, 309, None, COSTELAS), (COGUMELOS, 312, None, {}),
    (VAGALUMES, 319, 1, {}), (VAGALUMES, 325, 1, {}), (OSSOS, 329, None, COSTELAS), (LAMPIAO, 332, None, {}),
    (MORDIDO, 336, None, {"variacao": 1}), (ARVORE_MORTA, 340, None, {}),
    # arena e saida (as de sempre)
    (JUNCO, _arena(50), None, {"nome": "JuncoBarrancoEntrada"}), (VITORIA, _arena(78), 0, NA_AGUA),
    (JUNCO, _arena(81), None, {"nome": "JuncoBarrancoSaida"}), (TABOA, _arena(83), None, {}),
    (ARVORE_MORTA, _arena(87), None, {}), (COGUMELOS, _arena(89), None, {}), (MANGUE, _arena(91), None, {"tiles_h": 3}),
    # nevoa baixa ate a borda: emenda com a do comeco da fase4 (fases_torre_partes.corredor_do_rei)
    (NEVOA, _arena(97), None, {"tiles_w": 11, "dy": -10}), (NEVOA, _arena(99), None, {"tiles_w": 9, "dy": -22}),
]
FLORES = [
    ("Flor1", 35, None), ("Flor2", 138, 9), ("Flor3", 161, 16), ("Flor4", 241, None), ("Flor5", 271, None),
    ("Flor6", _arena(84), None),
]
VIDAS = [("Vida1", 207, None), ("Vida2", 334, None)]
CHECKPOINTS = [("Checkpoint1", 63), ("Checkpoint2", 100), ("Checkpoint3", 148, 12), ("Checkpoint4", 209),
               ("Checkpoint5", 239), ("Checkpoint6", 330)]
CAIXAS = [("Caixa1", 152, 12)]
INIMIGOS = [
    ("Jacare1", "jacare", 25, 0), ("Jacare2", "jacare", 50, 0), ("Jacare3", "jacare", 56, 0),
    ("Cobra1", "cobra", 41, None), ("Cobra2", "cobra", 135, 9), ("Cobra3", "cobra", 184, 9),
]
MERGULHADOS = ("Jacare3",)
PLAYER = (2 * T + 8, pe(0))
SAIDA = (COLS * T - 120 - 32, pe(0))

# arena_chefe.gd: retangulo, portoes e o chefe, os de sempre
_X = ARENA_ANDOU * T
ARENA = {"retangulo": (800 + _X, 146, 512, 270), "entrada": 800 + _X, "saida": 1296 + _X, "chefe": (1056 + _X, 330)}

# guardas_caixa.py: a caixa serve em cima do terceiro tabuleiro, ate encostar na torre partida
_TORRE, _TABULEIRO = 160 * T, 147 * T
GUARDAS = [("GuardaCaixa1", ["Caixa1"], (_TABULEIRO, 0, _TORRE - 7 - _TABULEIRO, pe(12) + 1), (0, 0, _TORRE, 416))]
