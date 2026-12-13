"""Cores dos objetos das fases: as da Endesga 32 usadas no desenho direto em 16x16 (prefixo E_)
e o ouro da grade de 32 do brilho de coletar."""
from pixelkit.paleta import hexc

# grade de 32 (o brilho ainda e desenhado nela)
OURO, OURO_L = hexc("ffd23f"), hexc("fff0a0")

# As pecas desenhadas JA em pixels do jogo (16 px por bloco) usam as cores exatas da Endesga 32
# e sao entregues ampliadas 2x (blocos 2x2 de uma cor so). Assim o reduz2() do pixelkit so
# amostra (nao refaz o contorno nem apaga detalhe de 1 px) e a paleta() nao muda nenhuma cor.
E_CONT = hexc("3e2731")      # contorno da madeira / tinta escura
E_MAD_S = hexc("733e39")
E_MAD = hexc("b86f50")
E_MAD_L = hexc("d77643")
E_FERRO_ESC = hexc("262b44")
E_PEDRA_ESC = hexc("3a4466")
E_PEDRA_S = hexc("5a6988")
E_PEDRA = hexc("8b9bb4")
E_PEDRA_L = hexc("c0cbdc")
E_OURO_L = hexc("fee761")
E_OURO = hexc("feae34")
E_OURO_ESC = hexc("be4a2f")
E_VERM_L = hexc("f6757a")
E_VERM = hexc("e43b44")
E_VERM_S = hexc("a22633")
E_VERDE_L = hexc("63c74d")
E_VERDE = hexc("3e8948")
E_VERDE_ESC = hexc("265c42")
E_BRANCO = hexc("ffffff")
# barranco do portao da fazenda: as cores do tileset_grama
E_GRAMA, E_GRAMA_S, E_GRAMA_ESC = hexc("63c74d"), hexc("3e8948"), hexc("265c42")
E_TERRA, E_TERRA_S = hexc("b86f50"), hexc("733e39")
