"""As animacoes de 16 quadros das aves (voo, ataque e grito)."""
import math

from inimigos_partes.ave import POSE_ATAQUE
from inimigos_partes.desenho_16 import desloca

# grito (aviso antes do rasante): parada no ar, asas erguidas no alto batendo curto
# (so entre "cima" e "meia"), corpo sem subir e descer e o bico bem aberto. Assim o aviso se le
# no sprite, e nao so pelo som e pelo pisca.
GRITO_ASA = [0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1]
GRITO_DY = [0, 0, 0, 0, -2, -2, 0, 0, 0, 0, 0, 0, -2, -2, 0, 0]  # 1 px de "pulo" no grito


def grito16(fn):
    """16 quadros de grito da ave fn(pose, grito=True)."""
    return [desloca(fn(GRITO_ASA[i], grito=True), 0, 2 + GRITO_DY[i]) for i in range(16)]


def voo16(fn):
    """16 quadros de voo: a asa passa pelas 6 poses e o corpo desce 1 px (em 16x16) com a asa
    no alto e sobe quando ela bate para baixo."""
    out = []
    for i in range(16):
        pose = int(i * 6 / 16)
        # o corpo sobe e desce um pouco atrasado em relacao a asa (gera as poses intermediarias)
        dy = 2 * int(round(math.cos(2 * math.pi * (i - 3) / 16.0)))
        out.append(desloca(fn(pose), 0, dy))
    return out


def ataque16(fn):
    """16 quadros de rasante/mergulho: asas fechadas, o corpo treme 1 px para cima e para baixo."""
    return [desloca(fn(POSE_ATAQUE), (0, 2, 2, 0)[(i // 4) % 4], (0, 0, 2, 2, 0, 0, -2, -2)[i % 8])
            for i in range(16)]
