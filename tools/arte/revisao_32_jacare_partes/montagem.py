"""Monta um quadro do jacare a partir da pose: partes, luz, contorno, rosto e marcas."""
import math

from revisao_32_jacare_partes.acabamento import contorno, escamas, luz
from revisao_32_jacare_partes.corpo import corpo_base
from revisao_32_jacare_partes.efeitos import gota
from revisao_32_jacare_partes.marcas import marcas
from revisao_32_jacare_partes.medidas import HX, PONTA
from revisao_32_jacare_partes.pixels import desloca, inclina, topo
from revisao_32_jacare_partes.rosto import boca_aberta_dentes, boca_fechada, lingua, narina, olho

QUADRIL = 29   # a onda da cauda nasce aqui e corre ate a ponta (x = 2)


def monta(p):
    cv = corpo_base(p)
    luz(cv, p)
    cv = inclina(cv, p)
    contorno(cv)
    escamas(cv, p)
    aberta = any(p.sobe(x) + p.desce(x) > 0 for x in range(HX + 3, PONTA))
    if aberta:
        boca_aberta_dentes(cv, p)
    else:
        boca_fechada(cv, p)
    narina(cv, p)
    olho(cv, p)
    lingua(cv, p)
    marcas(cv, p)
    return desloca(cv, p.dx)


def suor(cv, i):
    """Gota de suor (dano 4) pulando na nuca."""
    t = topo(cv, 55)
    for dy in (6 + (i // 4) % 2, 5, 4, 3):
        if gota(cv, 53, t - dy):
            return


def onda(f, x, amp, k=0.32):
    """Deslocamento da cauda: onda correndo do quadril (x = 29) para a ponta (x = 2)."""
    if x > QUADRIL:
        return 0
    a = amp * ((QUADRIL - x) / 27.0) ** 1.3
    return int(round(a * math.sin(f - k * (QUADRIL - x))))
