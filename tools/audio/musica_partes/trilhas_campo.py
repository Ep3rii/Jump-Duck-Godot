"""Trilhas ao ar livre: menu, fazenda (tutorial), caminho (fase1) e brejo (fase2 e fase3).
Composicoes originais: 8 compassos de melodia (4 batidas cada) que o laco de 16 repete."""

MENU = {
    "bpm": 120, "compassos": 16, "acordes": ["C", "Am", "F", "G"],
    "vozes": [("lead", "E5/1 G5/1 C6/1 G5/1  A5/1.5 G5/.5 E5/2  F5/1 A5/1 C6/1 A5/1  G5/3 -/1 "
                       "E5/.5 F5/.5 G5/1 E5/1 C5/1  A4/1 C5/1 E5/2  D5/1 F5/1 A5/1 G5/1  G5/1 B4/1 C5/2")],
    "baixo": "oito", "arpejo": True, "bateria": "k.h.s.h.k.h.s.h.",
}

FAZENDA = {
    "bpm": 104, "compassos": 16, "acordes": ["G", "C", "G", "D", "Em", "C", "D", "G"],
    "vozes": [("flauta", "D5/1 B4/.5 D5/.5 G5/2  E5/1 G5/1 E5/1 C5/1  D5/1 B4/1 G4/1 B4/1  A4/3 -/1 "
                         "B4/1 E5/1 G5/1 E5/1  C5/.5 E5/.5 G5/1 A5/2  F#5/1 E5/1 D5/1 A4/1  G4/3 -/1")],
    "baixo": "quatro", "arpejo": False, "bateria": "k...h...s...h...",
}

CAMINHO = {
    "bpm": 126, "compassos": 16, "acordes": ["D", "A", "Bm", "G", "D", "A", "G", "A"],
    "vozes": [("lead", "F#5/.5 A5/.5 D6/1 A5/1 F#5/1  E5/1 C#5/1 E5/1 A5/1  B5/1.5 A5/.5 F#5/1 D5/1 "
                       "G5/1 B5/1 A5/2  F#5/1 D5/1 A4/1 D5/1  E5/.5 F#5/.5 G5/1 E5/1 C#5/1 "
                       "D5/1 E5/1 F#5/1 G5/1  A5/2 E5/1 -/1")],
    "baixo": "oito", "arpejo": True, "bateria": "k.h.s.h.k.k.s.h.",
}

BREJO = {
    "bpm": 92, "compassos": 16, "acordes": ["Dm", "C", "Dm", "Am", "Bb", "C", "Dm", "A"],
    "vozes": [("flauta", "A4/1.5 D5/.5 F5/2  E5/1 C5/1 G4/2  D5/1 F5/1 A5/1 G5/1  E5/3 -/1 "
                         "F5/1 D5/1 Bb4/2  C5/1 E5/1 G5/2  F5/1 E5/1 D5/1 C5/1  C#5/3 -/1")],
    "baixo": "longo", "arpejo": True, "oitava_arpejo": 5, "bateria": "k.......h...s...",
}
