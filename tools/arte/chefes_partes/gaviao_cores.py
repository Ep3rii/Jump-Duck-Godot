"""Paleta e medidas do gaviao chefe (Fase final). Cores ja na Endesga 32: corpo e cabeca claros
(#b86f50), asa de perto #733e39, asa de longe #3e2731, contorno de fora #181425. Assim o chefe
tem 3 planos que leem sobre a parede azul escura da torre.
Desenhado DIRETO em 48x48 (1 px = 1 px do jogo) e ampliado 2x para a grade de 96: o reduz2 ve
blocos 2x2 de uma cor so e apenas amostra (com QUADRO_32 de 64 ou de 96, tanto faz).
Gordo e robusto: peito cheio, corpo redondo em degraus, asas largas com as penas em escada."""
from pixelkit.paleta import hexc

G_LADO = 48                    # lado do quadro em px do jogo (QUADRO em scripts/chefes/gaviao_chefe.gd)
G_PIVO = (24, 29)              # centro do corpo / origem do no (PIVO em scripts/chefes/gaviao_chefe.gd)
G_CORPO, G_ASA, G_ASA_LONGE = hexc("b86f50"), hexc("733e39"), hexc("3e2731")
G_BARRIGA, G_BICO = hexc("ead4aa"), hexc("fee761")
G_CAUDA_COR, G_CAUDA_MEIO = hexc("733e39"), hexc("be4a2f")
G_LUZ = hexc("e4a672")         # luz no alto da cabeca, das costas e na ponta das asas
G_CONT, G_CONT_DENTRO = hexc("181425"), hexc("3e2731")
G_PATA, G_PATA_CONT = hexc("feae34"), hexc("be4a2f")
G_BOCA = hexc("e43b44")
# dano acumulativo (scripts/chefes/gaviao_chefe.gd desce uma linha da tira a cada 2 golpes)
G_ROXO, G_ROXO_L = hexc("68386c"), hexc("b55088")   # olho inchado
G_PELE = hexc("e8b796")                               # pele sem pena (falha no pescoco)
# com 5+ golpes as cores ficam apagadas (mesmas rampas, tons mais cinzentos da Endesga 32)
G_APAGADO = {G_CORPO: hexc("c28569"), G_LUZ: hexc("e8b796"), G_BARRIGA: hexc("e8b796"),
             G_CAUDA_MEIO: hexc("733e39"), G_BICO: hexc("feae34")}
G_APAGADO_LEVE = {G_BARRIGA: hexc("e8b796"), G_BICO: hexc("feae34")}  # ja no 1o golpe
G_NIVEIS = 5                   # linhas da tira chefe_gaviao: 0 = inteiro ... 4 = muito machucado
