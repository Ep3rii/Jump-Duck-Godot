"""Trilhas da torre: os corredores e escadas (fase4 a fase7), o poco alto e o topo (fase8 e
fase_final antes da luta) e as lutas contra os chefes. Composicoes originais."""

TORRE = {
    "bpm": 100, "compassos": 16, "acordes": ["Am", "F", "G", "Em", "Am", "Dm", "E", "E"],
    "vozes": [("orgao", "A4/1 C5/1 E5/1 A5/1  F5/2 E5/1 C5/1  D5/1 B4/1 G4/1 B4/1  E5/3 -/1 "
                        "A5/1 G5/1 E5/1 C5/1  D5/1 F5/1 A5/1 F5/1  G#5/1 E5/1 B4/1 G#4/1  E5/2 -/2")],
    "baixo": "oito", "arpejo": False, "bateria": "k...s...k.k.s...",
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
