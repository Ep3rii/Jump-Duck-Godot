"""Fontes do som ambiente, desenhadas num buffer circular (o laco emenda): vento (ruido filtrado
com o volume e o corte subindo e descendo devagar), piados, coaxos, grilos e gotas."""
import math
import random

TAXA = 22050


class Laco:
    def __init__(self, segundos):
        self.buf = [0.0] * int(segundos * TAXA)

    def soma(self, i0, amostras, vol):
        n = len(self.buf)
        for k, a in enumerate(amostras):
            self.buf[(i0 + k) % n] += a * vol

    def segundos(self):
        return len(self.buf) / TAXA


def vento(laco, corte_min, corte_max, ciclos, vol, semente):
    """Ruido por passa-baixa cujo corte e volume ondulam 'ciclos' vezes no laco (emenda)."""
    rng = random.Random(semente)
    n = len(laco.buf)
    y = 0.0
    for i in range(n):
        onda = 0.5 - 0.5 * math.cos(2.0 * math.pi * ciclos * i / n)
        corte = corte_min + (corte_max - corte_min) * onda
        a = 1.0 - math.exp(-2.0 * math.pi * corte / TAXA)
        y += a * (rng.uniform(-1.0, 1.0) - y)
        laco.buf[i] += y * vol * (0.35 + 0.65 * onda)


def _seno_varrido(f0, f1, dur, queda):
    n = int(dur * TAXA)
    fase, out = 0.0, []
    for i in range(n):
        f = f0 + (f1 - f0) * i / n
        fase = (fase + f / TAXA) % 1.0
        out.append(math.sin(2.0 * math.pi * fase) * min(1.0, i / 60.0) * math.exp(-(i / TAXA) / queda))
    return out


def piado(laco, t, rng, vol):
    """Passarinho: 2 a 4 notas curtas que sobem."""
    base = rng.uniform(2600.0, 3600.0)
    for k in range(rng.randint(2, 4)):
        f = base * rng.uniform(0.95, 1.15)
        laco.soma(int((t + k * 0.09) * TAXA), _seno_varrido(f, f * 1.25, 0.06, 0.03), vol)


def coaxo(laco, t, rng, vol):
    """Sapo: quadrada grave pulsando (cra-cra)."""
    f = rng.uniform(95.0, 140.0)
    for k in range(2):
        n = int(0.11 * TAXA)
        amostras = [(1.0 if (i * f / TAXA) % 1.0 < 0.3 else -1.0) * math.sin(math.pi * i / n) for i in range(n)]
        laco.soma(int((t + k * 0.16) * TAXA), amostras, vol)


def grilo(laco, t, rng, vol):
    """Grilo: 3 pulsos agudos rapidos."""
    f = rng.uniform(4200.0, 4800.0)
    for k in range(3):
        laco.soma(int((t + k * 0.045) * TAXA), _seno_varrido(f, f, 0.025, 0.012), vol)


def gota(laco, t, rng, vol):
    """Goteira na pedra, com 2 ecos mais fracos."""
    f = rng.uniform(900.0, 1300.0)
    som = _seno_varrido(f * 1.4, f * 0.8, 0.08, 0.025)
    for k, eco in enumerate((1.0, 0.35, 0.15)):
        laco.soma(int((t + k * 0.21) * TAXA), som, vol * eco)


def espalha(laco, fonte, quantos, vol, semente):
    """'quantos' eventos da fonte em tempos sorteados ao longo do laco."""
    rng = random.Random(semente)
    for _ in range(quantos):
        fonte(laco, rng.uniform(0.0, laco.segundos()), rng, vol)
