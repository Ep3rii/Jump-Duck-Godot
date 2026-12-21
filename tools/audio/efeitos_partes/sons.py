"""Receitas dos efeitos (os mesmos nomes de scripts/nucleo/sfx.gd RECEITAS): camadas e o nivel
final (pico) de cada um. Mais ricos que a sintese do jogo: tom com curva, ruido filtrado,
corpo grave no impacto e brilho nos itens."""
from efeitos_partes.camadas import Camada as C
from efeitos_partes.sons_chefes import VOZES
from efeitos_partes.sons_passos import PASSOS
from efeitos_partes.sons_torre import TORRE


def _arpejo(notas, passo, dur_final, forma="triangulo", vol=1.0, ciclo=0.5):
    """Notas em sequencia (passo s entre elas); a ultima soa dur_final s e cai devagar."""
    out = []
    for k, f in enumerate(notas):
        ultima = k == len(notas) - 1
        out.append(C(forma, f, f, dur_final if ultima else passo, vol, queda=0.15 if ultima else None,
                     atraso=k * passo, ciclo=ciclo, vibrato=0.006 if ultima else 0.0))
    return out


SONS = {
    "jump": (0.30, [C("quadrada", 260, 620, 0.12, 1.0, queda=0.08, ciclo=0.25),
                    C("seno", 520, 1240, 0.08, 0.4, queda=0.05)]),
    "flower": (0.30, _arpejo([1319, 1760, 2637], 0.05, 0.25)
               + [C("quadrada", 2637, 2637, 0.2, 0.25, queda=0.05, atraso=0.1, ciclo=0.125)]),
    "stomp": (0.42, [C("quadrada", 360, 80, 0.12, 1.0, queda=0.06), C("ruido", 3000, 400, 0.08, 0.8, queda=0.03),
                     C("seno", 120, 50, 0.15, 0.9, queda=0.07)]),
    "hurt": (0.38, [C("quadrada", 620, 140, 0.25, 1.0, queda=0.12, vibrato=0.08),
                    C("ruido", 4000, 800, 0.15, 0.6, queda=0.05)]),
    "death": (0.45, _arpejo([523, 392], 0.12, 0.12) + [C("triangulo", 330, 110, 0.5, 1.0, queda=0.3, atraso=0.24,
                                                         vibrato=0.03)]),
    "checkpoint": (0.28, _arpejo([523, 659, 784], 0.08, 0.2, forma="quadrada", ciclo=0.25)
                   + [C("triangulo", 262, 392, 0.3, 0.5, queda=0.15)]),
    "life": (0.40, _arpejo([784, 988, 1319, 1568], 0.06, 0.3)),
    "complete": (0.30, _arpejo([523, 659, 784, 1047], 0.1, 0.4, forma="quadrada", ciclo=0.25)
                 + [C("triangulo", 262, 262, 0.7, 0.7, queda=0.4)]),
    "select": (0.16, [C("quadrada", 880, 880, 0.035, 1.0, queda=0.02, ciclo=0.25)]),
    "confirm": (0.22, _arpejo([660, 990], 0.05, 0.08, forma="quadrada", ciclo=0.25)),
    "back": (0.20, _arpejo([740, 494], 0.045, 0.07, forma="quadrada", ciclo=0.25)),
    "denied": (0.24, [C("quadrada", 220, 150, 0.14, 1.0, queda=0.1), C("quadrada", 233, 160, 0.14, 0.6)]),
    "pickup": (0.35, [C("triangulo", 400, 700, 0.07, 1.0), C("ruido", 2000, 2000, 0.03, 0.3)]),
    "throw": (0.28, [C("ruido", 3000, 600, 0.14, 1.0, queda=0.06), C("quadrada", 700, 250, 0.1, 0.4, ciclo=0.125)]),
    "thud": (0.45, [C("seno", 140, 55, 0.14, 1.0, queda=0.05), C("ruido", 900, 200, 0.08, 0.7, queda=0.03)]),
    "plate": (0.20, [C("ruido", 3000, 3000, 0.02, 0.6), C("quadrada", 220, 220, 0.04, 1.0),
                     C("quadrada", 330, 330, 0.06, 1.0, atraso=0.04)]),
    "door": (0.32, [C("ruido", 600, 150, 0.35, 1.0, queda=0.2), C("quadrada", 110, 85, 0.3, 0.5, queda=0.15),
                    C("seno", 70, 50, 0.3, 0.6)]),
    "splash": (0.32, [C("ruido", 5000, 700, 0.35, 1.0, queda=0.12),
                      C("ruido", 1200, 300, 0.25, 0.6, atraso=0.05, queda=0.1), C("seno", 300, 120, 0.1, 0.3)]),
    "dive": (0.30, [C("seno", 500, 250, 0.14, 1.0, queda=0.08), C("seno", 900, 1400, 0.04, 0.5, atraso=0.05),
                    C("seno", 700, 1100, 0.04, 0.4, atraso=0.1)]),
    "bite": (0.42, [C("ruido", 2500, 300, 0.06, 1.0, queda=0.02),
                    C("quadrada", 180, 90, 0.09, 0.8, queda=0.05, atraso=0.02), C("seno", 80, 60, 0.08, 0.6)]),
    "key": (0.40, _arpejo([1319, 1760, 2637], 0.06, 0.22) + [C("ruido", 8000, 8000, 0.1, 0.2, atraso=0.12)]),
    "unlock": (0.26, [C("ruido", 3000, 3000, 0.03, 1.0), C("quadrada", 300, 200, 0.05, 0.6, atraso=0.03),
                      C("quadrada", 660, 990, 0.14, 0.8, atraso=0.09, ciclo=0.25)]),
    "screech": (0.22, [C("quadrada", 1500, 2400, 0.12, 0.8, ciclo=0.25, vibrato=0.05),
                       C("quadrada", 2400, 1300, 0.22, 0.8, atraso=0.11, ciclo=0.25, vibrato=0.07),
                       C("ruido", 6000, 3000, 0.3, 0.5)]),
    "swoop": (0.20, [C("ruido", 400, 3000, 0.15, 1.0), C("ruido", 3000, 500, 0.2, 1.0, atraso=0.14)]),
    "wind": (0.16, [C("ruido", 300, 900, 0.3, 1.0), C("ruido", 900, 400, 0.35, 1.0, atraso=0.28),
                    C("seno", 220, 330, 0.6, 0.15)]),
    "crack": (0.38, [C("ruido", 4000, 1000, 0.03, 1.0), C("ruido", 3000, 600, 0.06, 1.0, atraso=0.04),
                     C("quadrada", 140, 90, 0.08, 0.5, atraso=0.03)]),
    "fall": (0.30, [C("ruido", 1500, 200, 0.45, 1.0, queda=0.3), C("seno", 400, 90, 0.4, 0.6)]),
}
SONS.update(PASSOS)
SONS.update(VOZES)
SONS.update(TORRE)
