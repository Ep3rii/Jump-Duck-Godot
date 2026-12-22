"""Mergulho em diagonal do boneco de ave (hoje so do corvo, revisao_40_ideias_partes/corvo.py)."""
import math

from revisao_02_inimigos_partes.ave import ave


def ave_mergulho(i, esp):
    """Mergulho em diagonal (laco de 16), com desenho novo em cada quadro: as asas recolhem e
    abrem um pouco num ciclo (2-3 px na ponta), as penas da ponta vibram em 4 estados, a cauda
    abre e fecha, as garras se ajeitam (recolhidas -> abertas -> fechando) e a cabeca estica."""
    f = 2 * math.pi * i / 16.0
    vib = (0, 1, -1, 1)[i % 4]                          # penas da ponta vibrando ao vento
    a1 = 12 + 14 * math.sin(f) + 3 * vib
    a2 = -14 + 12 * math.cos(f) - 5 * vib
    env = 0.80 + 0.13 * math.sin(f + 0.8)               # asa recolhe e abre
    pernas = 0.55 + 0.45 * math.cos(f)
    garra = (2, 2, 2, 1, 1, 0, 0, 0, 0, 0, 1, 1, 2, 2, 2, 2)[i]
    return ave(esp, a1=a1, a2=a2, env=env, giro=38 + 4 * math.sin(f + 2.0),
               pernas=pernas, garra=garra, cauda_abre=0.45 * math.sin(f + 1.2) + 0.1,
               pescoco=0.7 * math.sin(f - 1.0), cabeca_dy=0.5 * math.cos(f),
               far_a1=a1 - 10 + 8 * math.cos(2 * f), far_a2=a2 + 6 * vib)
