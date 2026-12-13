"""Contas de fisica do brejo_fases.py: alcance horizontal do pulo e voo da caixa arremessada."""
from itertools import product

from alcance_pulo_partes.fisica import SPD_PULO
from brejo_fases_partes.dados import T


def _distancia_do_pulo(q2, sobe, vel):
    """Distancia horizontal ate o pe voltar a 'sobe' px acima da saida (2o pulo no quadro q2,
    ou so o simples com q2 None), ou None se nao volta em 400 quadros."""
    y, vy, x, t = 0.0, SPD_PULO, 0.0, 0
    while t < 400:
        t += 1
        if q2 is not None and t == q2:
            vy = SPD_PULO
        vy = min(vy + 0.25, 6.0)
        y += vy
        x += vel
        if vy > 0 and y >= -sobe:
            return x
    return None


def alcance(sobe, pulos=2, vel=2.0):
    """Maior distancia horizontal (px) de um pulo (simples ou duplo, o 2o pulo no melhor quadro)
    que termina 'sobe' px acima do ponto de saida (negativo = abaixo). Fisica do player.gd:
    pulo SPD_PULO (-3.75), gravidade 0.25, queda maxima 6, corrida 2 px/quadro."""
    melhor = -1.0
    for q2 in ([None] if pulos == 1 else range(1, 40)):
        x = _distancia_do_pulo(q2, sobe, vel)
        if x is not None:
            melhor = max(melhor, x)
    return melhor


def _caixa_bate(cells, px, py):
    """A caixa (16x16, origem no meio da base) em (px, py) encosta em alguma celula?"""
    X, Y = round(px), round(py)
    colunas = range(int((X - 8) // T), int((X + 7) // T) + 1)
    linhas = range(int((Y - 16) // T), int((Y - 1) // T) + 1)
    return any((cx, cy) in cells for cx, cy in product(colunas, linhas))


def _encosta_x(cells, x, y, vx):
    """Anda pixel a pixel ate encostar na parede (como o move_x da caixa.gd)."""
    g = 0
    while not _caixa_bate(cells, x + (1 if vx > 0 else -1), y) and g < 16:
        x += 1 if vx > 0 else -1
        g += 1
    return x


def _encosta_y(cells, x, y, vy):
    """Arredonda o y e anda pixel a pixel ate encostar no chao ou no teto."""
    y = round(y)
    passo = 1 if vy > 0 else -1
    g = 0
    while not _caixa_bate(cells, x, y + passo) and g < 64:
        y += passo
        g += 1
    return y


def _cai(cells, x, y, vy):
    """Um quadro de queda com a gravidade: devolve (y, vy, pousou). Batendo no teto, vy zera."""
    vy = min(vy + 0.25, 6.0)
    if not _caixa_bate(cells, x, y + vy):
        return y + vy, vy, False
    y = _encosta_y(cells, x, y, vy)
    if vy > 0:
        return y, vy, True
    return y + 0.0, 0.0, False


def voo_caixa(cells, x, fundo, dir=1):
    """Onde para a caixa arremessada (caixa.gd: THROW_SPEED (3.5,-2.5), gravidade 0.25,
    queda maxima 6) saindo com a base em (x, fundo). Devolve (x, y) parada, 'fora' (caiu do
    mapa: caixa.gd a devolve sozinha) ou None (sem espaco para soltar)."""
    if _caixa_bate(cells, x, fundo):
        return None
    vx, vy, y = 3.5 * dir, -2.5, float(fundo)
    for _ in range(600):
        if vx and _caixa_bate(cells, x + vx, y):
            x = _encosta_x(cells, x, y, vx)
            vx = 0
        x += vx
        y, vy, pousou = _cai(cells, x, y, vy)
        if pousou:
            return (round(x), round(y))
        if y > 352 + 64:
            return "fora"
    return "fora"
