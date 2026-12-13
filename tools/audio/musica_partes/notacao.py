"""Notacao das trilhas: notas ("C5", "F#4", "Bb3"), acordes ("Am", "G7", "Fmaj7", "Bdim",
"Dsus4") e sequencias de "nota/duracao" em batidas ("E5/1 -/.5 G5/.5"; "-" e pausa)."""

NOTAS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
QUALIDADES = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10),
              "maj7": (0, 4, 7, 11), "dim": (0, 3, 6), "sus4": (0, 5, 7), "5": (0, 7)}


def _classe(nome):
    """'F#' -> 6, 'Bb' -> 10 (classe da nota, 0..11)."""
    base = NOTAS[nome[0]]
    for acidente in nome[1:]:
        base += 1 if acidente == "#" else -1
    return base % 12


def midi(nota):
    """'A4' -> 69. A oitava e o ultimo caractere."""
    return 12 * (int(nota[-1]) + 1) + _classe(nota[:-1])


def freq(numero_midi):
    return 440.0 * 2.0 ** ((numero_midi - 69) / 12.0)


def acorde(nome):
    """'Am' -> (classe da raiz, intervalos). A raiz sao 1 ou 2 letras (C, F#, Bb)."""
    n = 2 if len(nome) > 1 and nome[1] in "#b" else 1
    return _classe(nome[:n]), QUALIDADES[nome[n:]]


def sequencia(texto):
    """'E5/1 -/.5' -> [(midi ou None, inicio, duracao)] em batidas."""
    eventos, t = [], 0.0
    for token in texto.split():
        nota, dur = token.split("/")
        d = float(dur)
        eventos.append((None if nota == "-" else midi(nota), t, d))
        t += d
    return eventos
