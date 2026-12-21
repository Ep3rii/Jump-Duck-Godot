"""Passos do pato por tipo de chao (pedido 2026-12-21): curtos e baixinhos, porque tocam o tempo
todo. Dois desenhos por chao (o jogo alterna e varia o tom: scripts/nucleo/game/som_passos.gd)."""
from efeitos_partes.camadas import Camada as C


def _grama(corte):
    """Folhas amassadas: so chiado curto e macio."""
    return (0.13, [C("ruido", corte, 900, 0.07, 1.0, queda=0.025, ataque=0.008),
                   C("ruido", corte * 1.4, 2500, 0.04, 0.4, queda=0.015, atraso=0.03)])


def _lama(f):
    """Pe afundando: chiado grave e um "ploc" que sobe quando ele sai."""
    return (0.17, [C("ruido", 900, 250, 0.08, 1.0, queda=0.04, ataque=0.006),
                   C("seno", f, f * 2.2, 0.05, 0.8, queda=0.03, atraso=0.05)])


def _pedra(f):
    """Estalo seco com um eco fraco da torre."""
    return (0.13, [C("ruido", 5000, 1800, 0.018, 1.0, queda=0.008), C("seno", f, f * 0.6, 0.04, 0.9, queda=0.015),
                   C("ruido", 2500, 1200, 0.02, 0.22, queda=0.01, atraso=0.09)])


def _madeira(f):
    """Batida oca."""
    return (0.18, [C("triangulo", f, f * 0.8, 0.07, 1.0, queda=0.025), C("seno", f * 2.4, f * 2.2, 0.03, 0.4, queda=0.012),
                   C("ruido", 1800, 600, 0.015, 0.4, queda=0.008)])


def _tapete(corte):
    """Pano grosso sobre pedra: quase so um abafado."""
    return (0.12, [C("ruido", corte, 180, 0.06, 1.0, queda=0.025, ataque=0.006), C("seno", 110, 70, 0.05, 0.5, queda=0.02)])


PASSOS = {
    "passo_grama_1": _grama(3200), "passo_grama_2": _grama(2600),
    "passo_lama_1": _lama(150), "passo_lama_2": _lama(190),
    "passo_pedra_1": _pedra(330), "passo_pedra_2": _pedra(280),
    "passo_madeira_1": _madeira(210), "passo_madeira_2": _madeira(180),
    "passo_tapete_1": _tapete(600), "passo_tapete_2": _tapete(480),
}
