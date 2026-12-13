"""Os instrumentos das trilhas (forma de onda, ciclo, envoltoria, volume, vibrato)."""
from musica_partes.sintese import Envoltoria

INSTRUMENTOS = {
    "lead": dict(forma="quadrada", ciclo=0.25, env=Envoltoria(0.005, 0.10, 0.65, 0.06), vol=0.22, vibrato=0.004),
    "flauta": dict(forma="triangulo", ciclo=0.5, env=Envoltoria(0.03, 0.10, 0.8, 0.12), vol=0.30, vibrato=0.006),
    "sino": dict(forma="quadrada", ciclo=0.125, env=Envoltoria(0.002, 0.25, 0.0, 0.10), vol=0.16, vibrato=0.0),
    "harmonia": dict(forma="quadrada", ciclo=0.5, env=Envoltoria(0.01, 0.15, 0.45, 0.08), vol=0.10, vibrato=0.0),
    "orgao": dict(forma="quadrada", ciclo=0.5, env=Envoltoria(0.02, 0.05, 0.9, 0.10), vol=0.11, vibrato=0.003),
    "baixo": dict(forma="triangulo", ciclo=0.5, env=Envoltoria(0.004, 0.08, 0.7, 0.04), vol=0.34, vibrato=0.0),
    "arpejo": dict(forma="quadrada", ciclo=0.125, env=Envoltoria(0.002, 0.07, 0.0, 0.03), vol=0.09, vibrato=0.0),
}
