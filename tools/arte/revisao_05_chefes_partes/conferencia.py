"""Conferencia do lote 5: por bloco de 16 e por linha, quantos desenhos distintos ha (e sem
deslocamento), e paleta/alfa."""
from pixelkit.paleta import ENDESGA32

PAL = {tuple(c) for c in ENDESGA32}
MAXIMO_DE_PROBLEMAS = 40


def _assinatura(cv):
    return tuple(tuple(c for c in row) for row in cv.px)


def _forma_sem_desloc(cv):
    pts = [(x, y, cv.px[y][x]) for y in range(cv.h) for x in range(cv.w) if cv.px[y][x] is not None]
    if not pts:
        return ()
    x0 = min(p[0] for p in pts)
    y0 = min(p[1] for p in pts)
    return tuple(sorted((x - x0, y - y0, c) for x, y, c in pts))


def _cor_fora(cv):
    """1a linha do quadro com cor fora da paleta ou alfa parcial (uma por linha do desenho)."""
    return [next(c for c in row if c is not None and (c[3] != 255 or tuple(c[:3]) not in PAL))
            for row in cv.px if any(c is not None and (c[3] != 255 or tuple(c[:3]) not in PAL) for c in row)]


def _confere_blocos(nome, li, ultima, quadros, blocos):
    probs = []
    for b in range(0, len(quadros), 16):
        bl = quadros[b:b + 16]
        d1 = len({_assinatura(c) for c in bl})
        d2 = len({_forma_sem_desloc(c) for c in bl})
        rot = blocos[b // 16] if blocos else str(b)
        if li in (0, ultima):
            print("  %-15s linha %d bloco %3d-%3d %-14s %2d distintos, %2d sem deslocamento"
                  % (nome, li, b, b + 15, rot, d1, d2))
        if d1 < 16 or d2 < 15:
            probs.append("%s linha %d bloco %d (%s): %d distintos / %d sem deslocamento"
                         % (nome, li, b, rot, d1, d2))
    return probs


def confere(nome, linhas, blocos=None):
    """Imprime o resumo das linhas 0 e da ultima e devolve a lista de problemas."""
    probs = []
    for li, quadros in enumerate(linhas):
        for cv in quadros:
            probs += ["%s linha %d: cor fora da paleta %s" % (nome, li, (c,)) for c in _cor_fora(cv)]
        probs += _confere_blocos(nome, li, len(linhas) - 1, quadros, blocos)
    return probs[:MAXIMO_DE_PROBLEMAS]
