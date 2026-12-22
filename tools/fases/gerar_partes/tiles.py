"""Tiles do tileset de pedra 16x16 (atlas) e a altura em que algo pisa em cada um (ver a
gerar_partes/LEIAME.md)."""

T = 16

CHEIO = (1, 3)
SOBE_DIR = (0, 9)
SOBE_ESQ = (1, 9)
LAJE = (1, 8)
FINO_SOBE_DIR = (0, 10)
FINO_SOBE_ESQ = (1, 10)
FINO_PATAMAR = (2, 10)
TAPETE_ESQ = (0, 11)
TAPETE_MEIO = (1, 11)
TAPETE_DIR = (2, 11)
TAPETE_LISO = (3, 11)


def eh_fino(t):
    return t is not None and t[1] == 10


def topo_em(t, cel, x):
    """Topo (px) em que algo pisa na coluna de pixel x da celula 'cel' com o tile t, ou None.
    Bloco cheio, tapete, laje e patamar fino: a borda de cima; degraus (solidos e finos): os
    4 degraus de 4 px (topos 12, 8, 4, 0 dentro da celula)."""
    cx, cy = cel
    sub = int(x - cx * T) // 4  # 0..3
    if t in (SOBE_DIR, FINO_SOBE_DIR):
        return cy * T + 12 - 4 * sub
    if t in (SOBE_ESQ, FINO_SOBE_ESQ):
        return cy * T + 4 * sub
    return cy * T


def px(c):
    """Coluna/linha -> px (borda)."""
    return c * T


def meio(c):
    return c * T + 8
