"""Conferencia das tiras: 16 desenhos distintos por bloco e nada cortado na borda do quadro."""
from revisao_02_inimigos_partes.cores import ESC, J_ESC, PRETO

# Cores que podem encostar na borda do quadro (contorno das familias e o quase-preto do nariz).
BORDA_OK = {ESC, J_ESC, PRETO}
# Aves: a borda tem de ficar VAZIA (ha margem); jacare derrota: afunda saindo por baixo (o jogo
# recorta acima da agua), entao a linha de baixo dele nao conta.
BORDA_VAZIA = {"gaviaozinho", "aguia"}


def assinatura(cv):
    return tuple(tuple(r) for r in cv.px)


def forma(cv):
    ys = [y for y in range(cv.h) if any(p is not None for p in cv.px[y])]
    if not ys:
        return ()
    xs = [x for x in range(cv.w) if any(cv.px[y][x] is not None for y in range(cv.h))]
    return tuple(tuple(cv.px[y][min(xs):max(xs) + 1]) for y in range(min(ys), max(ys) + 1))


def confere(nome, quadros, blocos):
    """Imprime quantos desenhos distintos (descontando deslocamento) cada bloco tem."""
    ok = True
    for ini, rot in blocos:
        bloco = quadros[ini:ini + 16]
        dist = len({assinatura(q) for q in bloco})
        formas = len({forma(q) for q in bloco})
        bom = dist == 16 and formas == 16
        ok &= bom
        print("  %-12s %-14s %2d distintos, %2d formas %s" % (nome, rot, dist, formas, "" if bom else "<<<"))
    return ok


def _borda(q, conta_baixo):
    borda = set()
    for x in range(q.w):
        borda.add((x, 0))
        if conta_baixo:
            borda.add((x, q.h - 1))
    for y in range(q.h):
        borda.add((0, y))
        borda.add((q.w - 1, y))
    return borda


def _cortado(nome, q, borda):
    for x, y in borda:
        c = q.px[y][x]
        if c is not None and (nome in BORDA_VAZIA or c not in BORDA_OK):
            return True
    return False


def confere_borda(nome, quadros):
    """Falha se algum pixel que nao e contorno encosta na borda do quadro (desenho cortado)."""
    ruins = [i for i, q in enumerate(quadros)
             if _cortado(nome, q, _borda(q, not (nome == "jacare" and i >= 32)))]
    print("  %-12s borda %s" % (nome, "ok" if not ruins else "CORTADO nos quadros %s <<<" % ruins))
    return not ruins
