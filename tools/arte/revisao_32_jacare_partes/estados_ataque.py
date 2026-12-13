"""Estados do jacare em combate: nado, salto, mordida (aviso do bote) e preso no tronco."""
import math

from revisao_32_jacare_partes.efeitos import gota, orbita, pingo
from revisao_32_jacare_partes.medidas import B, H, LIFT_PRESO, VAO_PRESO
from revisao_32_jacare_partes.montagem import monta, onda, suor
from revisao_32_jacare_partes.pixels import topo
from revisao_32_jacare_partes.pose import Pose

# remada das patas no nado, por quadro: deslocamento vertical e largura da pata
REMADA_DY = (0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, -1, -1, 0)
REMADA_LARGURA = (6, 6, 7, 7, 6, 6, 6, 5, 4, 4, 4, 4, 4, 5, 5, 6)
SALTO_KA = (0.36, 0.34, 0.32, 0.3, 0.28, 0.26, 0.24, 0.22, 0.22, 0.24, 0.26, 0.28, 0.3, 0.32, 0.34, 0.36)
COLUNAS_PINGOS_SALTO = (6, 16, 30, 42, 54)
PRESO_PUXA = (0, 1, 2, 2, 1, 0, 1, 2, 2, 1, 0, 1, 2, 1, 0, 1)
PRESO_CHUTE = ((-3, 0, 6), (-2, 1, 6), (0, 1, 5), (2, 0, 4), (3, -1, 6), (1, -1, 6), (-1, 0, 5),
               (-3, 1, 4))


def _remada(n):
    n %= 16
    dx = 3 - n if n <= 6 else (n - 11 if n <= 14 else -3 + (n - 14))
    dx = max(-3, min(3, dx))
    return (dx, REMADA_DY[n], REMADA_LARGURA[n])


def nado(i, dano):
    f = 2 * math.pi * i / 16.0
    p = Pose(dano=dano, cauda=lambda x: onda(f, x, 3.4),
             cristas=lambda n: 1 if math.sin(f + 0.9 * n) > 0.45 else 0,
             pt=_remada(i), pf=_remada(i + 8),
             cab_dy=-1 if math.sin(f + 5.9) > 0.0 else 0,
             olho="fechado" if i == 10 else "normal")
    cv = monta(p)
    # marola na ponta da cauda
    ty = topo(cv, 3) - 2 - (i % 2)
    pingo(cv, 1 + (i % 3), ty)
    if i % 4 < 2:
        pingo(cv, 4 + (i % 2), ty - 2)
    if dano >= 4:
        suor(cv, i)
    return cv


def salto(i, dano):
    t = i / 15.0
    f = 2 * math.pi * i / 16.0
    inc = 0.12 - 0.2 * t
    # a cauda faz banana contra a inclinacao (nao desce para fora do quadro) e balanca 1 px

    def cauda(x):
        if x > 29:
            return 0
        u = ((29 - x) / 26.0) ** 1.4
        return int(round(-inc * 40 * u + 1.2 * u * math.sin(1.5 * f)))
    p = Pose(dano=dano, cauda=cauda,
             pt=(-2 + (i % 2), -1, 6), pf=(2 - (i % 2), -1 if t < 0.5 else 0, 6),
             lift=2, ka=SALTO_KA[i], low=1, kb=0.12,
             inclina=inc, olho="bravo")
    cv = monta(p)
    for n, x in enumerate(COLUNAS_PINGOS_SALTO):
        if 5 <= i <= 10 and n % 2:
            continue
        b = max([y for y in range(H) if cv.px[y][x] is not None] or [B])
        pingo(cv, x + (i % 2), min(H - 4, b + 1 + (i + n * 2) % 3))
    if dano >= 4:
        suor(cv, i)
    return cv


def mordida(i, dano):
    """Aviso do bote: a boca abre em 16 passos (0 = fechada .. 15 = como no preso)."""
    lift = (i * LIFT_PRESO) // 15
    p = Pose(dano=dano, lift=lift, ka=0.012 * i if i < 15 else 0.0, low=(i + 2) // 7,
             kb=0.01 * i if i < 15 else 0.0, olho="bravo" if i else "normal",
             cristas=lambda n: 1 if (n + i) % 5 == 0 else 0,
             pt=(0, 0, 6), pf=(1 if i % 2 else 0, 0, 6))
    cv = monta(p)
    if dano >= 4:
        suor(cv, i)
    return cv


def preso(i, dano):
    f = 2 * math.pi * i / 16.0
    olho = "apertado" if i % 4 == 3 else "tonto"
    p = Pose(dano=dano, cauda=lambda x: onda(f * 2, x, 5.5, 0.22),
             cristas=lambda n: 1 if math.sin(f * 2 + n) > 0 else 0,
             pt=PRESO_CHUTE[i % 8], pf=PRESO_CHUTE[(i + 4) % 8], lift=LIFT_PRESO, low=1,
             corpo_dx=PRESO_PUXA[i], corpo_dy=(0, -1, 0, 1)[i % 4] if i % 2 else 0,
             vao_desde=VAO_PRESO, olho=olho, giro=i)
    cv = monta(p)
    # estrelinhas de atordoado em volta da cabeca (a de tras some atras dela)
    an = f
    orbita(cv, 62, 4, 10, 1.6, [an, an + 2.094, an + 4.189])
    # gotas de esforco saindo da nuca e respingos da cauda e das patas
    if i % 3 == 0:
        gota(cv, 50 - (i % 4), topo(cv, 52) - 3 - (i % 3))
    pingo(cv, 1 + (i % 3), topo(cv, 3) - 2 - (i % 4))
    pingo(cv, 6 + (i % 5), topo(cv, 8) - 3 - (i % 2))
    if i % 2:
        pingo(cv, 28 + (i % 6), B + 3)
    if dano >= 4:
        suor(cv, i)
    return cv
