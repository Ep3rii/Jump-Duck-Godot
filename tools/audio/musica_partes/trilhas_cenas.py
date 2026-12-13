"""Trilhas das cutscenes: a inicial (manha na fazenda) e a final (por do sol no topo da torre,
que segue nos creditos). Calmas, sem bateria. Composicoes originais."""

INICIAL = {
    "bpm": 88, "compassos": 16, "acordes": ["F", "C", "Dm", "Bb", "F", "C", "Bb", "C"],
    "vozes": [("flauta", "A4/1 C5/1 F5/2  E5/1 D5/1 C5/2  D5/1 F5/1 A5/1 G5/1  F5/3 -/1 "
                         "C5/1 F5/1 A5/1 C6/1  Bb5/1 A5/1 G5/2  F5/1 D5/1 Bb4/1 D5/1  C5/3 -/1")],
    "baixo": "quatro", "arpejo": True,
}

FINAL = {
    "bpm": 80, "compassos": 16, "acordes": ["C", "Em", "F", "C", "Am", "F", "G", "C"],
    "vozes": [("flauta", "G5/2 E5/1 C5/1  B4/1 E5/1 G5/2  A5/1.5 G5/.5 F5/1 A5/1  G5/3 -/1 "
                         "E5/1 A5/1 C6/1 B5/1  A5/1 F5/1 C5/2  D5/1 G5/1 B5/1 D6/1  C6/3 -/1")],
    "baixo": "longo", "arpejo": True,
}
