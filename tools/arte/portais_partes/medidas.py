"""Medidas dos portais (16 quadros de 64x64) e o seno do laco da animacao."""
import math

N = 16          # quadros por animacao (a exigencia e 15 ou mais)
W = H = 64      # tamanho de cada quadro
TAU = 2 * math.pi
VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def onda(t, fase=0.0, voltas=1):
    """Seno do laco: t vai de 0 a 1 ao longo dos 16 quadros."""
    return math.sin(TAU * (voltas * t + fase))
