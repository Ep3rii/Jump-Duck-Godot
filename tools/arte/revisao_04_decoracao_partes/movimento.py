"""Tempo do lote 4: 16 quadros em laco, a onda do laco e o vento que sobe pela planta."""
import math

N = 16
TAU = 2 * math.pi


def onda(q, fase=0.0, voltas=1):
    return math.sin(TAU * (voltas * q / N + fase))


def vento(q, fase, h, amp, atraso=1.1, h2=0.4):
    """Deslocamento (px, float) de uma altura relativa h (0 = presa no chao, 1 = ponta): a onda
    sobe pela planta (a ponta atrasa) e o 2o harmonico quebra a simetria q <-> 8-q."""
    th = TAU * (q / N + fase)
    return amp * (h ** 1.2) * (math.sin(th - atraso * h) + h2 * math.sin(2 * th + 1.3 - atraso * h))
