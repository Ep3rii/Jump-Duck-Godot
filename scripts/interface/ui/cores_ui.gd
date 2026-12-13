class_name CoresUi
extends RefCounted
## Cores dos menus e do HUD, todas da paleta Endesga 32 (a mesma da arte; ver
## tools/arte/pixelkit.py).

## Madeira e pergaminho (menu do mapa da aventura, 2026-12-13; o kit_ui.png tem as mesmas cores,
## tools/arte/revisao_41_kit_madeira.py).
const COL_DARK := Color("3e2731")  # fundo dos paineis e do HUD, sombra do texto
const COL_MID := Color("b86f50")  # botao, moldura dos paineis (madeira)
const COL_LIGHT := Color("e4a672")  # brilho do botao
const COL_HI := Color("e4a672")  # borda de fora dos paineis
const COL_YELLOW := Color("fee761")
const COL_YELLOW_DARK := Color("733e39")
const COL_DIM := Color("8b9bb4")
const COL_HINT := Color("c0cbdc")
const COL_BUBBLE := Color("2ce8f5")  # bolha de folego (miolo)
const COL_BUBBLE_EDGE := Color("0099db")  # contorno da bolha cheia
const COL_BUBBLE_OFF := Color("5a6988")  # anel da bolha vazia
## Escurecimento atras dos menus (o tom mais escuro da paleta).
const COL_ESCURO := Color("181425")
