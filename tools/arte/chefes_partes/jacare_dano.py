"""Marcas do dano acumulado do jacare gigante (somam-se a cada golpe e ficam ate o fim da luta,
no lugar da barra de vida) e as gotas de suor do dano 4."""
from chefes_partes.desenho import CRUZ, remendo
from chefes_partes.jacare_cores import (BOCHECHA, BOCHECHA_ESC, CONT_ESTRELA, CURATIVO,
                                        CURATIVO_CONT, CURATIVO_ESC, DENTE, ESTRELA, JG_BARRIGA,
                                        PINGO, PINGO_LUZ, SUOR_CONT, VERDE_ESC)

ESTRELA_CORES = (ESTRELA, DENTE, CONT_ESTRELA)
PASSOS_DA_GOTA = (0, -2, 2, -3, 3, -4, 4)
RACHADURA = ((12, -10), (13, -9), (13, -8), (14, -7), (14, -6), (15, -5), (15, -4))  # (x, y - B)


def _gota(x, y):
    return {(x, y): PINGO, (x, y + 1): PINGO_LUZ, (x + 1, y + 1): PINGO,
            (x, y + 2): PINGO, (x + 1, y + 2): PINGO}


def _encosta_em_estrela(cv, x, y):
    return any(cv.inside(x + ex, y + ey) and cv.px[y + ey][x + ex] in ESTRELA_CORES for ex, ey in CRUZ)


def _livre(cv, pts):
    for (x, y) in pts:
        if not cv.inside(x, y) or cv.px[y][x] is not None:
            return False
        if _encosta_em_estrela(cv, x, y):
            return False
    return True


def _gota_que_cabe(cv, gx0, pulo):
    """A 1a posicao (andando ate 4 px para o lado) onde a gota fica inteira e longe das
    estrelas; sem nenhuma, a da posicao original."""
    escolha = None
    for dx in PASSOS_DA_GOTA:
        gx = gx0 + dx
        cols = [x for x in (gx - 1, gx, gx + 1, gx + 2) if 0 <= x < cv.w]
        topo = min([y for x in cols for y in range(cv.h)
                    if cv.px[y][x] is not None and cv.px[y][x] not in ESTRELA_CORES] or [cv.h])
        gy = topo - 6 + pulo if topo - 6 >= 1 else max(1, topo - 5)
        if escolha is None:
            escolha = _gota(gx, gy)
        if _livre(cv, _gota(gx, gy)):
            return _gota(gx, gy)
    return escolha


def suor(cv, H, i):
    """2 gotas de suor (dano 4) que pulam 1 px na nuca e na frente da cabeca, sempre inteiras
    dentro do quadro: medem o topo do desenho embaixo delas e, sem espaco, param de pular e
    encostam no contorno (nunca saem pela borda de cima). Na dor de dente as estrelas giram por
    ali: a gota anda ate 4 px para o lado para nao ficar cortada por uma estrela."""
    sob = (i // 4) % 2
    for n, gx0 in enumerate((H - 6, H + 15)):  # a de tras fica antes do galo da nuca
        pulo = sob if n == 0 else 1 - sob
        remendo(cv, _gota_que_cabe(cv, gx0, pulo), SUOR_CONT, por_cima=False)


def _curativo_no_lombo(cv, B):
    """Curativo em cruz no lombo, com almofada escura no meio."""
    cx, cy = 33, B - 10
    pts = {}
    for dx, dy in [(dx, dy) for dx in range(-3, 5) for dy in (0, 1)]:
        pts[(cx + dx, cy + dy)] = CURATIVO
    for dx, dy in [(dx, dy) for dy in range(-2, 4) for dx in (0, 1)]:
        pts[(cx + dx, cy + dy)] = CURATIVO
    for dx, dy in [(dx, dy) for dx in (0, 1) for dy in (0, 1)]:
        pts[(cx + dx, cy + dy)] = CURATIVO_ESC
    remendo(cv, pts, CURATIVO_CONT)


def _galo_na_nuca(cv, H, Bh, k):
    """Galo rosa na nuca (atras da bossa do olho): a marca nova que se ve de longe, porque a
    cabeca e o que fica fora d'agua; 3 linhas no maximo para caber com a boca toda aberta."""
    r0 = Bh - 17 - k
    galo = {(H - 1, r0): BOCHECHA, (H, r0): BOCHECHA}
    for x in range(H - 2, H + 2):
        galo[(x, r0 + 1)] = BOCHECHA
        galo[(x, r0 + 2)] = BOCHECHA
    galo[(H - 1, r0 + 1)] = DENTE  # brilho
    for (x, y), (ex, ey) in [(p, e) for p in list(galo) for e in CRUZ]:
        nx, ny = x + ex, y + ey
        if (nx, ny) not in galo and cv.inside(nx, ny):
            cv.px[ny][nx] = BOCHECHA_ESC
    for (x, y), c in galo.items():
        if cv.inside(x, y):
            cv.px[y][x] = c


def _rachadura_na_cauda(cv, B):
    """Rachadura em zigue-zague nas escamas da cauda."""
    for x, dy in RACHADURA:
        if cv.px[B + dy][x] is not None:
            cv.px[B + dy][x] = VERDE_ESC


def _esparadrapo_na_cauda(cv, B):
    pts = {(x, y): CURATIVO for x in range(6, 12) for y in (B - 7, B - 6)}
    pts[(8, B - 7)] = pts[(9, B - 6)] = CURATIVO_ESC
    remendo(cv, pts, CURATIVO_CONT)


def marcas_dano(cv, dano, H, Bh, k, i):
    """Marcas do dano acumulado (ver jacare_gigante). Dano 4: gotas de suor (suor, desenhadas
    por ultimo, depois da inclinacao do salto)."""
    B = JG_BARRIGA
    if dano >= 1:
        _curativo_no_lombo(cv, B)
    if dano >= 2:
        _galo_na_nuca(cv, H, Bh, k)
        _rachadura_na_cauda(cv, B)
    if dano >= 3:
        _esparadrapo_na_cauda(cv, B)
