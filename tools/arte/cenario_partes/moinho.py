"""Corpo do moinho (grade de 32) e o retoque dele em 16x16."""
from itertools import product

from cenario_partes.retoque16 import VIZINHOS_4, amplia2, em16
from estilo import Desenho, P

MOINHO_CUBO = (80, 52)  # centro das pas, na tela do corpo
TIJOLOS = [(52, 92), (92, 100), (64, 124), (100, 128), (44, 168), (84, 176), (110, 164),
           (40, 204), (100, 210), (112, 190), (56, 188), (72, 84)]


def _varanda(d, W):
    # varanda de madeira (o trilho e retocado em 16x16: moinho_corpo16)
    d.rect(28, 132, 104, 4, P["madeira"], "varanda")
    for x in range(30, 132, 12):
        d.rect(x, 136, 3, 12, P["madeira"], "varanda")
    d.rect(24, 148, 112, 8, P["madeira"], "varanda")
    d.rect(24, 149, 112, 2, P["madeira_luz"], None, so=["varanda"])
    d.rect(24, 153, 112, 2, P["madeira_sombra"], None, so=["varanda"])
    # sombra da varanda no corpo
    cv = d.cv
    for y, x in product(range(156, 162), range(W)):
        if cv.part[y][x] == "corpo":
            cv.px[y][x] = P["creme_sombra"]


def _porta_e_telhado(d, H):
    # porta em arco
    d.rect(66, 198, 28, H - 198, P["madeira"], "porta")
    d.elipse(80, 198, 14, 10, P["madeira"], "porta")
    d.rect(79, 190, 2, H - 190, P["madeira_sombra"], None, so=["porta"])
    d.rect(84, 216, 3, 3, P["amarelo"], None, so=["porta"])
    # telhado (chapeu) vermelho
    d.poli([(32, 78), (46, 44), (80, 24), (114, 44), (128, 78)], P["vermelho"], "telhado")
    d.sombra("telhado", P["vermelho_sombra"], dx=14, dy=6)
    d.luz("telhado", P["vermelho_luz"], dx=6, dy=0)


def moinho_corpo():
    W, H = 160, 240
    d = Desenho(W, H)
    d.poli([(20, H), (46, 72), (114, 72), (140, H)], P["creme"], "corpo")
    d.sombra("corpo", P["creme_sombra"], dx=14, dy=0)
    d.luz("corpo", P["creme_luz"], dx=6, dy=0)
    for bx, by in TIJOLOS:
        d.rect(bx, by, 9, 3, P["creme_sombra"], None, so=["corpo"])
    # janela em arco
    d.rect(72, 100, 16, 20, P["janela"], "vidro")
    d.elipse(80, 100, 8, 6, P["janela"], "vidro")
    d.rect(68, 120, 24, 4, P["creme_luz"], "peitoril")
    _varanda(d, W)
    _porta_e_telhado(d, H)
    d.contorno({"corpo": P["contorno_creme"], "telhado": P["contorno_vermelho"],
                "varanda": P["contorno_madeira"], "porta": P["contorno_madeira"],
                "vidro": P["contorno_creme"], "peitoril": P["contorno_creme"]},
               juntas=[("telhado", "corpo"), ("varanda", "corpo"), ("porta", "corpo"),
                       ("vidro", "corpo"), ("peitoril", "corpo")])
    return d


def _linha_cheia(cv, y, c, so_meio=True):
    xs = [x for x in range(cv.w) if cv.px[y][x] is not None]
    for x in range(xs[0] + 1 if so_meio else xs[0], xs[-1] if so_meio else xs[-1] + 1):
        cv.px[y][x] = c


def moinho_corpo16():
    """Moinho em 16x16 com os detalhes retocados depois da reducao: arco da porta fechado,
    trilho da varanda continuo (contorno em cima, madeira embaixo), viga de baixo com o
    contorno inteiro e as linhas de contorno do telhado e da varanda sem pixel de outra cor."""
    cv, cor = em16(moinho_corpo().cv)
    esc_mad = cor(P["contorno_madeira"])
    mad = cor(P["madeira"])
    esc_tel = cor(P["contorno_vermelho"])
    creme = {cor(P["creme"]), cor(P["creme_luz"]), cor(P["creme_sombra"])} - {None}
    _linha_cheia(cv, 78 // 2 - 1, esc_tel, False)   # base do telhado
    _linha_cheia(cv, 132 // 2, esc_mad, False)      # topo do trilho
    _linha_cheia(cv, 132 // 2 + 1, mad)             # trilho (madeira continua)
    _linha_cheia(cv, 148 // 2, esc_mad, False)      # topo da viga
    _linha_cheia(cv, 156 // 2 - 1, esc_mad, False)  # base da viga
    # arco da porta: creme encostado (4-viz.) na madeira da porta vira contorno
    porta = {mad, cor(P["madeira_sombra"]), cor(P["amarelo"])}
    troca = [(x, y) for y, x in product(range(180 // 2, 204 // 2), range(60 // 2, 100 // 2))
             if cv.px[y][x] in creme and any(cv.get(x + dx, y + dy) in porta for dx, dy in VIZINHOS_4)]
    for x, y in troca:
        cv.px[y][x] = esc_mad
    return amplia2(cv)
