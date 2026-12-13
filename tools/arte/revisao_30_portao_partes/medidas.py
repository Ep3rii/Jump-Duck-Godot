"""Medidas do portao do topo (quadro 48x64) e o vao do arco (onde ficam as folhas e o corredor)."""
import math

N = 16
W, H = 48, 64
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

CX, CY = 24.0, 24.0       # centro do arco (em coordenadas de centro de pixel)
RI = 17.6                 # raio de dentro: o vao vai de x 6 a 41 e o topo do arco fica em y 6
VAO_X0, VAO_X1 = 6, 41
SEAM = 24                 # 1a coluna da folha direita (esquerda 6..23, direita 24..41)
CHAO = H - 1              # soleira (linha escura no pe)


def no_vao(x, y):
    if not (VAO_X0 <= x <= VAO_X1) or y >= CHAO:
        return False
    if y + 0.5 >= CY:
        return True
    return math.hypot(x + 0.5 - CX, y + 0.5 - CY) <= RI


VAO = {(x, y) for x in range(W) for y in range(H) if no_vao(x, y)}
