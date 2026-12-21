"""Vozes dos chefes e o aviso proprio de cada ataque (pedido 2026-12-21). Cada aviso tem um
desenho diferente para dar de reconhecer o golpe so de ouvir: bolhas que sobem (salto), rosnado
(bote), assobio que sobe (rabada), gorgolejo que desce (mergulho fundo); no Rei, dois gritos
curtos (mergulho) e garras raspando (investida)."""
from efeitos_partes.camadas import Camada as C


def _bolhas(quantas, passo, f0, sobe):
    """'quantas' bolhas seguidas, cada uma 'sobe' vezes mais aguda que a anterior."""
    return [C("seno", f0 * sobe ** k, f0 * sobe ** k * 1.8, 0.07, 0.8, queda=0.04, atraso=k * passo)
            for k in range(quantas)]


def _garganta(f0, f1, dur, vol=1.0, atraso=0.0, hz=27.0):
    """Ronco de bicho grande: serra grave tremendo, com o sopro por cima."""
    return [C("serra", f0, f1, dur, 0.8 * vol, tremor=(hz, 0.75), ataque=0.04, atraso=atraso, vibrato=0.04),
            C("quadrada", f0 * 0.5, f1 * 0.5, dur, 0.5 * vol, tremor=(hz * 0.7, 0.5), ataque=0.05, atraso=atraso),
            C("ruido", 1400, 500, dur, 0.7 * vol, tremor=(hz, 0.6), ataque=0.05, atraso=atraso)]


def _grito(f0, f1, f2, dur, vol=1.0, atraso=0.0):
    """Grito de ave: sobe de f0 a f1 e cai ate f2."""
    subida = dur * 0.3
    return [C("quadrada", f0, f1, subida, 0.7 * vol, ciclo=0.25, vibrato=0.04, ataque=0.01, atraso=atraso),
            C("quadrada", f1, f2, dur - subida, 0.8 * vol, ciclo=0.25, vibrato=0.06, atraso=atraso + subida - 0.015),
            C("ruido", 5500, 2500, dur, 0.4 * vol, tremor=(40.0, 0.5), atraso=atraso)]


VOZES = {
    # jacare gigante
    "jacare_rugido": (0.50, _garganta(150, 62, 0.95) + [C("seno", 75, 40, 0.9, 0.8, ataque=0.05)]),
    "jacare_bolhas": (0.26, _bolhas(6, 0.10, 210, 1.16)),
    "jacare_rosnado": (0.34, _garganta(70, 98, 0.75, hz=21.0)),
    "jacare_rabo": (0.30, [C("ruido", 350, 3200, 0.42, 1.0, ataque=0.2), C("triangulo", 160, 420, 0.42, 0.45, ataque=0.2)]),
    "jacare_mergulho": (0.32, _bolhas(7, 0.09, 420, 0.84) + [C("seno", 130, 45, 0.7, 0.9, ataque=0.05)]),
    "jacare_dor": (0.42, _garganta(210, 105, 0.32, hz=34.0) + [C("ruido", 3500, 600, 0.1, 0.6, queda=0.04)]),
    "jacare_gemido": (0.34, _garganta(120, 48, 0.8, hz=11.0)),
    # Rei Gaviao
    "rei_grito": (0.32, _grito(700, 1750, 820, 0.75) + _grito(350, 875, 410, 0.75, vol=0.5)),
    "rei_aviso": (0.26, _grito(1150, 1900, 1500, 0.14) + _grito(1450, 2400, 1900, 0.18, atraso=0.17)),
    "rei_garras": (0.28, [C("ruido", 7000, 4500, 0.09, 1.0, atraso=k * 0.13, tremor=(90.0, 0.6)) for k in range(3)]
                   + [C("serra", 1900, 1500, 0.09, 0.22, atraso=k * 0.13) for k in range(3)]),
    "rei_dor": (0.30, _grito(1500, 1900, 620, 0.32)),
}
