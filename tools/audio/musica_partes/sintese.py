"""Osciladores e envoltorias do chip: quadrada com ciclo ajustavel, triangulo, ruido e o
bumbo (seno que cai de tom). Tudo em listas de float, sem numpy."""
import math
import random

TAXA = 22050


class Envoltoria:
    """Ataque, queda, sustentacao (0..1) e soltura, em segundos."""

    def __init__(self, ataque, queda, sustenta, solta):
        self.ataque, self.queda, self.sustenta, self.solta = ataque, queda, sustenta, solta

    def ganho(self, t, dur):
        if t < self.ataque:
            return t / self.ataque
        if t < dur:
            k = min(1.0, (t - self.ataque) / max(self.queda, 1e-6))
            return 1.0 - (1.0 - self.sustenta) * k
        fim = 1.0 - (1.0 - self.sustenta) * min(1.0, (dur - self.ataque) / max(self.queda, 1e-6))
        return max(0.0, fim * (1.0 - (t - dur) / self.solta))


def _onda(forma, fase, ciclo):
    if forma == "quadrada":
        return 1.0 if fase < ciclo else -1.0
    if forma == "triangulo":
        return 4.0 * fase - 1.0 if fase < 0.5 else 3.0 - 4.0 * fase
    return math.sin(2.0 * math.pi * fase)


def nota(f, dur, forma, env, ciclo=0.5, vibrato=0.0):
    """Amostras de uma nota de 'dur' s (mais a soltura) na frequencia f."""
    n = int((dur + env.solta) * TAXA)
    fase, out = 0.0, []
    for i in range(n):
        t = i / TAXA
        fv = f * (1.0 + vibrato * math.sin(2.0 * math.pi * 5.5 * t) * min(1.0, t * 3.0))
        fase = (fase + fv / TAXA) % 1.0
        out.append(_onda(forma, fase, ciclo) * env.ganho(t, dur))
    return out


def ruido(dur, cai, semente):
    """Ruido branco que some em 'cai' s (caixa, chimbal)."""
    rng = random.Random(semente)
    n = int(dur * TAXA)
    return [rng.uniform(-1.0, 1.0) * math.exp(-(i / TAXA) / cai) for i in range(n)]


def bumbo(dur=0.18):
    n = int(dur * TAXA)
    fase, out = 0.0, []
    for i in range(n):
        t = i / TAXA
        fase += (45.0 + 110.0 * math.exp(-t * 30.0)) / TAXA
        out.append(math.sin(2.0 * math.pi * fase) * math.exp(-t * 14.0))
    return out
