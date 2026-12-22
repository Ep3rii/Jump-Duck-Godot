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
    # ladeira da carroca
    (MILHO, 100, {"tiles_w": 2}), (CERCA, 107, {"tiles_w": 3}), (ARBUSTO, 121, {}), (TOCO, 130, {}), (ARVORE, 145, {}),
    # bosque: arvores juntas, cogumelos e tocos
    (ARVORE, 154, {}), (COGUMELOS, 158, {}), (ARVORE, 161, {}), (ARBUSTO, 167, {}), (ARVORE, 173, {}),
    (TOCO, 179, {}), (ARVORE, 182, {}), (COGUMELOS, 186, {}), (ARVORE_JOVEM, 189, {}),
    (ARVORE, 211, {}), (ARBUSTO, 215, {}), (COGUMELOS, 223, {}), (ARVORE, 226, {}),
    (ARVORE, 239, {}), (TOCO, 243, {}), (ARVORE_JOVEM, 248, {}),
    (COGUMELOS, 260, {}), (COGUMELOS, 274, {}), (COGUMELOS, 288, {}), (TOCO, 294, {}), (ARBUSTO, 308, {}),
    (ARVORE_JOVEM, 314, {}), (CERCA, 328, {"tiles_w": 5}),
    # ponte: o corrimao que ficou de pe
    (CERCA, 351, {"tiles_w": 2}), (ARVORE_JOVEM, 364, {}), (JUNCO, 391, {}), (CERCA, 414, {"tiles_w": 4}),
    # beira do brejo
    (ARVORE_JOVEM, 449, {}), (JUNCO, 455, {}), (JUNCO, 460, {}), (TOCO, 464, {}), (TABOA, 471, {}),
    (COGUMELOS, 475, {}), (ARVORE_MORTA, 481, {}), (TABOA, 489, {}), (ARVORE_MORTA, 504, {}),
    (TOCO, 510, {}), (JUNCO, 517, {}), (TABOA, 519, {}), (TABOA, 529, {}), (ARVORE_MORTA, 533, {}),
    (TABOA, 542, {}), (TOCO, 547, {}), (JUNCO, 559, {}), (TABOA, 561, {}), (JUNCO, 571, {}),
    (COGUMELOS, 577, {}), (JUNCO, 589, {}), (ARVORE_MORTA, 593, {}), (TABOA, 596, {}),
    (MANGUE, 602, {"tiles_h": 3}),
]
# (no, coluna, altura ou None = chao)
FLORES = [
    ("Flor1", 42, None),   # depois do segundo buraco
    ("Flor2", 68, 5),      # no atalho das lajes
    ("FlorCarroca", 125, 6),   # na laje da ladeira: pulando de cima da carroca
    ("Flor3", 186, 5),     # no caminho alto do vale
    ("Flor4", 238, None),  # na clareira
    ("Flor5", 243, 12),    # nas copas da clareira
    ("FlorToca", 254, 1),      # no nicho do andar de baixo da toca, para tras
    ("Flor6", 365, None),  # no pilar mais alto da ponte
    ("Flor7", 504, None),  # em cima do muro das duas caixas
    ("Flor8", 574, None),  # atras da cobra 2
]
VIDAS = [("Vida1", 216, None), ("Vida2", 514, None)]
CHECKPOINTS = [("Checkpoint1", 91), ("Checkpoint2", 208), ("CheckpointToca", 252), ("Checkpoint3", 323), ("Checkpoint4", 389),
               ("Checkpoint5", 418), ("CheckpointPonte", 448), ("Checkpoint6", 531)]
CAIXAS = [("Caixa1", 305), ("Caixa2", 487), ("Caixa3", 498)]
# (no, cena, coluna, altura ou None = chao)
INIMIGOS = [
    ("Raposa1", "raposa", 29, None), ("Raposa2", "raposa", 54, None), ("Raposa3", "raposa", 74, None),
    ("Raposa4", "raposa", 184, None), ("Raposa5", "raposa", 224, None),
    ("Raposa6", "raposa", 126, None),  # na ladeira: a carroca a derruba
    ("Raposa7", "raposa", 353, None),
    # uma em cada andar da toca
    ("RaposaToca1", "raposa", 277, 9), ("RaposaToca2", "raposa", 280, 5), ("RaposaToca3", "raposa", 275, None),
    ("Cobra1", "cobra", 479, None), ("Cobra2", "cobra", 572, None),
    ("Cobra3", "cobra", 545, None),  # na ilha entre as lamas
]
# (no, bicho, coluna, olha_esquerda, falas): so historia, nunca a solucao
ANIMAIS = [
    ("Porco", "porco", 13, True,
     ["OINC! VAI MESMO ATRÁS|DO REI GAVIÃO?", "QUE CORAGEM! BOA SORTE,|PATO! OINC OINC!"]),
    ("Ovelha", "ovelha", 327, True,
     ["BÉÉÉ... A PONTE CAIU|QUANDO ELE PASSOU.", "SÓ SOBROU O QUE O VENTO|AINDA BALANÇA..."]),
    ("Vaca", "vaca", 452, True,
     ["MUUU... DAQUI PARA A FRENTE|O CHÃO VIRA BREJO", "CUIDE-SE NA LAMA,|PATO. MUUU!"]),
]
PLAYER = (2 * T + 8, pe(0))
SAIDA = (COLS * T - 120, pe(1))

# guardas de caixa (guardas_caixa.py): (no, caixas, alcance, lado). O alcance acaba onde a caixa
# encosta no muro (muro - 8 + 1); em cima dele ela ja nao serve para quem ficou embaixo.
_MURO_4, _MURO_5 = 312 * T, 500 * T
GUARDAS = [
    ("GuardaCaixa1", ["Caixa1"], (300 * T, 0, _MURO_4 - 7 - 300 * T, 576), (290 * T, 0, _MURO_4 - 290 * T, 576)),
    ("GuardaCaixa2", ["Caixa2", "Caixa3"], (470 * T, 0, _MURO_5 - 7 - 470 * T, 576),
     (447 * T, 0, _MURO_5 - 447 * T, 576)),
]
