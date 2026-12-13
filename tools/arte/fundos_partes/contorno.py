"""Contorno de 1 px por fora de uma mascara (set de (x, y))."""
V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def contorna(cv, mask, cor, sem_baixo=False):
    """Pinta de 'cor' os pixels de 'mask' (set de (x, y)) que encostam (4 vizinhos) fora dela."""
    for x, y in mask:
        if _encosta_fora(cv, mask, x, y, sem_baixo):
            cv.px[y][x] = cor


def _encosta_fora(cv, mask, x, y, sem_baixo):
    for dx, dy in V4:
        # sem_baixo: a borda de baixo do quadro nao conta como fora (a peca continua para baixo)
        if sem_baixo and dy == 1 and y == cv.h - 1:
            continue
        if (x + dx, y + dy) not in mask:
            return True
    return False


def contorno_g(cv, mask, cor, alvo=None):
    """Pinta de 'cor' os pixels de 'mask' com vizinho (4) fora de 'alvo' (padrao: a propria mask).
    O x da a volta (a tira emenda); a borda de baixo nao conta."""
    alvo = mask if alvo is None else alvo
    for x, y in mask:
        if _encosta_fora_tira(cv, alvo, x, y):
            cv.px[y][x] = cor


def _encosta_fora_tira(cv, alvo, x, y):
    for dx, dy in V4:
        nx, ny = (x + dx) % cv.w, y + dy
        if ny >= cv.h:
            continue
        if ny < 0 or (nx, ny) not in alvo:
            return True
    return False
