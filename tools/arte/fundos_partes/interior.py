"""Por dentro da torre: parede de tijolos, janela em arco, coluna e estandarte do gaviao.
A parede do fundo fica ESCURA (#262b44 com tijolos claros #3a4466 e rejunte #181425) para se
separar do piso de pedra jogavel (tons de #5a6988 para cima) e dos personagens."""
from itertools import product

from pixelkit.canvas import Canvas
from estilo import Desenho
from fundos_partes.contorno import contorna
from fundos_partes.cores import E
from fundos_partes.grade import amplia

PAREDE = E["262b44"]
PAREDE_LUZ = E["3a4466"]
PAREDE_ESC = E["262b44"]
REJUNTE = E["181425"]


def parede():
    """Bloco de 128 px da parede de tijolos do fundo (emenda nos quatro lados). Tudo em blocos de
    2 na grade de 32 (1 px do jogo)."""
    S = 128
    cv = Canvas(S, S)
    for y, x in product(range(S), range(S)):
        cv.px[y][x] = REJUNTE
    for r, c in product(range(8), range(-1, 5)):
        _tijolo(cv, r, c, S)
    return cv


def _tijolo(cv, r, c, S):
    y0 = r * 16
    desloc = 16 if r % 2 else 0
    x0 = c * 32 + desloc
    h = ((c % 4) * 31 + r * 17) % 7  # c=-1 e c=3 sao o mesmo tijolo cortado na emenda
    cor = PAREDE_LUZ if h == 0 else (PAREDE_ESC if h == 3 else PAREDE)
    for y, x in product(range(y0 + 2, y0 + 16), range(x0 + 2, x0 + 32)):
        if 0 <= x < S:
            cv.px[y][x] = cor
    if cor == PAREDE_LUZ:
        return
    # fio de luz de 1 px em cima dos tijolos escuros
    for x in range(x0 + 2, x0 + 32):
        if 0 <= x < S:
            cv.px[y0 + 2][x] = cv.px[y0 + 3][x] = PAREDE_LUZ


def janela_torre():
    """Janela em arco (o vidro e transparente: o ceu da hora da fase aparece atras). Moldura no
    tom da parede do fundo, um degrau mais clara, longe das cores do piso."""
    W, H = 72, 112
    d = Desenho(W, H)
    # sem #5a6988 (cor do contorno do pato e do piso de pedra): o filete de luz de 1 px que
    # sobrava no alto do arco (22,3) era o unico pixel dela e lia como sujeira
    pedra, pedra_s = E["3a4466"], E["262b44"]
    d.rect(4, 36, 64, 68, pedra, "moldura")
    d.elipse(36, 36, 32, 32, pedra, "moldura")
    d.rect(0, 100, 72, 12, pedra, "peitoril")
    d.sombra("moldura", pedra_s, dx=6, dy=0)
    d.sombra("peitoril", pedra_s, dx=0, dy=4)
    vidro = set(d.cv.mask_rect(14, 38, 44, 62)) | set(d.cv.mask_ellipse(36, 38, 22, 22))
    d.apaga(vidro)
    d.rect(34, 12, 4, 90, pedra_s, "grade")
    d.rect(12, 60, 48, 4, pedra_s, "grade")
    esc = E["181425"]
    d.contorno({"moldura": esc, "peitoril": esc, "grade": esc}, juntas=[("peitoril", "moldura")])
    return d.cv


def coluna():
    """Trecho de 128 px de altura da coluna (emenda em cima e embaixo), com um anel no meio.
    Desenhada em pixels do jogo (28x64): um degrau mais clara que a parede do fundo, ainda
    longe das cores do piso."""
    W, H = 28, 64
    cv = Canvas(W, H)
    base, luz, som, esc = E["3a4466"], E["5a6988"], E["262b44"], E["181425"]
    for y in range(H):
        for x in range(3, 25):
            cv.px[y][x] = luz if x == 4 else (som if x >= 19 else base)
        cv.px[y][3] = esc
        cv.px[y][24] = esc
    for y in range(28, 36):  # anel
        for x in range(0, W):
            cv.px[y][x] = luz if (y == 29 and x < 22) else (som if (x >= 22 or y == 34) else base)
        cv.px[y][0] = esc
        cv.px[y][W - 1] = esc
    for x in range(W):
        cv.px[28][x] = esc
        cv.px[35][x] = esc
    for y in range(36, 38):  # sombra do anel na coluna
        for x in range(4, 24):
            cv.px[y][x] = som
    return amplia(cv)


def bandeira():
    """Estandarte do gaviao pendurado na parede, em pixels do jogo (20x44): pano vermelho #e43b44
    com luz #f6757a a esquerda, sombra #a22633 de 2 px a direita, contorno #3e2731 e o V amarelo."""
    W, H = 20, 44
    cv = Canvas(W, H)
    haste = {(x, y) for x in range(0, 20) for y in range(0, 3)}
    for x, y in haste:
        cv.px[y][x] = E["b86f50"] if y < 2 else E["733e39"]
    contorna(cv, haste, E["3e2731"])
    pano = set()
    for y, x in product(range(3, 39), range(2, 18)):
        corte = y - 31  # corte em V na ponta de baixo
        if corte > 0 and abs(x + 0.5 - 10) < corte * 8 / 7.0:
            continue
        pano.add((x, y))
    for x, y in pano:
        cv.px[y][x] = E["f6757a"] if x == 3 else (E["a22633"] if x >= 15 else E["e43b44"])
    for x in range(3, 17):
        cv.px[3][x] = E["a22633"]  # sombra da haste no pano
    contorna(cv, pano, E["3e2731"])
    _emblema(cv)
    return amplia(cv)


def _emblema(cv):
    """V amarelo (asas do gaviao), 2 px de traco, sombra laranja de 1 px embaixo."""
    v = set()
    for k, g in product(range(7), (0, 1)):
        v.add((5 + (k * 4) // 6 + g, 11 + k))
        v.add((14 - (k * 4) // 6 - g, 11 + k))
    for x, y in v:
        cv.px[y][x] = E["fee761"]
    for x, y in v:
        if (x, y + 1) not in v:
            cv.px[y + 1][x] = E["feae34"]
