"""Decoracao da torre: tipos, caixa ocupada de cada peca e onde ela fica presa."""

# Decoracao da torre (decoracao.gd tipos 24..36, tools/arte/revisao_34_torre_decor.py): caixa
# ocupada (x0, x1, y0, y1) em px relativa a origem e onde a peca fica presa. CHAO = origem no
# meio da base (a base assenta no piso); PAREDE = origem no meio da borda de cima (pendurada na
# parede do fundo, nao precisa de tile encostado); TETO = presa na borda de baixo de um tile.
ESTANTE, BARRIL, PILHA_BARRIS, ARMADURA, CORRENTES, TAPECARIA = 24, 25, 26, 27, 28, 29
CAIXOTES, RETRATO, JANELA_GRADE, TEIA, VELAS, CANDELABRO, ESCUDO = 30, 31, 32, 33, 34, 35, 36
AMEIA = 37  # terraco da fase 10 (revisao_39_ameia.py)
QUADROS, JANELA_QUEBRADA, VASO, MESA_MAPA, GAIOLA = 38, 39, 40, 41, 42  # revisao_44_torre_andares.py
CADEIRA, FONTE = 48, 49  # revisao_50_trono.py
DECOR_TORRE = {
    ESTANTE: ("chao", (-16, 16, -48, 0)), BARRIL: ("chao", (-8, 8, -18, 0)),
    PILHA_BARRIS: ("chao", (-20, 20, -32, 0)), ARMADURA: ("chao", (-12, 18, -46, 0)),
    CAIXOTES: ("chao", (-16, 16, -32, 0)), VELAS: ("chao", (-8, 8, -16, 0)),
    CANDELABRO: ("chao", (-9, 9, -40, 0)), TAPECARIA: ("parede", (-12, 12, 0, 56)),
    RETRATO: ("parede", (-12, 12, 0, 30)), JANELA_GRADE: ("parede", (-12, 12, 0, 32)),
    ESCUDO: ("parede", (-14, 14, 0, 28)), CORRENTES: ("teto", None), TEIA: ("teto", None),
    AMEIA: ("chao", (-8, 8, -24, 0)),
    QUADROS: ("parede", (-12, 12, 0, 24)), JANELA_QUEBRADA: ("parede", (-12, 12, 0, 32)),
    VASO: ("chao", (-8, 8, -20, 0)), MESA_MAPA: ("chao", (-20, 20, -24, 0)),
    GAIOLA: ("teto", (-10, 10, 0, 32)),
    CADEIRA: ("chao", (-8, 8, -32, 0)), FONTE: ("chao", (-24, 24, -48, 0)),
}
# colunas da parede do fundo, em px (torre_fundo.gd COLUNA_PRIMEIRA, COLUNA e COLUNA_A_CADA)
COLUNA_PRIMEIRA, COLUNA_LARGURA, COLUNA_A_CADA = 96, 32, 224
# pecas que acendem (contam no limite de luzes por tela de luz.gd)
DECOR_LUZ = (VELAS, CANDELABRO, JANELA_GRADE)
# letras da previa ascii
DECOR_LETRA = {ESTANTE: "e", BARRIL: "b", PILHA_BARRIS: "b", ARMADURA: "a", CAIXOTES: "c",
               VELAS: "v", CANDELABRO: "v", RETRATO: "r", JANELA_GRADE: "j", ESCUDO: "s",
               TAPECARIA: "~", CORRENTES: "|", TEIA: "w", AMEIA: "m",
               QUADROS: "q", JANELA_QUEBRADA: "j", VASO: "u", MESA_MAPA: "M", GAIOLA: "g",
               CADEIRA: "h", FONTE: "F"}


def cortada_por_coluna(x0, x1):
    """A peca pendurada de x0 a x1 (px do mundo) fica atravessada por uma coluna da parede?"""
    if x1 <= COLUNA_PRIMEIRA:
        return False
    da_coluna = (x0 - COLUNA_PRIMEIRA) % COLUNA_A_CADA
    return da_coluna < COLUNA_LARGURA or da_coluna + x1 - x0 > COLUNA_A_CADA


def caixa_decor(tipo, props):
    """Caixa (x0, x1, y0, y1) relativa a origem de uma decoracao da torre, ou None."""
    if tipo == CORRENTES:
        return (-12, 12, 0, 16 * max(3, props.get("tiles_h", 4)))
    if tipo == TEIA:
        return (-32, 0, 0, 32) if props.get("espelhado") else (0, 32, 0, 32)
    d = DECOR_TORRE.get(tipo)
    return d[1] if d else None
