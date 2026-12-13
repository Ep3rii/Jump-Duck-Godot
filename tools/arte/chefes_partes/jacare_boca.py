"""Boca do jacare gigante: dentes que caem com o dano e a bocarra aberta em degraus."""
from chefes_partes.jacare_cores import BOCA, BOCA_ESC, DENTE, JG_W, VERDE, VERDE_ESC


def dentes(H, dano):
    """Colunas das presas de cima e de baixo. Dano acumulado (2): dentes que caem (1 no 2o
    golpe, mais 2 no 4o), dos dois jeitos da boca."""
    sem_dente = (H + 11,) if dano >= 2 else ()
    if dano >= 4:
        sem_dente += (H + 5, H + 17, H + 12)
    dentes_cima = tuple(x for x in (H + 5, H + 8, H + 11, H + 14, H + 17) if x not in sem_dente)
    dentes_baixo = tuple(x for x in (H + 6, H + 9, H + 12, H + 15) if x not in sem_dente)
    return dentes_cima, dentes_baixo


def _cunha_da_maxila(cv, x, vao, cunha):
    """Perto da dobradica a maxila desce em escada de 1 px (verde, com o labio escuro embaixo
    de cada degrau)."""
    acima = vao[0] - 1
    if cv.px[acima][x] == VERDE_ESC:  # o labio antigo vira miolo da maxila
        cv.px[acima][x] = VERDE
    for y in vao[:cunha - 1]:
        cv.px[y][x] = VERDE
    cv.px[vao[cunha - 1]][x] = VERDE_ESC


def _coluna_da_boca(cv, x, x0, vao, dentes_cima, dentes_baixo):
    n = len(vao)
    o = min(n, 1 + (x - x0))  # linhas de vermelho (abre 1 px por coluna)
    cunha = n - o
    if cunha:
        _cunha_da_maxila(cv, x, vao, cunha)
    for y in vao[cunha:]:
        cv.px[y][x] = BOCA_ESC if x == x0 else BOCA
    if o < 2:
        return
    comp = 2 if o >= 5 else 1
    if x in dentes_cima:
        for j in range(comp):
            cv.px[vao[cunha + j]][x] = DENTE
    if x in dentes_baixo:
        for j in range(comp):
            cv.px[vao[n - 1 - j]][x] = DENTE


def boca_aberta(cv, H, Bh, k, dentes_cima, dentes_baixo, j=0):
    """Preenche o vao da boca aberta (vazio entre o labio de cima e o de baixo, ja contornados)
    em degraus: a maxila desce em escada perto da dobradica e o vermelho vai abrindo ate o
    focinho; garganta mais escura no fundo; a ponta fica aberta (sem tampa); presas brancas de
    1 px, uma a cada 3 colunas, alternadas entre cima e baixo (1 px, ou 2 px com a boca bem
    aberta). j = px que a ponta da mandibula cai (o vao vai ate Bh - 7 + j)."""
    x0 = H + 4
    for x in range(x0, JG_W):
        vao = [y for y in range(Bh - 8 - k, Bh - 7 + j) if cv.px[y][x] is None]
        if not vao or x == JG_W - 1:  # ponta do focinho: boca aberta para fora, so os labios
            continue
        _coluna_da_boca(cv, x, x0, vao, dentes_cima, dentes_baixo)
