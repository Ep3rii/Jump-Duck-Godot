"""As animacoes de 16 quadros das aves (voo, ataque, grito, mergulho e bico preso)."""
import math

from inimigos_partes.aguia_poses import aguia_mergulho
from inimigos_partes.ave import POSE_ATAQUE
from inimigos_partes.aves import POSE_PRESA_INICIO
from inimigos_partes.desenho_16 import desloca

# grito (aviso antes do rasante/mergulho): parada no ar, asas erguidas no alto batendo curto
# (so entre "cima" e "meia"), corpo sem subir e descer e o bico bem aberto. Assim o aviso se le
# no sprite, e nao so pelo som e pelo pisca.
GRITO_ASA = [0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1]
GRITO_DY = [0, 0, 0, 0, -2, -2, 0, 0, 0, 0, 0, 0, -2, -2, 0, 0]  # 1 px de "pulo" no grito


def grito16(fn):
    """16 quadros de grito da ave fn(pose, grito=True)."""
    return [desloca(fn(GRITO_ASA[i], grito=True), 0, 2 + GRITO_DY[i]) for i in range(16)]


def mergulho16():
    """16 quadros de mergulho da aguia: o corpo treme 1 px (so para a direita e para baixo, a
    cauda encosta na borda esquerda do quadro) e as penas da cauda e da asa batem ao vento."""
    return [desloca(aguia_mergulho(i), (0, 2, 2, 0)[(i // 4) % 4], (0, 0, 2, 2)[i % 4]) for i in range(16)]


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


def presa16(fn):
    """16 quadros de bico preso (pose 7..22 da ave: cabeca para baixo, bico enfiado no chao,
    cauda para cima, asas batendo para se soltar)."""
    return [fn(POSE_PRESA_INICIO + i) for i in range(16)]
