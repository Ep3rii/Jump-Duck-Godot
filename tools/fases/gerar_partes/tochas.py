"""Tochas de parede: onde uma tocha cabe e o espalhamento automatico (tochas_auto)."""
import math

from gerar_partes.catalogo_objetos import AFASTA_TOCHA, TOCHA
from gerar_partes.decor_torre import caixa_decor
from gerar_partes.tiles import T


def _tocha_esbarra(x, y, obj):
    """O objeto ja posto atrapalha a tocha em (x, y)? (fica na frente dela ou encosta no desenho)"""
    tipo, nome, (ox, oy), props = obj
    meia = AFASTA_TOCHA.get(tipo)
    if meia is None:
        return False
    if tipo == "decoracao" and props.get("tipo") == TOCHA:
        return False
    cx = caixa_decor(props.get("tipo"), props) if tipo == "decoracao" else None
    if cx is not None:
        # decoracao da torre: so nao pode encostar no desenho da tocha (folga de 6 px)
        x0, x1, y0, y1 = cx
        return ox + x0 - 6 < x + 8 and x - 8 < ox + x1 + 6 and oy + y0 - 6 < y + 5 and y - 15 < oy + y1 + 6
    if tipo == "decoracao" and props.get("tipo") == 13:
        meia = 40  # trono
    perto_em_y = -24 <= oy - y <= 96 or tipo == "decoracao"  # estandarte pende do alto
    return abs(ox - x) < meia and perto_em_y


def tocha_ok(fase, x, y, tochas=(), dist_min=0.0):
    """A tocha em (x, y) cabe na parede: o desenho (x-4..x+4, y-13..y+3) com 4 px de folga
    dos lados nao encosta em tile nenhum, nao fica atras de item/placa/porta e fica longe
    das outras tochas."""
    if not fase.livre(x - 8, y - 15, x + 8, y + 5):
        return False
    if any(_tocha_esbarra(x, y, o) for o in fase.objs):
        return False
    return all(math.hypot(tx - x, ty - y) >= dist_min for tx, ty in tochas)


def tochas_auto(fase, dist_min=150.0, altura=40, col_min=2, evita=()):
    """Espalha tochas de parede: sobre cada piso, 'altura' px acima dele (2 a 3 blocos), com
    pelo menos dist_min px entre elas (em media uma a cada ~10 colunas), longe das bordas
    da sala, dos itens e placas e dos retangulos 'evita' (x0, y0, x1, y1 em px)."""
    tochas = [(o[2][0], o[2][1]) for o in fase.objs
              if o[0] == "decoracao" and o[3].get("tipo") == TOCHA]
    for (cx, cy) in fase.superficies():
        if cx < col_min or cx > fase.mapa.cols - 1 - col_min:
            continue
        x, y = cx * T + 8, cy * T - altura
        if y - 16 < 0:
            continue
        if any(a <= x < c and b <= y < d for a, b, c, d in evita):
            continue
        if not fase.livre(cx * T, y, cx * T + T, cy * T):
            continue  # o espaco entre o piso e a tocha tem de ser aberto
        if tocha_ok(fase, x, y, tochas, dist_min):
            fase.tocha(x, y)
            tochas.append((x, y))
    return len(tochas)
