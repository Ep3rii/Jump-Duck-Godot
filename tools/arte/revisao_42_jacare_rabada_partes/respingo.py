"""Agua da rabada: pingos escorrendo da cauda erguida, a espuma na linha d'agua onde a cauda
bate e o espirro de gotas que sobe e cai. Tudo so no vazio (efeitos do lote 32)."""
from revisao_32_jacare_partes.cores import BRANCO, CIANO
from revisao_32_jacare_partes.efeitos import gota, pingo
from revisao_32_jacare_partes.medidas import B, H
from revisao_32_jacare_partes.pixels import dentro

# na superficie a barriga fica 8 px abaixo da linha d'agua (SURFACE_DEPTH em corpo_jacare.gd)
LINHA_DAGUA = B - 8
PONTO_DA_BATIDA = 7          # coluna onde a ponta da cauda bate na agua
GRAVIDADE = 0.55
# gotas do espirro: (velocidade em x, velocidade para cima, gota grande?)
GOTAS = ((-0.9, 3.2, True), (0.7, 3.8, False), (1.9, 2.8, True), (-1.8, 2.2, False),
         (3.0, 1.8, False), (0.1, 4.4, True), (4.2, 2.4, True), (2.4, 4.0, False))
COLUNAS_ESPUMA = range(1, 18)
PONTAS_DA_CAUDA = (3, 6)    # colunas de onde a cauda erguida pinga


def pingos_da_cauda(cv, i):
    """Agua escorrendo por baixo da cauda erguida no preparo."""
    for n, x in enumerate(PONTAS_DA_CAUDA):
        fundo = _fundo(cv, x)
        if fundo is not None:
            pingo(cv, x + (i + n) % 2, fundo + 2 + (i + n) % 3)


def espuma(cv, k):
    """Espuma branca na linha d'agua em volta da batida (k = 0 contato .. 3), abrindo para os lados."""
    raio = 3 + 3 * k
    for x in COLUNAS_ESPUMA:
        if abs(x - PONTO_DA_BATIDA) > raio or (x + k) % 4 == 3:
            continue
        _espuma_em(cv, x, LINHA_DAGUA)


def espirro(cv, k):
    """Gotas que saltam da batida; k = quadros desde o contato (0..8). Caem de volta na agua."""
    t = k + 1
    for vx, vy, grande in GOTAS:
        x = int(round(PONTO_DA_BATIDA + vx * t))
        y = int(round(LINHA_DAGUA - 1 - vy * t + GRAVIDADE * t * t))
        if y >= LINHA_DAGUA - 1:
            continue
        if grande:
            gota(cv, x, y)
        else:
            pingo(cv, x, y)


def _espuma_em(cv, x, y):
    """Crista de espuma de 1x2 (branco em cima, ciano embaixo) colada na agua."""
    if not (dentro(x, y) and dentro(x, y + 1)):
        return
    if cv.px[y][x] is None:
        cv.px[y][x] = BRANCO
    if cv.px[y + 1][x] is None:
        cv.px[y + 1][x] = CIANO


def _fundo(cv, x):
    linhas = [y for y in range(H) if cv.part[y][x] == "corpo"]
    return max(linhas) if linhas else None
