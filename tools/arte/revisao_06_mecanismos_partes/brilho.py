"""Estrelinha de brilho em cruz (fechadura abrindo e bandeira do checkpoint virando)."""
from revisao_06_mecanismos_partes.cores import BRANCO, OURO_L
from revisao_06_mecanismos_partes.grade import put


def estrela(g, x, y, r, cor=BRANCO, miolo=None):
    put(g, x, y, miolo or cor)
    for k in range(1, r + 1):
        for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
            put(g, x + dx, y + dy, cor if k < r else OURO_L)
