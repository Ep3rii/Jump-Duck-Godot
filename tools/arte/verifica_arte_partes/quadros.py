"""Recorte da tira em quadros e leituras de um quadro: forma recortada e cores da beirada."""
from itertools import product

from verifica_arte_partes.regras import hex_da_cor

VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _um_quadro(px, qx, qy, fw, fh):
    return tuple(tuple(px[x, y] if px[x, y][3] else None for x in range(qx, qx + fw))
                 for y in range(qy, qy + fh))


def corta_quadros(img, fw, fh):
    """Lista de linhas; cada linha e uma lista de quadros (tuplas de pixels, alfa 0 vira None)."""
    largura, altura = img.size
    px = img.load()
    return [[_um_quadro(px, qx, qy, fw, fh) for qx in range(0, largura - fw + 1, fw)]
            for qy in range(0, altura - fh + 1, fh)]


def forma_recortada(q):
    """Quadro recortado na caixa dos pixels opacos (para achar o mesmo desenho deslocado)."""
    ys = [y for y, r in enumerate(q) if any(p is not None for p in r)]
    if not ys:
        return ()
    xs = [x for x in range(len(q[0])) if any(r[x] is not None for r in q)]
    return tuple(tuple(q[y][min(xs):max(xs) + 1]) for y in range(min(ys), max(ys) + 1))


def _vazio_de_fora(q, fw, fh):
    """Celulas vazias ligadas a borda do quadro (preenchimento a partir das 4 bordas)."""
    fora, pilha = set(), []
    for x in range(fw):
        pilha += [(x, 0), (x, fh - 1)]
    for y in range(fh):
        pilha += [(0, y), (fw - 1, y)]
    while pilha:
        x, y = pilha.pop()
        if (x, y) in fora or not (0 <= x < fw and 0 <= y < fh) or q[y][x] is not None:
            continue
        fora.add((x, y))
        pilha += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return fora


def _encosta_fora(x, y, fw, fh, fora):
    return any(not (0 <= x + dx < fw and 0 <= y + dy < fh) or (x + dx, y + dy) in fora
               for dx, dy in VIZINHOS_4)


def beirada(q):
    """Cores dos pixels opacos que encostam (4 vizinhos) no vazio ligado a borda do quadro."""
    fh, fw = len(q), len(q[0])
    fora = _vazio_de_fora(q, fw, fh)
    return [hex_da_cor(q[y][x]) for y, x in product(range(fh), range(fw))
            if q[y][x] is not None and _encosta_fora(x, y, fw, fh, fora)]
