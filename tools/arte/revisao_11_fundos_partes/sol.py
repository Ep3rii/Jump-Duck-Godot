"""Sol do ceu: disco fixo e raios em cunha que giram 45 graus no laco e pulsam."""
import math
from itertools import product

from revisao_11_fundos_partes.cores import N, TAU, c
from revisao_11_fundos_partes.grade import V8, Grade

SOL, SOL_BORDA, SOL_BRILHO = c("fee761"), c("feae34"), c("ffffff")
RAIO_LONGO, RAIO_CURTO = c("fee761"), c("feae34")
RAIO_DO_DISCO = 11.5
BRILHO_DO_DISCO = ((17, 16), (18, 16), (16, 17), (17, 17), (16, 18))


def _cunha(px, py, ang, r0, comp, larg0, larg1):
    """Cobertura (0..1) do pixel (px, py) por uma cunha que sai do centro na direcao 'ang', de
    r0 ate r0+comp, com meia largura larg0 na base e larg1 na ponta (4x4 amostras)."""
    ux, uy = math.cos(ang), math.sin(ang)
    n = 0
    for sy, sx in product(range(4), range(4)):
        x = px + (sx + 0.5) / 4 - 24.0
        y = py + (sy + 0.5) / 4 - 24.0
        ao_longo = x * ux + y * uy
        if not r0 <= ao_longo <= r0 + comp:
            continue
        perp = abs(x * uy - y * ux)
        t = (ao_longo - r0) / comp
        if perp <= larg0 + (larg1 - larg0) * t:
            n += 1
    return n / 16.0


def _disco(g):
    for y, x in product(range(48), range(48)):
        d = math.hypot(x + 0.5 - 24, y + 0.5 - 24)
        if d <= RAIO_DO_DISCO:
            g.put(x, y, SOL_BORDA if d > RAIO_DO_DISCO - 1.15 else SOL)


def _raio_no_pixel(raios, x, y, longo, curto):
    """longo/curto: (angulo, comprimento) dos dois raios deste passo; o longo tem prioridade."""
    if _cunha(x, y, longo[0], 14.0, longo[1], 0.75, 0.45) >= 0.5:
        raios[(x, y)] = RAIO_LONGO
    elif (x, y) not in raios and _cunha(x, y, curto[0], 14.5, curto[1], 0.6, 0.4) >= 0.5:
        raios[(x, y)] = RAIO_CURTO


def _raios(f):
    gira = math.radians(45.0) * f / N
    pulso = math.sin(TAU * f / 8.0)
    longo = 7.0 + 1.6 * pulso
    curto = 3.6 - 1.2 * pulso
    raios = {}
    angulos = [math.radians(45.0 * k) - math.pi / 2 + gira for k in range(8)]
    for a, y, x in product(angulos, range(48), range(48)):
        if 13.0 <= math.hypot(x + 0.5 - 24, y + 0.5 - 24) <= 24.5:
            _raio_no_pixel(raios, x, y, (a, longo), (a + math.radians(22.5), curto))
    return raios


def sol(f):
    """Disco igual ao anterior (simetrico, anel feae34 de 1 px, brilho branco em cima/esquerda);
    raios em cunha que giram 45/16 graus por quadro e pulsam (periodo de 8 quadros)."""
    g = Grade(48, 48)
    _disco(g)
    raios = _raios(f)
    # nada de pixel solto (sem vizinho, nem na diagonal)
    for p, cor in raios.items():
        if any((p[0] + dx, p[1] + dy) in raios for dx, dy in V8):
            g.put(p[0], p[1], cor)
    for x, y in BRILHO_DO_DISCO:
        g.put(x, y, SOL_BRILHO)
    return g
