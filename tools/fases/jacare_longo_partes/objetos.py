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
    (ARVORE_MORTA, 95, None, {}), (VITORIA, 110, 0, NA_AGUA), (VITORIA, 122, 0, NA_AGUA), (MORDIDO, 138, None, {"variacao": 0}),
    (VITORIA, 156, 0, NA_AGUA), (VITORIA, 168, 0, NA_AGUA), (JUNCO, 184, None, {}), (OSSOS, 188, None, CRANIO),
    # aqueduto
    (COGUMELOS, 203, 6, {}), (JUNCO, 218, 9, {}), (COGUMELOS, 243, 12, {}), (JUNCO, 254, 12, {}), (COGUMELOS, 245, 4, {}),
    (JUNCO, 288, 9, {}),
    # travessia
    (OSSOS, 307, None, COSTELAS), (ARVORE_MORTA, 312, None, {}), (MORDIDO, 343, None, {"variacao": 0}),
    (TABOA, 369, None, {}), (MORDIDO, 399, None, {"variacao": 1}),
    # covil
    (OSSOS, 431, None, ESPINHA), (VAGALUMES, 434, 1, {}), (OSSOS, 440, None, CRANIO), (COGUMELOS, 442, None, {}),
    (VAGALUMES, 449, 1, {}), (VAGALUMES, 455, 1, {}), (OSSOS, 459, None, COSTELAS), (LAMPIAO, 471, None, {}),
    (OSSOS, 464, 9, CRANIO), (VAGALUMES, 460, 10, {}), (OSSOS, 482, None, COSTELAS), (LAMPIAO, 487, None, {}),
    (VAGALUMES, 496, 1, {}), (VAGALUMES, 502, 1, {}), (LAMPIAO, 509, None, {}), (MORDIDO, 513, None, {"variacao": 1}),
    (ARVORE_MORTA, 517, None, {}),
    # arena e saida (as de sempre)
    (JUNCO, _arena(50), None, {"nome": "JuncoBarrancoEntrada"}), (VITORIA, _arena(78), 0, NA_AGUA),
    (JUNCO, _arena(81), None, {"nome": "JuncoBarrancoSaida"}), (TABOA, _arena(83), None, {}),
    (ARVORE_MORTA, _arena(87), None, {}), (COGUMELOS, _arena(89), None, {}), (MANGUE, _arena(91), None, {"tiles_h": 3}),
    # nevoa baixa ate a borda: emenda com a do comeco da fase4 (corredor_longo_partes.enfeites)
    (NEVOA, _arena(97), None, {"tiles_w": 11, "dy": -10}), (NEVOA, _arena(99), None, {"tiles_w": 9, "dy": -22}),
]
FLORES = [
    ("Flor1", 35, None), ("Flor2", 186, None), ("Flor3", 224, 9), ("Flor4", 262, 16), ("Flor5", 342, None),
    ("Flor6", 481, None), ("Flor7", _arena(84), None),
]
VIDAS = [("Vida1", 309, None), ("Vida2", 456, 9), ("Vida3", 511, None)]
CHECKPOINTS = [("Checkpoint1", 63), ("Checkpoint2", 139), ("Checkpoint3", 190), ("Checkpoint4", 246, 12),
               ("Checkpoint5", 310), ("Checkpoint6", 400), ("Checkpoint7", 429), ("Checkpoint8", 507)]
CAIXAS = [("Caixa1", 253, 4)]
INIMIGOS = [
    ("Jacare1", "jacare", 25, 0), ("Jacare2", "jacare", 50, 0), ("Jacare3", "jacare", 56, 0),
    ("Cobra1", "cobra", 41, None), ("Cobra2", "cobra", 220, 9), ("Cobra3", "cobra", 285, 9),
]
MERGULHADOS = ("Jacare3",)
PLAYER = (2 * T + 8, pe(0))
SAIDA = (COLS * T - 120 - 32, pe(0))

# arena_chefe.gd: retangulo, portoes e o chefe, os de sempre
_X = ARENA_ANDOU * T
ARENA = {"retangulo": (800 + _X, 146, 512, 270), "entrada": 800 + _X, "saida": 1296 + _X, "chefe": (1056 + _X, 330)}

# guardas_caixa.py: a caixa serve nos dois niveis do aqueduto, ate encostar na torre partida
_TORRE, _COMECO = 261 * T, 233 * T
GUARDAS = [("GuardaCaixa1", ["Caixa1"], (_COMECO, 0, _TORRE - 7 - _COMECO, pe(4) + 1), (0, 0, _TORRE, 416))]
