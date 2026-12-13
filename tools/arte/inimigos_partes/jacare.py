"""Jacare comum: 32x14 no jogo (64x28 na grade de 32), desenhado direto em pixels do jogo como o
jacare chefe: mesmo verde (#3e8948, contorno #193c3e), barriga creme fixa, olho amarelo numa
saliencia em cima da cabeca, crista de dentinhos de 2 px com 2 px de vao, cauda com verde ate
perto da ponta. Mordida: a maxila gira em volta do canto da boca; miolo vermelho chapado, dentes
brancos de 1 px a cada 3 px so nas beiradas."""
import math

from estilo import Desenho
from inimigos_partes.cores import E_AMARELO, E_BRANCO, E_CREME, E_PRETO, E_VERMELHO
from inimigos_partes.desenho_16 import amplia2
from pixelkit.paleta import hexc

J_COR, J_LONGE, J_ESC, J_LUZ = hexc("3e8948"), hexc("265c42"), hexc("193c3e"), hexc("63c74d")
J_BARRIGA, J_DENTE, J_BOCA, J_OLHO = E_CREME, E_BRANCO, E_VERMELHO, E_AMARELO
J_W, J_H = 64, 28
# colunas das pernas (de tras para a frente): perto, longe, perto, longe, com 1 px de vao
J_PERNAS = ((8, "perna"), (12, "perna_longe"), (16, "perna"), (20, "perna_longe"))
J_ABRE_MAX = 5  # px que a ponta da maxila sobe na mordida toda aberta


def _perna_jacare(d, x, no_ar, cor, parte):
    """Perna curta de 3 px de largura (contorno + 1 px de miolo + contorno) que sai de baixo
    do corpo; no ar (remada) a pata sobe 1 px. Fica sempre na mesma coluna, entao o vao de
    1 px entre as quatro pernas nunca fecha."""
    d.rect(x, 9, 3, 3 if no_ar else 4, cor, parte)


def _sobe(x, nivel):
    """Quantos px a maxila subiu na coluna x (mais na ponta; a ponta tem 2 px iguais)."""
    return int(round(nivel * (min(x, 29) - 21) / 8.0)) if x > 21 else 0


def _cauda_e_corpo(d, fase, nado):
    """Cauda que afina da base (5 px) para a ponta (3 px, ainda com verde dentro; so a ponta,
    4 colunas, ondula 1 px como no jacare chefe), corpo baixo e comprido, crista serrilhada e
    mandibula parada."""
    tops = {}
    ponta = int(round(math.sin(fase))) if nado else 0
    for x in range(0, 10):
        alt = 3 if x < 3 else (4 if x < 6 else 5)
        top = 10 - alt + (ponta if x < 4 else 0)
        tops[x] = top
        d.rect(x, top, 1, alt, J_COR, "corpo")
    d.rect(9, 5, 13, 5, J_COR, "corpo")
    # crista: dentinhos de 2 px com 2 px de vao (viram um serrilhado do contorno)
    for x in (10, 14, 18):
        d.rect(x, 4, 2, 1, J_COR, "corpo")
    d.rect(5, tops[5] - 1, 2, 1, J_COR, "corpo")
    d.rect(20, 8, 11, 2, J_COR, "corpo")


def _maxila(d, nivel):
    """Maxila que sobe em degraus (abertura em px na ponta: 0 a J_ABRE_MAX). Aberta, a mandibula
    ganha 1 linha a mais em cima (contorno / creme / contorno) e a boca e o vao vermelho entre
    a maxila e esse contorno."""
    for x in range(20, 32 if not nivel else 31):  # aberta: ponta reta em x=30, sem degrau
        top = (5 if (x <= 28 or nivel) else 6) - _sobe(x, nivel)
        fundo = 8 - _sobe(x, nivel)  # 1a linha abaixo da maxila (que tem sempre 3 linhas)
        d.rect(x, top, 1, fundo - top, J_COR, "maxila")
        if not _sobe(x, nivel):
            continue
        d.rect(x, 7, 1, 1, J_COR, "corpo")  # linha de cima da mandibula
        if fundo < 7 and x <= 30:
            d.rect(x, fundo, 1, 7 - fundo, J_BOCA, "boca")


def _contorno_jacare(d):
    d.contorno({"corpo": J_ESC, "maxila": J_ESC, "perna": J_ESC, "perna_longe": J_ESC, "boca": J_ESC},
               juntas=[("maxila", "corpo"), ("perna", "corpo"), ("perna_longe", "corpo"),
                       ("maxila", "boca"), ("corpo", "boca")])


def _mandibula_aberta(cv, nivel):
    """Contorno / creme / contorno em toda a parte da mandibula que abriu."""
    for x in range(20, 31):
        if not _sobe(x, nivel):
            continue
        cv.px[7][x] = J_ESC
        if x < 30:
            cv.px[8][x] = J_BARRIGA


def _primeiro_contorno(cv, x):
    """1a linha (de cima) da coluna x com o contorno das costas (corpo ou maxila)."""
    for y in range(1, J_H // 2 - 1):
        if cv.px[y][x] == J_ESC and cv.part[y][x] in ("corpo", "maxila"):
            return y
    return None


def _luz_das_costas(cv):
    """1 px mais claro na linha logo abaixo do contorno das costas."""
    for x in range(1, 30):
        y = _primeiro_contorno(cv, x)
        if y is None:
            continue
        if cv.px[y + 1][x] == J_COR and cv.px[y - 1][x] is None:
            cv.px[y + 1][x] = J_LUZ


def _olho(cv, ex, ey):
    """Amarelo em L com a pupila no canto de baixo, fixo no miolo da saliencia."""
    cv.px[ey + 1][ex + 1] = J_OLHO
    cv.px[ey + 1][ex + 2] = J_OLHO
    cv.px[ey + 2][ex + 1] = J_OLHO
    cv.px[ey + 2][ex + 2] = E_PRETO
    cv.px[ey + 1][ex + 3] = J_LUZ
    cv.px[ey + 2][ex + 3] = J_COR


def _y_da_maxila(part, tx):
    """Linha mais baixa da maxila na coluna tx (a linha da boca fechada)."""
    for y in range(J_H // 2 - 1, 0, -1):
        if part[y][tx] == "maxila":
            return y
    return None


def _dentes(cv, nivel):
    """1 px branco, separados (nenhum encosta em outro, nem na diagonal)."""
    dentes = []

    def poe(x, y):
        if any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in dentes):
            return
        cv.px[y][x] = J_DENTE
        dentes.append((x, y))
    if not nivel:  # fechada: na linha da boca
        lugares = [(tx, _y_da_maxila(cv.part, tx)) for tx in (23, 26)]
        for tx, y in [(tx, y) for tx, y in lugares if y is not None]:
            poe(tx, y)
        return
    for tx in (26, 29):  # de cima: pendem da maxila, se a boca tem 2+ linhas ali
        if _sobe(tx, nivel) - 1 >= 2:
            poe(tx, 8 - _sobe(tx, nivel))
    for tx in (28, 25):  # de baixo: em cima do contorno da mandibula, se cabem
        if _sobe(tx, nivel) >= 4:
            poe(tx, 6)


def jacare(quadro):
    """quadros 0..15 = nadando (a cauda ondula e as pernas remam); 16..31 = mordida (a boca
    abre de 0 a 26 graus; o jogo escolhe o quadro pela abertura)."""
    d = Desenho(J_W // 2, J_H // 2)
    nado = quadro < 16
    fase = 2 * math.pi * (quadro if nado else 0) / 16.0
    abre = 0.0 if nado else 26.0 * (quadro - 16) / 15.0  # graus que a maxila abre
    # remada em diagonal: perto-de-tras com longe-da-frente, depois as outras duas
    s = math.sin(fase) if nado else 0.0
    ar = (s > 0.3, s < -0.3, s < -0.3, s > 0.3)
    _cauda_e_corpo(d, fase, nado)
    nivel = int(round(J_ABRE_MAX * abre / 26.0))
    _maxila(d, nivel)
    # saliencia do olho: 5x4 de cantos de cima cortados (o miolo tem 2 linhas, entao a pupila
    # fica cercada de amarelo/verde e nunca encosta no contorno)
    ex, ey = 21, 2 - _sobe(23, nivel)
    d.rect(ex, ey, 5, 4, J_COR, "maxila")
    d.apaga([(ex, ey), (ex + 4, ey)])
    # barriga: uma linha creme fixa embaixo do corpo e da mandibula
    d.rect(9, 8, 21, 1, J_BARRIGA, None, so=["corpo"])
    for (x, parte), no_ar in zip(J_PERNAS, ar):  # as de longe mais escuras
        _perna_jacare(d, x, no_ar, J_COR if parte == "perna" else J_LONGE, parte)
    _contorno_jacare(d)
    cv = d.cv
    if nivel:
        _mandibula_aberta(cv, nivel)
    _luz_das_costas(cv)
    _olho(cv, ex, ey)
    _dentes(cv, nivel)
    return amplia2(cv)
