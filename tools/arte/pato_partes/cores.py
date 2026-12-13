"""Cores do pato na grade de 32 (antes da reducao para 16 e da troca pela Endesga 32)."""
OUTLINE = (99, 99, 99, 255)
WHITE = (255, 255, 255, 255)
GRAY = (226, 226, 226, 255)          # cinza-claro do corpo (sombra)

YELLOW = (255, 255, 0, 255)
YELLOW_DARK = (255, 242, 0, 255)
YELLOW_BACK = (232, 214, 0, 255)  # pe de tras um pouco mais escuro (profundidade)
FEET_COLORS = {YELLOW, YELLOW_DARK, YELLOW_BACK, (255, 242, 0, 255)}

WING_LIGHT = (240, 240, 240, 255)   # parte de baixo da asa (quase branco)
WING_SHADOW = GRAY                  # sombra no corpo embaixo da asa (o cinza-claro do pato)
# brancos do corpo; o tom de baixo da asa conta como branco na limpeza do contorno
WHITE_SET = {WHITE, GRAY, WING_LIGHT}

VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
