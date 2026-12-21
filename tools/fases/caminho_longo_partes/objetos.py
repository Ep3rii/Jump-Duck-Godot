"""Objetos do Caminho (caminho_longo.py): decoracao, itens, inimigos, bichos e guardas de caixa.

Posicoes por COLUNA (o objeto fica no meio dela, em cima do chao); 'altura' so quando ele esta numa
laje. Sem aguia e sem placa: o que a fase pede se descobre pelo relevo (pedidos de 2026-12-21)."""
from caminho_longo_partes.relevo import COLS, T, pe

# tipos de decoracao.gd
CERCA, ARVORE, ARBUSTO, JUNCO, ARVORE_JOVEM, MILHO, ESPANTALHO = 2, 3, 4, 6, 8, 9, 12
ARVORE_MORTA, MANGUE, TABOA, COGUMELOS, TOCO, NEVOA = 17, 18, 19, 20, 21, 23

# (tipo, coluna, propriedades extras)
DECORACAO = [
    # estrada
    (ARVORE, 3, {}), (CERCA, 7, {"tiles_w": 4}), (MILHO, 16, {"tiles_w": 2}), (ARBUSTO, 26, {}),
    (CERCA, 40, {"tiles_w": 3}), (ARVORE, 57, {}), (ARBUSTO, 67, {}), (ESPANTALHO, 75, {"tiles_w": 1}),
    (ARVORE_JOVEM, 85, {}), (ARVORE, 94, {}),
    # bosque: arvores juntas, cogumelos e tocos
    (ARVORE, 99, {}), (COGUMELOS, 103, {}), (ARVORE, 106, {}), (ARBUSTO, 112, {}), (ARVORE, 118, {}),
    (TOCO, 124, {}), (ARVORE, 127, {}), (COGUMELOS, 131, {}), (ARVORE_JOVEM, 134, {}),
    (ARVORE, 156, {}), (ARBUSTO, 160, {}), (COGUMELOS, 168, {}), (ARVORE, 171, {}),
    (ARVORE, 184, {}), (TOCO, 188, {}), (ARVORE_JOVEM, 193, {}), (ARBUSTO, 206, {}),
    (ARVORE_JOVEM, 212, {}), (CERCA, 226, {"tiles_w": 5}),
    # ponte: o corrimao que ficou de pe
    (CERCA, 249, {"tiles_w": 2}), (ARVORE_JOVEM, 262, {}), (JUNCO, 289, {}), (CERCA, 312, {"tiles_w": 4}),
    # beira do brejo
    (ARVORE_JOVEM, 319, {}), (JUNCO, 325, {}), (JUNCO, 330, {}), (TOCO, 334, {}), (TABOA, 341, {}),
    (COGUMELOS, 345, {}), (ARVORE_MORTA, 351, {}), (TABOA, 359, {}), (ARVORE_MORTA, 374, {}),
    (TOCO, 380, {}), (JUNCO, 387, {}), (TABOA, 389, {}), (TABOA, 399, {}), (ARVORE_MORTA, 403, {}),
    (COGUMELOS, 411, {}), (JUNCO, 423, {}), (ARVORE_MORTA, 427, {}), (TABOA, 430, {}),
    (MANGUE, 436, {"tiles_h": 3}),
]
# (no, coluna, altura ou None = chao)
FLORES = [
    ("Flor1", 42, None),   # depois do segundo buraco
    ("Flor2", 68, 5),      # no atalho das lajes
    ("Flor3", 131, 5),     # no caminho alto do vale
    ("Flor4", 183, None),  # na clareira
    ("Flor5", 188, 12),    # nas copas da clareira
    ("Flor6", 263, None),  # no pilar mais alto da ponte
    ("Flor7", 374, None),  # em cima do muro das duas caixas
    ("Flor8", 408, None),  # atras da cobra 2
]
VIDAS = [("Vida1", 161, None), ("Vida2", 384, None)]
CHECKPOINTS = [("Checkpoint1", 91), ("Checkpoint2", 153), ("Checkpoint3", 221), ("Checkpoint4", 287),
               ("Checkpoint5", 316), ("Checkpoint6", 401)]
CAIXAS = [("Caixa1", 203), ("Caixa2", 357), ("Caixa3", 368)]
# (no, cena, coluna)
INIMIGOS = [
    ("Raposa1", "raposa", 29), ("Raposa2", "raposa", 54), ("Raposa3", "raposa", 74),
    ("Raposa4", "raposa", 129), ("Raposa5", "raposa", 169), ("Raposa6", "raposa", 187),
    ("Raposa7", "raposa", 251), ("Cobra1", "cobra", 349), ("Cobra2", "cobra", 406),
]
# (no, bicho, coluna, olha_esquerda, falas): so historia, nunca a solucao
ANIMAIS = [
    ("Porco", "porco", 13, True,
     ["OINC! VAI MESMO ATRÁS|DO REI GAVIÃO?", "QUE CORAGEM! BOA SORTE,|PATO! OINC OINC!"]),
    ("Ovelha", "ovelha", 225, True,
     ["BÉÉÉ... A PONTE CAIU|QUANDO ELE PASSOU.", "SÓ SOBROU O QUE O VENTO|AINDA BALANÇA..."]),
    ("Vaca", "vaca", 322, True,
     ["MUUU... DAQUI PARA A FRENTE|O CHÃO VIRA BREJO", "CUIDE-SE NA LAMA,|PATO. MUUU!"]),
]
PLAYER = (2 * T + 8, pe(0))
SAIDA = (COLS * T - 120, pe(1))

# guardas de caixa (guardas_caixa.py): (no, caixas, alcance, lado). O alcance acaba onde a caixa
# encosta no muro (muro - 8 + 1); em cima dele ela ja nao serve para quem ficou embaixo.
_MURO_4, _MURO_5 = 210 * T, 370 * T
GUARDAS = [
    ("GuardaCaixa1", ["Caixa1"], (198 * T, 0, _MURO_4 - 7 - 198 * T, 576), (164 * T, 0, _MURO_4 - 164 * T, 576)),
    ("GuardaCaixa2", ["Caixa2", "Caixa3"], (340 * T, 0, _MURO_5 - 7 - 340 * T, 576),
     (312 * T, 0, _MURO_5 - 312 * T, 576)),
]
