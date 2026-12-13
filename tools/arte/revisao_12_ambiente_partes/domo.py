"""Domo do aviso do jacare: meia-bolha na linha da agua (linha 7 do quadro 16x8)."""
from revisao_12_ambiente_partes.cores import BRANCO, CIANO, CONT_B
from revisao_12_ambiente_partes.grade import contorno, put, rd, vazio

# perfis do domo (larguras das linhas de cima para baixo, a de baixo fica na linha da agua) e
# deslocamento das linhas de cima (inclina): 0-5 brota e cresce, 6-11 respira e balanca.
DOMO_PERFIS = [([1], 0), ([3], 0), ([1, 3], 0), ([3, 5], 0), ([3, 5, 5], 0), ([3, 5, 7, 7], 0),
               ([3, 5, 7, 7], -1), ([5, 7, 9], 0), ([3, 5, 7, 9], 0), ([1, 3, 5, 7, 7], 0),
               ([3, 5, 5, 7], 1), ([3, 5, 7, 7], 1)]
CENTRO_X = 7


def domo(f):
    """Meia-bolha do aviso do jacare, na linha da agua (linha 7 do quadro 16x8)."""
    g = vazio(16, 8)
    if f < 12:
        return _crescendo(g, f, CENTRO_X)
    k = f - 12
    if k == 0:
        return _abrindo(g)
    return _pingos(g, k, CENTRO_X)


def _pontos_do_perfil(larguras, incl, cx):
    n = len(larguras)
    pts = set()
    for i, w in enumerate(larguras):
        y = 8 - n + i
        d = incl if i < n - 2 else 0
        for x in range(cx - w // 2 + d, cx + w // 2 + 1 + d):
            pts.add((x, y))
    return pts


def _crescendo(g, f, cx):
    larguras, incl = DOMO_PERFIS[f]
    pts = _pontos_do_perfil(larguras, incl, cx)
    bd = {(x, y) for (x, y) in pts
          if any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, -1)))}
    topo = min(y for _, y in pts)
    for (x, y) in pts:
        if (x, y) in bd or y == 7:
            # luz de cima/esquerda: a beirada de cima a esquerda e branca, o resto ciano;
            # o brilho anda um pixel por quadro na fase de respirar
            luz = (x - cx) + (y - topo) * 0.8 < (0 if f < 6 else (f - 9) * 0.7)
            put(g, x, y, BRANCO if luz and y < 7 else CIANO)
        # o meio fica vazado (aparece a agua atras da pele da bolha)
    contorno(g, CONT_B, sem_baixo=True)
    return g


def _abrindo(g):
    """O topo se abre: o anel some em cima, sobra a base branca."""
    for x in range(4, 12):
        put(g, x, 7, BRANCO if x in (5, 10) else CIANO)
    for x in (4, 11):
        put(g, x, 6, BRANCO)
    for x in (5, 10):
        put(g, x, 5, CIANO)
    put(g, 7, 3, BRANCO)
    put(g, 8, 3, BRANCO)
    put(g, 6, 4, CIANO)
    put(g, 9, 4, CIANO)
    contorno(g, CONT_B, sem_baixo=True)
    return g


def _pingos(g, k, cx):
    """Pingos voando para cima e caindo de volta, a roda de espuma na base encolhe."""
    sobe = [3.6, 4.6, 3.8][k - 1]
    abre = [3.2, 4.6, 5.8][k - 1]
    cores = [[BRANCO, CIANO], [CIANO, BRANCO], [CIANO, CONT_B]][k - 1]
    for i, a in enumerate((-0.9, -0.35, 0.35, 0.9)):
        x = cx + a * abre
        y = 7 - sobe * (1 - abs(a) * 0.45) + (k - 1) * 0.6 * abs(a)
        put(g, rd(x), rd(y), cores[i % 2])
    larg_base = [6, 4, 2][k - 1]
    for x in range(int(cx - larg_base / 2 + 0.5), int(cx + larg_base / 2 + 0.5)):
        put(g, x, 7, CIANO if k < 3 else CONT_B)
    if k < 3:
        put(g, rd(cx - larg_base / 2), 7, CONT_B)
        put(g, rd(cx + larg_base / 2), 7, CONT_B)
    return g
