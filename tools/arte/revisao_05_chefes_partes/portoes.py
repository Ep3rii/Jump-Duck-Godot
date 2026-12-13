"""Portoes das arenas (16x48): 16 quadros, 0 = aberto ... 15 = fechado, com as alturas de
objetos_partes (PORTAO_ALTURAS); os quadros cheios do fim (10, 12, 14, 15) sao desenhos
diferentes (juncos balancando / brilho descendo pelas barras e faiscas no chao). Contorno:
barranco 3e2731 com a grama em 193c3e; grade de ferro em 181425."""
from chefes_partes.desenho import CRUZ, vazio
from objetos_partes import cores as ob_cores
from objetos_partes import portoes as ob_portoes
from pixelkit.canvas import Canvas
from revisao_05_chefes_partes.cores import AMARELO, BRANCO, C_FOLHA, C_PEDRA, POEIRA
from revisao_05_chefes_partes.grade import pixels

PW, PH = ob_portoes.PORTAO_W, ob_portoes.PORTAO_H
ALTURAS = ob_portoes.PORTAO_ALTURAS
# quadros cheios do fim: os juncos balancam depois do baque e assentam no 15
JUNCOS_INCLINA = {9: (1, 0), 10: (-1, -1), 11: (-1, 0), 12: (1, 1), 13: (1, 0), 14: (-1, 0), 15: (0, 0)}
BRILHO_NAS_BARRAS = {10: 3, 11: 10, 12: 17, 13: 24, 14: 31}
FAISCAS = {10: ((0, 47, AMARELO), (5, 47, BRANCO), (10, 47, AMARELO), (15, 47, BRANCO)),
           12: ((0, 46, AMARELO), (15, 46, AMARELO)),
           14: ((5, 47, POEIRA), (10, 47, POEIRA))}


def _corta(cheio, h, de_baixo):
    cv = Canvas(PW, PH)
    for y in range(PH):
        sy = y - (PH - h) if de_baixo else y + (PH - h)
        if 0 <= sy < PH:
            cv.px[y][:] = cheio.px[sy][:PW]
    return cv


def _borda_troca(cv, de, para):
    mud = [(x, y) for y, x in pixels(cv)
           if cv.px[y][x] == de and any(vazio(cv, x + dx, y + dy) for dx, dy in CRUZ)]
    for x, y in mud:
        cv.px[y][x] = para


def _fazenda_cheio(inclina=(0, 0)):
    """Barranco de objetos_partes com os dois juncos inclinados (deslocamento da ponta): tira os
    juncos originais (linhas 0..3 nas colunas 6 e 11) e redesenha inclinados."""
    cv = ob_portoes.portao_fazenda_cheio()
    for x, y in [(x, y) for x in (6, 11) for y in range(0, 4)]:
        if cv.px[y][x] in (ob_cores.E_VERDE_L, ob_cores.E_GRAMA_ESC):
            cv.px[y][x] = None
    for (x, h), lean in zip(((6, 4), (11, 3)), inclina):
        for t in range(h + 1):  # t = 0 base (linha 3) .. h ponta
            dx = int(round(lean * t / h)) if h else 0
            cv.px[3 - t][x + dx] = ob_cores.E_GRAMA_ESC if t == h else ob_cores.E_VERDE_L
    return cv


def portao_fazenda(q):
    cv = _corta(_fazenda_cheio(JUNCOS_INCLINA.get(q, (0, 0))), ALTURAS[q], True)
    if q in (10, 12):  # torrao de terra soltando pela lateral
        y = 14 if q == 10 else 24
        for x in [x for x in (0, 15) if cv.px[y][x] is None]:
            cv.px[y][x] = ob_cores.E_TERRA_S if x == 0 else ob_cores.E_CONT
    _borda_troca(cv, ob_cores.E_GRAMA_ESC, C_FOLHA)
    # laterais da tampa de grama (abaixo das 2 linhas de cima) no contorno da terra: o barranco
    # le como um bloco so de terra com a grama por cima
    for y, x in [(y, x) for y in range(2, PH) for x in (1, 14)]:
        if cv.px[y][x] == C_FOLHA and cv.px[y - 2][x] is not None:
            cv.px[y][x] = ob_cores.E_CONT
    return cv


def _brilho_nas_barras(cv, y0):
    """Brilho descendo pelas barras depois do baque."""
    for x0 in (1, 6, 11):
        y = y0 + (x0 // 5)
        if cv.px[y][x0 + 1] != ob_cores.E_PEDRA_L:
            continue
        cv.px[y][x0 + 1] = BRANCO
        if cv.px[y + 1][x0 + 1] == ob_cores.E_PEDRA_L:
            cv.px[y + 1][x0 + 1] = BRANCO


def portao_torre(q):
    cv = _corta(ob_portoes.portao_torre_cheio(), ALTURAS[q], False)
    _borda_troca(cv, ob_cores.E_FERRO_ESC, C_PEDRA)
    if q in BRILHO_NAS_BARRAS:
        _brilho_nas_barras(cv, BRILHO_NAS_BARRAS[q])
    for x, y, c in FAISCAS.get(q, ()):  # faiscas no chao (linha vazia de baixo)
        if cv.px[y][x] is None:
            cv.px[y][x] = c
    return cv
