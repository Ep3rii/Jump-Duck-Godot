"""Monta uma trilha em laco: as vozes escritas, o baixo e o arpejo tirados dos acordes e a
bateria, somados num buffer do tamanho exato do laco (o que passa do fim volta para o comeco:
o laco emenda sem estalo)."""
import itertools

from musica_partes.instrumentos import INSTRUMENTOS
from musica_partes.notacao import acorde, freq, sequencia
from musica_partes.sintese import TAXA, bumbo, nota, ruido

BATIDAS_POR_COMPASSO = 4
PASSOS_POR_COMPASSO = 16


class Mixer:
    """Buffer circular de 'total' amostras."""

    def __init__(self, total):
        self.buf = [0.0] * total

    def soma(self, amostras, inicio_s, vol):
        n = len(self.buf)
        i0 = int(round(inicio_s * TAXA))
        for k, a in enumerate(amostras):
            self.buf[(i0 + k) % n] += a * vol


def _toca(mx, instrumento, numero_midi, inicio_s, dur_s):
    ins = INSTRUMENTOS[instrumento]
    amostras = nota(freq(numero_midi), dur_s * 0.92, ins["forma"], ins["env"], ins["ciclo"], ins["vibrato"])
    mx.soma(amostras, inicio_s, ins["vol"])


def _voz(mx, instrumento, texto, seg, total_batidas):
    """A voz escrita repetida ate encher o laco (musica.py confere que ela cabe inteira)."""
    eventos = [e for e in sequencia(texto) if e[0] is not None]
    tamanho = sum(d for _, _, d in sequencia(texto))
    voltas = int(round(total_batidas / tamanho))
    for volta, (numero, ini, dur) in itertools.product(range(voltas), eventos):
        _toca(mx, instrumento, numero, (volta * tamanho + ini) * seg, dur * seg)


def _notas_do_acorde(nome, oitava):
    raiz, intervalos = acorde(nome)
    base = 12 * (oitava + 1) + raiz
    return [base + i for i in intervalos]


def _baixo(mx, trilha, seg):
    estilo = trilha.get("baixo")
    if not estilo:
        return
    passo = {"oito": 0.5, "quatro": 1.0, "longo": 4.0}[estilo]
    for c, nome in enumerate(trilha["acordes_por_compasso"]):
        raiz = _notas_do_acorde(nome, trilha.get("oitava_baixo", 2))[0]
        for k in range(int(BATIDAS_POR_COMPASSO / passo)):
            numero = raiz + (7 if estilo == "oito" and k % 4 == 3 else 0)
            _toca(mx, "baixo", numero, (c * BATIDAS_POR_COMPASSO + k * passo) * seg, passo * seg)


def _arpejo(mx, trilha, seg):
    if not trilha.get("arpejo"):
        return
    for c, nome in enumerate(trilha["acordes_por_compasso"]):
        notas = _notas_do_acorde(nome, trilha.get("oitava_arpejo", 4))
        ordem = notas + [notas[0] + 12] + notas[1:][::-1]
        for k in range(8):
            _toca(mx, "arpejo", ordem[k % len(ordem)], (c * BATIDAS_POR_COMPASSO + k * 0.5) * seg, 0.5 * seg)


def _bateria(mx, trilha, seg):
    padrao = trilha.get("bateria", "").replace(" ", "")
    if not padrao:
        return
    passo = BATIDAS_POR_COMPASSO * seg / PASSOS_POR_COMPASSO
    sons = {"k": (bumbo(), 0.45), "s": (ruido(0.14, 0.05, 7), 0.20), "h": (ruido(0.04, 0.012, 3), 0.07)}
    batidas = [(k, letra) for k, letra in enumerate(padrao) if letra in sons]
    for c, (k, letra) in itertools.product(range(trilha["compassos"]), batidas):
        amostras, vol = sons[letra]
        mx.soma(amostras, (c * PASSOS_POR_COMPASSO + k) * passo, vol)


def _masteriza(buf, pico_final):
    """Satura de leve (x / (1 + |x|)) e normaliza o pico em pico_final."""
    sat = [x / (1.0 + abs(x)) for x in buf]
    pico = max(1e-6, max(abs(x) for x in sat))
    return [x * pico_final / pico for x in sat]


def renderiza(trilha):
    """Amostras (float -1..1) do laco inteiro da trilha."""
    seg = 60.0 / trilha["bpm"]
    total_batidas = trilha["compassos"] * BATIDAS_POR_COMPASSO
    acordes = trilha["acordes"]
    trilha = dict(trilha, acordes_por_compasso=[acordes[c % len(acordes)] for c in range(trilha["compassos"])])
    mx = Mixer(int(round(total_batidas * seg * TAXA)))
    for instrumento, texto in trilha["vozes"]:
        _voz(mx, instrumento, texto, seg, total_batidas)
    _baixo(mx, trilha, seg)
    _arpejo(mx, trilha, seg)
    _bateria(mx, trilha, seg)
    return _masteriza(mx.buf, trilha.get("pico", 0.8))
