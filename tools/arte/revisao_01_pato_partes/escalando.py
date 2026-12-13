"""Escalando: de costas, agarrado ao cipo (o cipo passa no meio, x=7-8).

Cabeca redonda em cima (nuca), corpo, cauda em leque embaixo; as asas saem dos ombros para os
lados e sobem alternadas ate o alto; os pes laranja empurram embaixo, alternados."""
from revisao_01_pato_partes.cores import A, B, E, F, G, N
from revisao_01_pato_partes.grade16 import contorna, nova_grade, poe


# Cabeca redonda em cima (nuca), corpo, cauda em leque embaixo; as asas saem dos ombros para os
# lados e sobem alternadas ate o alto; os pes laranja empurram embaixo, alternados.
COSTAS = {  # linha: (x0, x1) do miolo
    1: (6, 9), 2: (5, 10), 3: (5, 10), 4: (6, 9), 5: (7, 8),
    6: (5, 10), 7: (4, 11), 8: (4, 11), 9: (4, 11), 10: (4, 11), 11: (5, 10), 12: (6, 9),
}


# altura da ponta de cada asa (0 = encolhida no ombro, 5 = esticada la no alto)
ESCALA_ASA = [2, 3, 4, 5, 5, 4, 3, 2, 1, 0, 0, 1, 1, 2, 2, 2]
ESCALA_SOBE = [0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0]
# pe esquerdo: 0 embaixo, 1 subindo, 2 alto (encostado no corpo), 3 empurrando
ESCALA_PE = [0, 0, 1, 1, 2, 2, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0]


def escalando():
    return [_quadro_escalando(i) for i in range(N)]


def _quadro_escalando(i):
    g = nova_grade()
    y0 = ESCALA_SOBE[i]
    _costas(g, i, y0)
    for lado, a in ((-1, ESCALA_ASA[i]), (1, ESCALA_ASA[(i + 8) % 16])):
        _asa_subindo(g, lado, a, y0)
    for lado, k in ((-1, ESCALA_PE[i]), (1, ESCALA_PE[(i + 8) % 16])):
        px = 6 if lado < 0 else 9
        py = [14, 13, 12, 14][k] + y0
        cor = F if lado < 0 else E
        poe(g, px, py, cor)
        poe(g, px + lado, py + (0 if k != 3 else -1), cor)
    contorna(g, A)
    return g


def _costas(g, i, y0):
    for y, (x0, x1) in COSTAS.items():
        for x in range(x0, x1 + 1):
            poe(g, x, y + y0, B)
    # cauda em leque, balancando em 4 posicoes
    cx = [7, 7, 8, 6][(i // 4) % 4]
    poe(g, cx, 13 + y0, B)
    poe(g, cx + 1, 13 + y0, B)
    if (i // 4) % 4 in (2, 3):
        poe(g, cx + (1 if cx == 8 else 0), 14 + y0, B)
    # sombras: lado direito do corpo e da cabeca, base da nuca
    for y in (2, 3, 4):
        poe(g, COSTAS[y][1], y + y0, G)
    for y in range(8, 12):
        poe(g, COSTAS[y][1], y + y0, G)
    for x in range(6, 10):
        poe(g, x, 12 + y0, G)
    poe(g, 7, 5 + y0, G)
    poe(g, 8, 5 + y0, G)


def _asa_subindo(g, lado, a, y0):
    """Tira de 2 px saindo do ombro (linha 8) e subindo ate a ponta."""
    xs = (1, 2) if lado < 0 else (13, 14)
    ombro = 8 + y0
    ponta = ombro - 1 - a
    for y in range(ponta, ombro + 1):
        for x in xs:
            poe(g, x, y, B)
    poe(g, 3 if lado < 0 else 12, ombro, B)   # liga o ombro ao corpo
    poe(g, xs[1] if lado < 0 else xs[0], ombro, G)
    if a >= 4:  # bem no alto, a ponta dobra para dentro e agarra o cipo
        poe(g, 3 if lado < 0 else 12, ponta, B)
