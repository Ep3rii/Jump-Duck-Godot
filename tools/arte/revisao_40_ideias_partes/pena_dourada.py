"""Pena dourada secreta (16x16, 16 quadros de giro): a pena gira no eixo vertical como as chaves
do lote 3 (revisao_03_itens_partes/chaves.py). De frente o ouro claro (luz na banda da esquerda),
de costas o ouro escuro; perto de 90 graus vira um perfil de 1-2 px. A ponta curva para a
direita e as bandas tem um entalhe cada, entao o quadro f e o 16-f nao sao iguais. Um reflexo
branco corre na diagonal nos quadros de frente e uma estrelinha pisca na ponta.
Pivo: (8, 8), o meio do quadro (item que flutua, como a chave). Contorno 3e2731 (itens)."""
import math

from pixelkit.canvas import Canvas
from pixelkit.contorno import CONTORNO, contorna
from pixelkit.paleta import hexc

LADO = 16
PIVO = (8, 8)
N = 16
FRENTE = (hexc("fee761"), hexc("feae34"), hexc("f77622"))   # banda esquerda, direita, haste
COSTAS = (hexc("feae34"), hexc("f77622"), hexc("be4a2f"))
BRANCO, AMARELO = hexc("ffffff"), hexc("fee761")
TOPO, BASE = 1, 14
ENTALHES = {6: -1, 10: 1}   # linha: lado da banda com o entalhe (-1 esquerda, 1 direita)


def _linha_da_pena(y):
    """(eixo, banda esquerda, banda direita) da linha y, em px antes do giro."""
    t = (y - TOPO) / float(BASE - TOPO)
    eixo = 1.1 * (1.0 - t) ** 2 - 0.3
    if t > 0.84:                           # canhao: so a haste
        return eixo, 0.0, 0.0
    w = 3.1 * math.sin(math.pi * min(1.0, (t + 0.06) / 0.9)) ** 0.7
    esq, dir_ = 1.0 * w, 0.72 * w
    if ENTALHES.get(y) == -1:
        esq -= 1.0
    if ENTALHES.get(y) == 1:
        dir_ -= 1.0
    return eixo, esq, dir_


def _pinta_linha(cv, y, cos_a, sin_a, cores):
    """Uma linha da pena girada; a espessura (1 px escuro) aparece do lado que vai para longe."""
    eixo, esq, dir_ = _linha_da_pena(y)
    cx = 7.5
    haste = cx + eixo * cos_a
    a, b = sorted((cx + (eixo - esq) * cos_a, cx + (eixo + dir_) * cos_a))
    for x in range(int(math.floor(a + 0.5)), int(math.ceil(b - 0.5)) + 1):
        do_lado_esq = (x + 0.5 < haste) == (cos_a > 0)
        cv.set(x, y, cores[0] if do_lado_esq else cores[1])
    cv.set(int(math.floor(haste)), y, cores[2])
    if esq + dir_ > 0 and abs(sin_a) > 0.3:
        borda = int(math.ceil(b - 0.5)) + 1 if sin_a < 0 else int(math.floor(a + 0.5)) - 1
        cv.set(borda, y, cores[2])


def _perfil(cv, sin_a):
    """De quina: a haste e a espessura de 1 px do lado que vai para longe."""
    for y in range(TOPO, BASE + 1):
        eixo, esq, _ = _linha_da_pena(y)
        x = int(math.floor(7.5 + 0.15 * eixo))
        cv.set(x, y, FRENTE[1] if sin_a > 0 else COSTAS[1])
        if esq > 1.0:
            cv.set(x + (1 if sin_a > 0 else -1), y, FRENTE[2] if sin_a > 0 else COSTAS[2])


def _reflexo(cv, f):
    """Faixa branca diagonal que atravessa a face de frente."""
    k = 4 + 3 * f
    for y in range(TOPO, BASE):
        x = k - y
        if cv.inside(x, y) and cv.px[y][x] in FRENTE[:2]:
            cv.px[y][x] = BRANCO


def _estrela(cv, f):
    if f not in (3, 4, 11):
        return
    x, y = (11, 2) if f != 11 else (3, 3)
    cv.set(x, y, BRANCO)
    if f != 4:
        return
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if cv.px[y + dy][x + dx] is None:
            cv.set(x + dx, y + dy, AMARELO)


def pena_quadro(f):
    ang = 2 * math.pi * f / N
    cos_a, sin_a = math.cos(ang), math.sin(ang)
    cv = Canvas(LADO, LADO)
    if abs(cos_a) < 0.2:
        _perfil(cv, sin_a)
    else:
        for y in range(TOPO, BASE + 1):
            _pinta_linha(cv, y, cos_a, sin_a, FRENTE if cos_a > 0 else COSTAS)
        if cos_a > 0.6:
            _reflexo(cv, f if f < 8 else f - 16)
    contorna(cv, CONTORNO)
    _estrela(cv, f)
    return cv


def pena_giro():
    return [pena_quadro(f) for f in range(N)]
