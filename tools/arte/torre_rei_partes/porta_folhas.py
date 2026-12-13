"""Textura das duas folhas fechadas da porta do trono: tabuas com veios, cintas douradas com
cravos, emblema do gaviao e os suportes da tranca."""
from torre_rei_partes.cores import BRANCO, ESC, MADEIRA, OURO, OURO_C, RUBI
from torre_rei_partes.emblemas import EMBLEMA
from torre_rei_partes.mascaras import borda_fora, mapa, relevo, vazio
from torre_rei_partes.porta_batente import PH, PW, VAO, VAO_X0, VAO_X1


def _folha_fechada():
    """Textura das duas folhas fechadas, em coordenadas absolutas do quadro (dict x,y -> cor)."""
    t = {}
    for x, y in VAO:
        t[(x, y)] = _cor_tabua(x, y)
    for x, y in VAO:                                     # sombra do arco por cima das folhas
        if (x, y - 1) not in VAO:
            t[(x, y)] = ESC
        elif (x, y - 2) not in VAO:
            t[(x, y)] = MADEIRA[2]
    for y0 in (20, 73, 85):
        _cinta(t, y0)
    # emblema do gaviao (cada metade com o seu relevo: a fresta parte o emblema no meio)
    em = mapa(EMBLEMA, 20, 30)
    for lado in (True, False):
        _meio_emblema(t, em, lado)
    t[(30, 31)] = RUBI[1]                                 # olho
    t[(33, 31)] = RUBI[1]
    for x0 in (21, 40):
        _suporte_tranca(t, x0)
    return t


def _cor_tabua(x, y):
    esq = x <= 31
    u = x - (VAO_X0 if esq else 32)
    if esq and x == 31:
        return ESC                                       # fresta entre as folhas
    if u % 5 == 4:
        return MADEIRA[2]                                # junta das tabuas
    if u % 5 == 0:
        return MADEIRA[0]
    # veios da madeira: riscos verticais curtos (3 px), um por trecho de tabua
    if u % 5 in (2, 3) and (u % 5 == 2) == ((x // 5 + y // 13) % 2 == 0):
        trecho = (y + (x // 5) * 7) % 13
        if (x // 5 * 3 + y // 13) % 3 == 0 and 4 <= trecho <= 6:
            return MADEIRA[2]
    return MADEIRA[1]


def _cinta(t, y0):
    """Cinta dourada com cravos da linha y0 ate y0 + 2, com sombra de 1 px embaixo."""
    for x, y in VAO:
        if not (y0 <= y <= y0 + 2 and (x, y - 1) in VAO and x != 31):
            continue
        u = x - (VAO_X0 if x <= 31 else 32)
        cor = OURO[y - y0]
        if y == y0 + 1 and u % 5 == 2:
            cor = OURO[0]
            t[(x, y - 1)] = BRANCO
        t[(x, y)] = cor if not (y == y0 and u % 5 == 2) else BRANCO
    for x in range(VAO_X0, VAO_X1 + 1):
        if (x, y0 + 3) in VAO and t.get((x, y0 + 2)) in OURO + (BRANCO,):
            t[(x, y0 + 3)] = MADEIRA[2]


def _meio_emblema(t, em, lado):
    meia = {p for p in em if (p[0] <= 31) == lado}
    tmp = vazio(PW, PH)
    relevo(tmp, meia, OURO)
    for x, y in borda_fora(set(em)):
        if (x, y) in t and (x <= 31) == lado:
            t[(x, y)] = MADEIRA[2]
    for x, y in meia:
        t[(x, y)] = tmp[y][x]


def _suporte_tranca(t, x0):
    """Suporte da tranca (fica na folha)."""
    sup = {(x, y) for x in range(x0, x0 + 3) for y in range(54, 62)}
    tmp = vazio(PW, PH)
    relevo(tmp, sup, OURO)
    for x, y in borda_fora(sup):
        t[(x, y)] = OURO_C
    for x, y in sup:
        t[(x, y)] = tmp[y][x]
    t[(x0 + 1, 55)] = BRANCO
    t[(x0 + 1, 60)] = OURO_C


FOLHA = _folha_fechada()
