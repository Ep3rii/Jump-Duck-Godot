"""Estados do jacare apanhando: dano (o pisao), desmaio e desmaiado (laco boiando)."""
import math

from revisao_32_jacare_partes.efeitos import bolha, gota, orbita, pingo, pow_
from revisao_32_jacare_partes.medidas import B
from revisao_32_jacare_partes.montagem import monta, onda, suor
from revisao_32_jacare_partes.pixels import topo
from revisao_32_jacare_partes.pose import Pose

TERCOS_DE_VOLTA = (0, 2.094, 4.189)   # 3 estrelas espalhadas na orbita


def dano_q(i, dano):
    f = 2 * math.pi * i / 16.0
    if i <= 2:
        return _dano_impacto(i, dano)
    if i <= 8:
        return _dano_grito(i, dano, f)
    if i <= 12:
        return _dano_sacode(i, dano, f)
    return _dano_volta(i, dano, f)


def _dano_impacto(i, dano):
    """Impacto: amassado, olhos apertados, dentes cerrados, POW."""
    p = Pose(dano=dano, achata=(2, 3, 1)[i], olho="apertado", dentes_cerrados=True,
             cauda=lambda x: (0, -1, -2)[i] if x < 12 else 0, pt=(-1, 0, 7), pf=(1, 0, 7),
             lift=(0, 0, 2)[i], ka=(0, 0, 0.08)[i])
    cv = monta(p)
    pow_(cv, 47 + i, topo(cv, 47) - 4 - i, 3 + i)
    return cv


def _dano_grito(i, dano, f):
    """Grito: cabeca para cima, boca escancarada, recuo, lagrimas."""
    k = i - 3
    p = Pose(dano=dano, lift=(4, 6, 7, 7, 6, 6)[k], ka=(0.18, 0.24, 0.28, 0.3, 0.27, 0.25)[k],
             low=1, kb=(0.1, 0.14, 0.16, 0.16, 0.14, 0.12)[k], olho="apertado",
             dx=-(1, 2, 2, 2, 1, 1)[k], cauda=lambda x: onda(f, x, 3.0),
             pt=((-2, -1, 6), (0, 0, 5), (2, -1, 6), (-1, 0, 7), (1, -1, 6), (0, 0, 6))[k],
             pf=((2, -1, 6), (0, 0, 7), (-2, -1, 6), (1, 0, 5), (-1, -1, 6), (0, 0, 6))[k])
    cv = monta(p)
    ey = topo(cv, 62 + p.dx, ("cabeca",))
    # lagrimas espirrando para tras e para cima
    for n in range(2):
        d = k * 2 + n * 4
        gota(cv, 57 + p.dx - d, ey - 1 + (d * d) // 12 - n)
    return cv


def _dano_sacode(i, dano, f):
    """Sacode a cabeca, olhos rodando."""
    k = i - 9
    p = Pose(dano=dano, lift=(3, 2, 2, 1)[k], ka=(0.1, 0.08, 0.04, 0.0)[k], low=(1, 0, 1, 0)[k],
             cab_dy=(-1, 1, -1, 1)[k], olho="tonto", giro=i, dx=-1 if k < 2 else 0,
             cauda=lambda x: onda(f, x, 2.0), pt=(k - 1, 0, 6), pf=(1 - k, 0, 6))
    cv = monta(p)
    ey = topo(cv, 62 + p.dx, ("cabeca",))
    orbita(cv, 62, max(3, ey - 4), 6, 1.2, [f * 2, f * 2 + math.pi])
    if k < 2:
        gota(cv, 52 - k * 3, ey - 2 + k)
    return cv


def _dano_volta(i, dano, f):
    """Volta piscando, bravo."""
    k = i - 13
    p = Pose(dano=dano, olho=("normal", "fechado", "bravo")[k], cauda=lambda x: onda(f, x, 1.5),
             cab_dy=(0, -1, 0)[k], pt=(0, k % 2, 6), pf=(0, 0, 6 - (k % 2)),
             cristas=lambda n: 1 if (n + k) % 3 == 0 else 0)
    cv = monta(p)
    if dano >= 4:
        suor(cv, i)
    return cv


def desmaio(i, dano):
    f = 2 * math.pi * i / 16.0
    if i == 0:
        return _desmaio_golpe(dano)
    if i <= 4:
        return _desmaio_cambaleia(i, dano, f)
    if i <= 9:
        return _desmaio_tomba(i, dano, f)
    return _desmaio_assenta(i, dano, f)


def _desmaio_golpe(dano):
    p = Pose(dano=dano, achata=2, olho="x", lift=2, ka=0.06, pt=(-2, 0, 6), pf=(2, 0, 6))
    cv = monta(p)
    pow_(cv, 52, topo(cv, 52) - 5, 4)
    return cv


def _desmaio_cambaleia(i, dano, f):
    k = i - 1
    p = Pose(dano=dano, olho="x", inclina=(0.03, -0.03, 0.02, -0.02)[k],
             cab_dy=(0, 1, 0, 1)[k], lift=(1, 1, 0, 0)[k], lingua=(0, 0, 1, 1)[k] if k >= 2 else 0,
             cauda=lambda x: onda(f, x, 2.0), pt=((-1, 0, 6), (1, 0, 6), (-1, 1, 5), (1, 1, 5))[k],
             pf=((1, 0, 6), (-1, 0, 6), (1, 1, 5), (-1, 1, 5))[k])
    cv = monta(p)
    orbita(cv, 62, 6, 9 - k, 2.0, [f * 2 + a for a in TERCOS_DE_VOLTA])
    return cv


def _desmaio_tomba(i, dano, f):
    """Cabeca tomba, cristas deitam, lingua cai."""
    k = i - 5
    p = Pose(dano=dano, olho="x", cab_dy=(1, 2, 2, 2, 2)[k], lingua=(1, 2, 2, 3, 3)[k],
             lingua_dx=(0, 0, 1, 0, 1)[k], cristas_deitadas=k >= 2,
             corpo_dy=(0, 0, 1, 1, 1)[k], cauda=lambda x: onda(f, x, 1.5 - 0.2 * k),
             pt=(0, (0, 1, 1, 0, 1)[k], 6), pf=(0, (1, 0, 1, 1, 0)[k], 6))
    cv = monta(p)
    orbita(cv, 62, 6, 8 - k // 2, 1.8, [f * 3 + a for a in TERCOS_DE_VOLTA])
    if k in (1, 2):
        pingo(cv, 86, B - 8 + k)
        pingo(cv, 84 - k, B - 10 + k)
    return cv


def _desmaio_assenta(i, dano, f):
    """Assenta na pose do desmaiado."""
    k = i - 10
    cv = monta(desmaiado_pose(dano, k + 3))
    orbita(cv, 64, 6, 8, 1.6, [f * 3 + a for a in TERCOS_DE_VOLTA])
    if k < 2:
        pingo(cv, 86, B - 9 + k)
    return cv


def desmaiado_pose(dano, i):
    f = 2 * math.pi * i / 16.0
    return Pose(dano=dano, olho="x", cab_dy=2, dorso_plano=True, cristas_deitadas=True,
                lingua=2 + (i // 4) % 2, lingua_dx=(0, 0, 1, 1)[(i // 2) % 4] if i % 8 < 6 else 0,
                cauda=lambda x: onda(f, x, 1.6) if x < 24 else 0,
                pt=(0, (i // 4) % 2, 6), pf=(0, ((i + 2) // 4) % 2, 6))


def desmaiado(i, dano):
    f = 2 * math.pi * i / 16.0
    cv = monta(desmaiado_pose(dano, i))
    orbita(cv, 64, 6, 9, 1.8, [f + a for a in TERCOS_DE_VOLTA])
    s = i % 8
    if s < 6:
        bolha(cv, 80 + (s % 2), topo(cv, 81) - 4 - s * 1)
    return cv
