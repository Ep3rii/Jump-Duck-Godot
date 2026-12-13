"""Quadro dos portais: grade H x W de cores hex (None = transparente) e o pincel de 1 px."""
from portais_partes.medidas import H, W


def vazio():
    return [[None] * W for _ in range(H)]


def put(q, x, y, cor):
    if 0 <= x < W and 0 <= y < H and cor:
        q[y][x] = cor


def put_sobre(q, x, y, cor):
    """So pinta onde ja tem algo (detalhe dentro da silhueta)."""
    if 0 <= x < W and 0 <= y < H and q[y][x] is not None:
        q[y][x] = cor


def hash_pixel(x, y, s=0):
    """Ruido fixo por pixel (o mesmo em todos os quadros): tijolo gasto, tufo, rachadura."""
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 0xFFFF
