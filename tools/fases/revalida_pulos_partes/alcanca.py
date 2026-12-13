"""Teste direto de um pulo: de um ponto em pe, algum padrao de teclas pousa no alvo?"""
from itertools import product

from revalida_pulos_partes.pato_cena import Pato


def _padroes_alcanca():
    """(pulos, comandos(q) -> (move, aperta)) tentados por alcanca()."""
    pads = []
    for j in range(0, 24, 2):  # anda ate a beirada e pula no quadro j
        pads.append((1, lambda q, j=j: (1, q == j)))
    for k in range(3, 31, 1):
        pads.append((2, lambda q, k=k: (1, q == 0 or q == k)))
    for m0, k in product(range(2, 30, 2), (None, 8, 10, 12, 14, 15, 16, 18, 20)):
        pads.append((2 if k else 1, lambda q, m0=m0, k=k: (1 if q >= m0 else 0, q == 0 or q == k)))
    return pads


def _pouso(mundo, x, y, extras, d, comandos, quadros):
    """O pato no primeiro pouso depois de sair do chao, ou None (nao pousou a tempo)."""
    p = Pato(mundo, x, y, extras)
    p.xscale = d
    no_ar = False
    for q in range(quadros):
        mv, apt = comandos(q)
        p.passo(mv * d, apt)
        if not (p.chao() and p.spdv == 0.0 and not p.nadando):
            no_ar = True
            continue
        if no_ar:
            return p
    return None


def alcanca(mundo, x, y, alvo, extras=(), dirs=(1, -1), quadros=170):
    """Do ponto em pe (x, y) (pode estar em cima de um extra, ex. caixa), algum pulo pousa no
    retangulo alvo (x0, y_pe, x1) (pe exatamente em y_pe, x entre x0 e x1)? Devolve o melhor
    numero de pulos (1/2) e se machucou, ou None."""
    x0, ype, x1 = alvo
    melhor = None
    for d, (pul, f) in product(dirs, _padroes_alcanca()):
        p = _pouso(mundo, x, y, extras, d, f, quadros)
        if p is None or not (abs(p.y - ype) < 0.5 and x0 <= p.x <= x1):
            continue
        r = (p.machucou, pul)
        if melhor is None or r < melhor:
            melhor = r
    return melhor
