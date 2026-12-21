"""Uma camada de efeito: tom com curva de frequencia (quadrada, triangulo, seno, serra) ou ruido
com filtro passa-baixa, com ataque, queda exponencial, atraso e um tremor de volume opcional (o
que faz um ronco parecer garganta). Os efeitos somam camadas."""
import math
import random

TAXA = 22050


class Camada:
    """forma: quadrada | triangulo | seno | serra | ruido. f0 -> f1 em 'dur' s (curva 'exp' ou 'lin');
    para ruido, f0/f1 sao o corte do filtro. queda: constante de tempo do volume (s).
    tremor: (Hz, profundidade 0..1) do volume. ataque: s ate o volume cheio."""

    def __init__(self, forma, f0, f1, dur, vol, queda=None, atraso=0.0, curva="exp", ciclo=0.5,
                 vibrato=0.0, tremor=None, ataque=0.003):
        self.forma, self.f0, self.f1, self.dur, self.vol = forma, f0, f1, dur, vol
        self.queda, self.atraso, self.curva, self.ciclo, self.vibrato = queda, atraso, curva, ciclo, vibrato
        self.tremor, self.ataque = tremor, ataque

    def freq(self, k):
        if self.curva == "lin":
            return self.f0 + (self.f1 - self.f0) * k
        return self.f0 * (self.f1 / self.f0) ** k

    def ganho(self, t):
        ataque = min(1.0, t / self.ataque)
        fim = min(1.0, (self.dur - t) / 0.015)
        cai = math.exp(-t / self.queda) if self.queda else 1.0
        return max(0.0, ataque * fim * cai) * self.vol * self._treme(t)

    def _treme(self, t):
        if self.tremor is None:
            return 1.0
        hz, fundo = self.tremor
        return 1.0 - fundo * (0.5 + 0.5 * math.sin(2.0 * math.pi * hz * t))


def _onda(forma, fase, ciclo):
    if forma == "quadrada":
        return 1.0 if fase < ciclo else -1.0
    if forma == "triangulo":
        return 4.0 * abs(fase - 0.5) - 1.0
    if forma == "serra":
        return 2.0 * fase - 1.0
    return math.sin(2.0 * math.pi * fase)


def _tom(c):
    n = int(c.dur * TAXA)
    fase, out = 0.0, []
    for i in range(n):
        t = i / TAXA
        f = c.freq(i / n) * (1.0 + c.vibrato * math.sin(2.0 * math.pi * 18.0 * t))
        fase = (fase + f / TAXA) % 1.0
        out.append(_onda(c.forma, fase, c.ciclo) * c.ganho(t))
    return out


def _ruido(c, semente):
    """Ruido branco por um passa-baixa de 1 polo com o corte indo de f0 a f1."""
    rng = random.Random(semente)
    n = int(c.dur * TAXA)
    y, out = 0.0, []
    for i in range(n):
        corte = c.freq(i / n)
        a = 1.0 - math.exp(-2.0 * math.pi * corte / TAXA)
        y += a * (rng.uniform(-1.0, 1.0) - y)
        out.append(y * 1.8 * c.ganho(i / TAXA))
    return out


def mistura(camadas, semente=1):
    """Soma as camadas (cada uma no seu atraso) e limita o pico em 0,9."""
    partes = [(int(c.atraso * TAXA), _ruido(c, semente + k) if c.forma == "ruido" else _tom(c))
              for k, c in enumerate(camadas)]
    total = max(i0 + len(a) for i0, a in partes)
    buf = [0.0] * total
    for i0, amostras in partes:
        for k, a in enumerate(amostras):
            buf[i0 + k] += a
    pico = max(1e-6, max(abs(x) for x in buf))
    return [x * min(1.0, 0.9 / pico) for x in buf]
