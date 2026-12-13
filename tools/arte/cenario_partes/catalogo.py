"""Todas as pecas do cenario.py por nome (Canvas na grade de 32, ampliacao 2x exata)."""
from cenario_partes.arbusto import arbusto16
from cenario_partes.arvore import arvore_copa, arvore_tronco, copa16
from cenario_partes.celeiro import celeiro16
from cenario_partes.celeiro_fundo import celeiro_fundo16
from cenario_partes.cerca import cerca
from cenario_partes.moinho import moinho_corpo16
from cenario_partes.moinho_pas import PAS_QUADROS, moinho_pas16
from pixelkit.canvas import Canvas


def tira(quadros):
    quadros = [getattr(q, "cv", q) for q in quadros]
    w, h = quadros[0].w, quadros[0].h
    cv = Canvas(w * len(quadros), h)
    for i, q in enumerate(quadros):
        cv.blit(q, i * w, 0)
    return cv


def pecas():
    cerca_cv = Canvas(96, 48)
    for i, t in enumerate(("esq", "meio", "dir")):
        cerca_cv.blit(cerca(t).cv, i * 32, 0)
    return {
        "arvore_tronco": arvore_tronco(1.0).cv,
        "arvore_copa": copa16(arvore_copa(1.0)),
        "arvore_jovem_tronco": arvore_tronco(0.6).cv,
        "arvore_jovem_copa": copa16(arvore_copa(0.6, macas=False)),
        "arbusto": arbusto16(),
        "cerca": cerca_cv,
        "celeiro": celeiro16(),
        "celeiro_fundo": celeiro_fundo16(),
        "moinho_corpo": moinho_corpo16(),
        "moinho_pas": tira([moinho_pas16(i) for i in range(PAS_QUADROS)]),
    }
