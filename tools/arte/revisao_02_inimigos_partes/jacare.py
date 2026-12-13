"""Animacoes do jacare: nado, mordida (pela abertura da boca) e derrota (vira e afunda)."""
import math

from revisao_02_inimigos_partes.cores import J_COR, J_ESC, J_LUZ
from revisao_02_inimigos_partes.grade import desloca, dissolve, escala_y
from revisao_02_inimigos_partes.jacare_desenho import J_ABRE_MAX, jacare_q

DERROTA_ABRE = (3, 4, 4, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1)
DERROTA_PERNAS = [(2, 0, -1, 1), (1, 2, 0, -1), (-1, 1, 2, 0), (0, -1, 1, 2)]
DERROTA_ESCALA = [1.0, 1.0, 0.82, 0.5, 0.18, -0.42, -0.78, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0, -1.0]
DERROTA_AFUNDA = (0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 4, 6, 8, 10, 12)
MEIO_DO_CORPO_Y = 7.5  # linha em volta da qual o jacare vira de barriga para cima


def _remada(fase):
    """Pernas em fase oposta (diagonais juntas), 4 estados cada: embaixo, para tras, remando
    (no alto), voltando para a frente."""
    out = []
    for j, off in enumerate((0.0, math.pi, math.pi, 0.0)):
        f = (fase + off + j * 0.4) % (2 * math.pi)
        out.append((0, -1, 1, 2)[int(f / (math.pi / 2)) % 4])
    return out


def jacare_nado(i):
    fase = 2 * math.pi * i / 16.0
    return jacare_q(fase=fase, pernas=_remada(fase), pisca={9: 1, 10: 2, 11: 1}.get(i, 0))


def jacare_mordida(i):
    """i = 0..15 pela abertura da boca (o jogo escolhe por _mouth): a maxila abre de pouco em
    pouco, a cauda vai se erguendo de raiva e as pernas firmam."""
    k = i / 15.0
    return jacare_q(fase=1.2 + 0.5 * i, nivel=J_ABRE_MAX * k, cauda_ergue=0.6 * k,
                    pernas=_remada(0.9 * i), pisca=1 if i >= 13 else 0)


def jacare_derrota(i):
    """Leva o pisao (olhos em X, boca aberta), rola de barriga para cima, esperneia e afunda."""
    base = jacare_q(fase=i * 0.9, nivel=DERROTA_ABRE[i], olho="x", pernas=list(DERROTA_PERNAS[i % 4]),
                    cauda_ergue=0.5 if i < 2 else 0.0)
    sy = DERROTA_ESCALA[i]
    cv = base if sy == 1.0 else escala_y(base, sy, MEIO_DO_CORPO_Y, (J_ESC,), J_ESC)
    if sy < 0:  # de barriga para cima: a luz das costas (agora embaixo) volta ao verde
        for y in range(cv.h):
            cv.px[y] = [J_COR if c == J_LUZ else c for c in cv.px[y]]
    if i == 1:
        cv = desloca(cv, 0, -1)
    cv = desloca(cv, 0, DERROTA_AFUNDA[i])
    if i >= 13:
        cv = dissolve(cv, (i - 12) / 5.0, i)
    return cv
