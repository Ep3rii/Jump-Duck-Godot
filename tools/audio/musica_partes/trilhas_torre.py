"""Trilhas da torre: a sala do trono (fase5) com o tema da torre, a variacao calma do corredor
(fase4) e a tensa da escadaria e do vento (fase6 e fase7), o poco alto e o topo (fase8 e
fase_final antes da luta) e as lutas contra os chefes. Composicoes originais.

A luta tem 3 camadas do MESMO tamanho (bpm e compassos iguais) que tocam juntas e emendam juntas:
CHEFE sempre; CHEFE_2 entra na segunda fase de vida e CHEFE_3 na ultima (o jogo so mexe no volume
de cada uma, scripts/nucleo/game/camadas_luta.gd). "pico" mais baixo nelas: a soma nao estoura."""

TORRE = {
    "bpm": 100, "compassos": 16, "acordes": ["Am", "F", "G", "Em", "Am", "Dm", "E", "E"],
    "vozes": [("orgao", "A4/1 C5/1 E5/1 A5/1  F5/2 E5/1 C5/1  D5/1 B4/1 G4/1 B4/1  E5/3 -/1 "
                        "A5/1 G5/1 E5/1 C5/1  D5/1 F5/1 A5/1 F5/1  G#5/1 E5/1 B4/1 G#4/1  E5/2 -/2")],
    "baixo": "oito", "arpejo": False, "bateria": "k...s...k.k.s...",
}

# O mesmo caminho de acordes da torre, devagar: flauta sozinha, baixo longo e sem bateria.
TORRE_CALMA = {
    "bpm": 84, "compassos": 16, "acordes": ["Am", "F", "G", "Em", "Am", "Dm", "E", "E"],
    "vozes": [("flauta", "E5/3 -/1  C5/2 A4/2  B4/3 -/1  G4/2 E4/2  A4/1 C5/1 E5/2  D5/2 F5/2  E5/3 -/1  B4/3 -/1")],
    "baixo": "longo", "arpejo": True, "oitava_arpejo": 4,
}

# Correndo: o motivo da torre em notas curtas, meio tom apertado (E - D#, Bb) e bateria cheia.
TORRE_TENSA = {
    "bpm": 124, "compassos": 16, "acordes": ["Am", "Am", "F", "E", "Am", "Dm", "Bb", "E"],
    "vozes": [("orgao", "A4/.5 A4/.5 C5/.5 A4/.5 E5/1 D#5/1  E5/.5 C5/.5 A4/1 -/1 E5/1  F5/1 C5/.5 F5/.5 A5/1 G5/1 "
                        "G#5/2 E5/1 -/1  A5/1 E5/.5 C5/.5 A4/1 C5/1  D5/1 F5/1 A5/.5 G5/.5 F5/1 "
                        "F5/1 D5/1 Bb4/1 D5/1  E5/2 G#4/1 B4/1")],
    "baixo": "oito", "arpejo": True, "oitava_arpejo": 3, "bateria": "k..hs..hk.khs..h",
}

POCO = {
    "bpm": 132, "compassos": 16, "acordes": ["Em", "C", "G", "D", "Em", "C", "D", "B"],
    "vozes": [("lead", "E5/.5 G5/.5 B5/1 E5/1 B4/1  C5/.5 E5/.5 G5/1 C6/2  B5/1 A5/1 G5/1 D5/1 "
                       "F#5/2 A5/2  G5/1 F#5/1 E5/1 B4/1  C5/1 E5/1 G5/1 E5/1  D5/1 F#5/1 A5/1 D6/1 "
                       "D#6/2 B5/2")],
    "baixo": "oito", "arpejo": True, "bateria": "k.hhs.h.k.hhs.h.",
}

CHEFE = {
    "bpm": 152, "compassos": 16, "acordes": ["Cm", "Ab", "Bb", "G", "Cm", "Ab", "Fm", "G"],
    "vozes": [("lead", "C5/.5 C5/.5 Eb5/.5 G5/.5 C6/1 G5/1  Ab5/1 G5/.5 F5/.5 Eb5/2 "
                       "D5/.5 F5/.5 Bb5/1 F5/1 D5/1  B4/1 D5/1 G5/1 F5/1  Eb5/1 G5/1 C6/1 Bb5/1 "
                       "Ab5/1 Eb5/1 C5/1 Eb5/1  F5/1 Ab5/1 C6/1 Ab5/1  G5/1 B5/1 D6/2")],
    "baixo": "oito", "arpejo": True, "bateria": "k.h.s.hkk.h.s.h.",
}


def _por_compasso(notas, ritmo):
    """O ritmo ("X/.5 -/.5 ...") repetido num compasso para cada nota, no lugar do X."""
    return "  ".join(ritmo.replace("X", nota) for nota in notas)


_ATAQUE = "X/.5 -/.5 X/.5 X/.5 -/1 X/1"
# Fase de vida 2: orgao em quintas marcando o contratempo e mais bumbo.
CHEFE_2 = {
    "bpm": 152, "compassos": 16, "acordes": CHEFE["acordes"], "pico": 0.42,
    "vozes": [("orgao", _por_compasso(["C4", "Ab3", "Bb3", "G3", "C4", "Ab3", "F3", "G3"], _ATAQUE)),
              ("orgao", _por_compasso(["G4", "Eb4", "F4", "D4", "G4", "Eb4", "C4", "D4"], _ATAQUE))],
    "bateria": "..k...k...k.k.k.",
}
# Ultima fase: sinos correndo nos acordes, uma voz aguda que responde ao tema e caixa rufando.
CHEFE_3 = {
    "bpm": 152, "compassos": 16, "acordes": CHEFE["acordes"], "pico": 0.40,
    "vozes": [("sino", "C6/.5 G5/.5 Eb5/.5 G5/.5 C6/.5 G5/.5 Eb5/.5 G5/.5  C6/.5 Ab5/.5 Eb5/.5 Ab5/.5 C6/.5 Ab5/.5 Eb5/.5 Ab5/.5 "
                       "D6/.5 Bb5/.5 F5/.5 Bb5/.5 D6/.5 Bb5/.5 F5/.5 Bb5/.5  D6/.5 B5/.5 G5/.5 B5/.5 D6/.5 B5/.5 G5/.5 B5/.5 "
                       "C6/.5 G5/.5 Eb5/.5 G5/.5 C6/.5 G5/.5 Eb5/.5 G5/.5  C6/.5 Ab5/.5 Eb5/.5 Ab5/.5 C6/.5 Ab5/.5 Eb5/.5 Ab5/.5 "
                       "C6/.5 Ab5/.5 F5/.5 Ab5/.5 C6/.5 Ab5/.5 F5/.5 Ab5/.5  D6/.5 B5/.5 G5/.5 B5/.5 D6/.5 B5/.5 G5/.5 B5/.5"),
              ("lead", "-/2 G5/1 Eb5/1  -/2 Eb5/1 C5/1  -/2 F5/1 D5/1  -/2 D5/.5 F5/.5 G5/1 "
                       "-/2 Eb5/1 G5/1  -/2 Ab5/1 Eb5/1  -/2 C5/1 F5/1  -/1 D5/1 F5/1 B4/1")],
    "bateria": "hhshhhshhhshssss",
}
