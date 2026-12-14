"""Rabada do jacare gigante: 16 poses (preparo 0..5, batida 6..9, volta 10..15) montadas com as
mesmas partes do lote 32 (corpo, rosto, marcas de dano), para casar com chefe_jacare.png."""
from revisao_32_jacare_partes.efeitos import pingo
from revisao_32_jacare_partes.montagem import monta, suor
from revisao_32_jacare_partes.pose import Pose
from revisao_42_jacare_rabada_partes.respingo import LINHA_DAGUA, espirro, espuma, pingos_da_cauda

QUADRIL = 29          # a cauda dobra a partir daqui (como a onda do nado)
COMPRIMENTO_CAUDA = 26.0
# altura da ponta da cauda (px acima do desenho parado): sobe no preparo, desce de chicote ate
# a linha d'agua (B - 4, onde o corpo boia) e balanca amortecida na volta
ALTURA = (3, 7, 11, 15, 18, 20, 11, 4, 1, 0, 3, 1, 2, 0, 1, 0)
CABECA_DY = (0, 0, 1, 1, 1, 1, -1, -1, 0, 0, 0, 0, -1, 0, 0, 0)
# boca: rosna no preparo (entreaberta) e ruge na batida
BOCA_LIFT = (0, 1, 1, 2, 2, 2, 3, 4, 4, 3, 2, 1, 1, 0, 0, 0)
OLHOS = ("bravo",) * 6 + ("bravo", "apertado", "apertado", "bravo") + ("bravo",) * 3 + (
    "fechado", "normal", "normal")
# patas firmando o corpo (dx, dy, largura) de tras e da frente
PATA_TRAS = ((0, 0, 6), (-1, 0, 6), (-2, 0, 6), (-2, -1, 7), (-3, -1, 7), (-3, 0, 7),
             (-1, 1, 6), (1, 1, 5), (2, 0, 5), (1, 0, 6), (0, -1, 6), (-1, -1, 6),
             (0, 0, 7), (1, 0, 6), (0, 1, 6), (0, 0, 5))
PATA_FRENTE = ((0, 0, 6), (1, 0, 6), (2, -1, 6), (2, -1, 5), (3, 0, 5), (3, 0, 6),
               (1, 1, 7), (-1, 1, 7), (-2, 0, 6), (-1, 0, 6), (0, 1, 6), (1, 1, 6),
               (0, 0, 5), (-1, 0, 6), (0, -1, 6), (0, 0, 7))
INICIO_BATIDA, INICIO_VOLTA = 6, 10


def cauda_erguida(altura):
    """Deslocamento da cauda: a ponta sobe 'altura' px e a curva nasce no quadril."""
    def desloca(x):
        if x > QUADRIL:
            return 0
        u = (QUADRIL - x) / COMPRIMENTO_CAUDA
        return -int(round(altura * u ** 1.5))
    return desloca


def pose_rabada(i, dano):
    lift = BOCA_LIFT[i]
    return Pose(dano=dano, cauda=cauda_erguida(ALTURA[i]),
                cristas=lambda n: 1 if (n + i) % 4 == 0 or INICIO_BATIDA <= i < INICIO_VOLTA else 0,
                pt=PATA_TRAS[i], pf=PATA_FRENTE[i], cab_dy=CABECA_DY[i],
                lift=lift, ka=0.02 * lift, low=1 if lift >= 3 else 0, kb=0.04 if lift >= 3 else 0.0,
                corpo_dy=1 if i in (7, 8) else 0, olho=OLHOS[i])


def rabada(i, dano):
    """Quadro i (0..15) da rabada na linha de dano 'dano'."""
    cv = monta(pose_rabada(i, dano))
    if 2 <= i < INICIO_BATIDA + 1:
        pingos_da_cauda(cv, i)
    if INICIO_BATIDA + 1 <= i <= INICIO_VOLTA:
        espuma(cv, i - INICIO_BATIDA - 1)
    if i > INICIO_BATIDA:
        espirro(cv, i - INICIO_BATIDA - 1)
    if i >= INICIO_VOLTA + 2:  # marola na ponta da cauda que volta a boiar
        pingo(cv, 2 + i % 3, LINHA_DAGUA - 2 - i % 2)
    if dano >= 4:
        suor(cv, i)
    return cv
