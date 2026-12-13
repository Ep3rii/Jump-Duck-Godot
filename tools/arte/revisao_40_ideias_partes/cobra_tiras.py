"""Tiras da cobra (16 quadros cada): rasteja 0-15, bote 16-31, derrota 32-47 (o mesmo roteiro da
derrota da raposa: achata, quica, gira de quina, cai de barriga para cima, se contorce e some)."""
import math

from pixelkit.contorno import CONTORNO
from pixelkit.paleta import hexc
from revisao_02_inimigos_partes.grade import desloca, dissolve, escala_y
from revisao_40_ideias_partes.cobra import cobra

ESC = hexc(CONTORNO)
BASE_Y = 15.5            # linha de baixo da barriga: o achatamento e em volta dela
EIXO_DE_COSTAS = 14.25   # espelho que deixa a cobra deitada de barriga para cima no mesmo chao
LINGUA_RASTEJA = (0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 0, 1, 2, 2, 1, 0)


def _ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def cobra_rasteja():
    """Corcovas correndo para tras (uma volta da fase em 16 quadros), cabeca balanca e a lingua
    sai duas vezes."""
    out = []
    for i in range(16):
        fase = 2 * math.pi * i / 16.0
        hy = 10.5 + 0.6 * math.sin(fase + 0.8)
        out.append(cobra(fase=fase, cabeca=(16.5 + 0.4 * math.sin(fase), hy),
                         lingua=LINGUA_RASTEJA[i]))
    return out


def _pose_do_bote(i):
    """(cabeca, amp, boca, cauda) do quadro i: arma o S (0-4), da o bote (5-8), volta (9-15)."""
    if i <= 4:
        t = _ease(i / 4.0)
        return (16.5 - 2.5 * t, 10.5 - 3.0 * t), 1.8 + 0.8 * t, 1 if i >= 3 else 0, 1.5 * t
    if i <= 8:
        t = _ease((i - 4) / 4.0)
        return (14.0 + 4.5 * t, 7.5 + 5.0 * t), 2.6 - 1.8 * t, 2, 1.5 * (1 - t)
    t = _ease((i - 8) / 7.0)
    boca = 2 if i <= 10 else (1 if i <= 12 else 0)
    return (18.5 - 2.0 * t, 12.5 - 2.0 * t), 0.8 + 1.0 * t, boca, 0.0


def cobra_bote():
    out = []
    for i in range(16):
        cabeca, amp, boca, cauda = _pose_do_bote(i)
        out.append(cobra(fase=0.25 * i, amp=amp, cabeca=cabeca, boca=boca, cauda_ergue=cauda))
    return out


def _deitada(i):
    """Deitada rente ao chao (cabeca no chao), se contorcendo: base da barriga para cima."""
    f = 2 * math.pi * i / 6.0
    return cobra(fase=f, amp=0.6 + 0.4 * math.sin(f), cabeca=(16.5, 13.6), olho="x",
                 cauda_ergue=0.8 * (1 + math.sin(f * 1.5)))


def _quadro_da_derrota(i):
    if i <= 2:      # achata e volta
        return escala_y(cobra(olho="x", boca=1), (0.6, 0.45, 0.8)[i], BASE_Y, (ESC,), ESC)
    if i <= 4:      # quica no ar, esticada
        return desloca(cobra(fase=i, amp=0.5, cabeca=(16.5, 12.0), olho="x", boca=1), 0, 1 - i // 2 * 2)
    if i == 5:      # girando: de lado, achatada pelo giro, ainda no ar
        return desloca(escala_y(_deitada(1), 0.5, BASE_Y, (ESC,), ESC), 0, -2)
    if i == 6:      # perfil fino (de quina)
        return desloca(escala_y(_deitada(2), 0.3, BASE_Y, (ESC,), ESC), 0, -1)
    if i == 7:      # meio virada: aparece a barriga
        return escala_y(_deitada(3), -0.6, EIXO_DE_COSTAS, (ESC,), ESC)
    return escala_y(_deitada(i), -1.0, EIXO_DE_COSTAS, (ESC,), ESC)


def cobra_derrota():
    out = []
    for i in range(16):
        cv = _quadro_da_derrota(i)
        if i >= 11:
            cv = dissolve(cv, (i - 10) / 6.0, i)
        out.append(cv)
    return out
