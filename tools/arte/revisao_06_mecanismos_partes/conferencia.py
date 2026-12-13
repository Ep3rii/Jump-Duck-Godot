"""Confere cada peca: so cores da Endesga 32 com alfa 255 e 16 desenhos distintos por bloco."""
from revisao_06_mecanismos_partes.cores import N, PAL

MINIMO_DISTINTOS = 15
MAXIMO_AVISOS_LISTADOS = 10


def conferir(nome, linhas):
    probs = []
    for li, qs in enumerate(linhas):
        probs += _cores_fora(nome, qs)
        probs += _blocos_distintos(nome, li, qs)
    for p in probs[:MAXIMO_AVISOS_LISTADOS]:
        print("AVISO", p)
    return probs


def _cores_fora(nome, qs):
    probs = []
    for p in (p for qd in qs for row in qd for p in row):
        if p is not None and (tuple(p[:3]) not in PAL or p[3] != 255):
            probs.append("%s: cor fora da paleta %r" % (nome, p))
    return probs


def _blocos_distintos(nome, li, qs):
    # o checkpoint tem o quadro 0 (apagado) antes dos 2 blocos de 16
    blocos = range(1, len(qs) - N + 1, N) if nome == "checkpoint" else range(0, len(qs) - N + 1, N)
    probs = []
    for b0 in blocos:
        bloco = [tuple(tuple(r) for r in q) for q in qs[b0:b0 + N]]
        d = len(set(bloco))
        if d < MINIMO_DISTINTOS:
            probs.append("%s linha %d bloco %d: so %d distintos" % (nome, li, b0, d))
        print("  %-16s linha %d bloco %2d-%2d: %d desenhos distintos" % (nome, li, b0, b0 + N - 1, d))
    return probs
