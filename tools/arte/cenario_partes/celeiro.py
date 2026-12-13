"""Celeiro do cenario (grade de 32) e o retoque dele em 16x16 (telhado e pe do portao)."""
from itertools import product

from cenario_partes.retoque16 import amplia2, em16
from estilo import Desenho, P
from pixelkit.paleta import na_paleta

CONTORNOS_CELEIRO = {"parede": P["contorno_vermelho"], "telhado": P["contorno_madeira"],
                     "friso": P["contorno_cinza"], "porta": P["contorno_vermelho"],
                     "vidro": P["janela"]}
JUNTAS_CELEIRO = [("telhado", "parede"), ("porta", "friso"), ("vidro", "friso")]


def sombra_da_aba(cv, W, H, alcance):
    """Sombra da aba do telhado na fachada (a luz vem de cima): parede ate 'alcance' px abaixo."""
    for y, x in product(range(H), range(W)):
        if cv.part[y][x] == "parede" and any(
                0 <= y - j < H and cv.part[y - j][x] == "telhado" for j in range(1, alcance + 1)):
            cv.px[y][x] = P["vermelho_sombra"]


def _portao_e_janela(d, H):
    # portao de duas folhas com X
    d.rect(100, 122, 104, H - 122, P["branco"], "friso")
    for px in (106, 154):
        d.rect(px, 128, 44, H - 128, P["vermelho_sombra"], "porta")
        for t in range(3):
            d.linha(px, 128 + t, px + 43 - 0, H - 1 - 2 + t, P["branco"], so=["porta"])
            d.linha(px + 43, 128 + t, px, H - 1 - 2 + t, P["branco"], so=["porta"])
        d.linha(px, 129, px + 43, H - 2, P["branco"], so=["porta"], grossura=3)
        d.linha(px + 43, 129, px, H - 2, P["branco"], so=["porta"], grossura=3)
    # janela do sotao
    d.rect(130, 50, 44, 40, P["branco"], "friso")
    d.rect(136, 56, 32, 28, P["janela"], "vidro")
    d.rect(150, 56, 4, 28, P["branco"], "friso")
    d.rect(136, 68, 32, 4, P["branco"], "friso")


def celeiro():
    W, H = 304, 216
    d = Desenho(W, H)
    # telhado (aba) e fachada
    d.poli([(2, 122), (40, 46), (152, 0), (264, 46), (302, 122), (288, 122), (288, 110), (16, 110),
            (16, 122)], P["madeira"], "telhado")
    d.poli([(16, 110), (50, 58), (152, 16), (254, 58), (288, 110)], P["vermelho"], "parede")
    d.rect(16, 110, 272, H - 110, P["vermelho"], "parede")
    # tabuas
    for x in range(32, 288, 16):
        d.rect(x, 20, 1, H, P["vermelho_sombra"], None, so=["parede"])
    d.sombra("parede", P["vermelho_sombra"], dx=12, dy=0)
    d.luz("parede", P["vermelho_luz"], dx=4, dy=0)
    sombra_da_aba(d.cv, W, H, 6)
    d.sombra("telhado", P["madeira_sombra"], dx=0, dy=5)
    d.luz("telhado", P["madeira_luz"], dx=0, dy=3)
    # friso branco na altura do beiral
    d.rect(17, 110, 270, 6, P["branco"], "friso")
    d.rect(17, 114, 270, 2, P["branco_sombra"], None, so=["friso"])
    _portao_e_janela(d, H)
    d.contorno(CONTORNOS_CELEIRO, juntas=JUNTAS_CELEIRO)
    return d


def _aba_esquerda(row, cheios, cores, parede):
    """Retoca a aba esquerda da linha; False se a linha nao e da aba ingreme (pula a direita)."""
    esc, luz, mad, som = cores
    a = cheios[0]
    b = next((x for x in range(a, len(row)) if row[x] in parede), None)
    if b is None or row[a] != esc or not 4 <= b - a <= 12:
        return False
    if any(row[x] not in cores for x in range(a, b)):
        return False  # linha que ja passou do beiral (friso)
    for x in range(a + 1, b):
        row[x] = mad
    row[a + 1] = luz
    row[b - 2], row[b - 1] = som, esc
    return True


def _aba_direita(row, cheios, cores, parede):
    """Espelho da esquerda, sem luz: a luz vem da esquerda."""
    esc, _, mad, som = cores
    a = cheios[-1]
    b = next((x for x in range(a, -1, -1) if row[x] in parede), None)
    if b is None or row[a] != esc or not 4 <= a - b <= 12:
        return
    if any(row[x] not in cores for x in range(b + 1, a + 1)):
        return
    for x in range(b + 1, a):
        row[x] = mad
    row[b + 2], row[b + 1] = som, esc


def _retoca_abas(cv, cores, parede):
    """Em cada linha da aba ingreme fica, de fora para dentro: contorno, luz (so na esquerda),
    madeira, 1 px de sombra, 1 px de contorno, parede."""
    for y in range(cv.h):
        row = cv.px[y]
        cheios = [x for x in range(cv.w) if row[x] is not None]
        if cheios and _aba_esquerda(row, cheios, cores, parede):
            _aba_direita(row, cheios, cores, parede)


def _fio_de_luz(cv, esc, luz, mad):
    """Fio de luz continuo na aba esquerda inteira, ate o beiral."""
    for y in range(cv.h):
        row = cv.px[y]
        cheios = [x for x in range(cv.w) if row[x] is not None]
        if cheios and row[cheios[0]] == esc and cv.get(cheios[0] + 1, y) == mad:
            row[cheios[0] + 1] = luz


def _pe_do_portao(cv, cinza):
    """O pe do portao (friso branco) fecha no contorno da parede, nao em cinza."""
    base = cv.px[cv.h - 1]
    cont = {}
    for c in base:
        if c is not None:
            cont[c] = cont.get(c, 0) + 1
    fundo = max(cont, key=cont.get)
    for x in range(cv.w):
        if base[x] is not None and base[x] == cinza:
            base[x] = fundo


def celeiro16(d=None):
    """Celeiro em 16x16 com o telhado retocado: na aba ingreme a reducao tira o contorno entre
    a sombra do telhado e a parede e o fio de luz. E o pe do portao fecha no contorno."""
    cv, cor0 = em16((d or celeiro()).cv)

    def cor(c):  # cor que sumiu na reducao (o fio de luz do celeiro de fundo): a da paleta
        return cor0(c) or na_paleta(c)
    cores = (cor(P["contorno_madeira"]), cor(P["madeira_luz"]), cor(P["madeira"]),
             cor(P["madeira_sombra"]))
    parede = {cor(P["vermelho"]), cor(P["vermelho_sombra"]), cor(P["vermelho_luz"])} - {None}
    _retoca_abas(cv, cores, parede)
    _fio_de_luz(cv, cores[0], cores[1], cores[2])
    _pe_do_portao(cv, cor(P["contorno_cinza"]))
    return amplia2(cv)
