"""Cores proprias das pecas do cenario.py (as outras vem da base de estilo, estilo.P)."""
from pixelkit.paleta import hexc

from estilo import P

# Contorno da copa no verde mais escuro (#193c3e), como o arbusto e as copas do morro de perto:
# com #265c42 a borda direita da copa (sombra #3e8948, a cor do morro de longe) sumia no fundo e,
# com a arvore cortada pela beira da tela, sobrava so um arco solto (captura 16)
CONTORNO_COPA = hexc("193c3e")
ESC_MADEIRA = {"tronco": P["contorno_madeira"], "copa": CONTORNO_COPA}

# o arbusto fica na frente do morro de perto (verde #63c74d): o miolo e um verde mais escuro
# da Endesga e o verde do morro so aparece como brilho no alto a esquerda
ARB = hexc("3e8948")
ARB_SOMBRA = hexc("265c42")
ARB_LUZ = hexc("63c74d")
ARB_CONTORNO = hexc("193c3e")
