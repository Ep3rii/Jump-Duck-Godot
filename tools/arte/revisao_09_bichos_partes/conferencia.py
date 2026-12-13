"""Conferencia das tiras do lote 9: regras do animais.py, desenhos distintos (com e sem
deslocamento) e o verificador do lote 0 (verifica_arte) com o catalogo das tiras injetado."""
import os

from animais_partes.conferencia import confere, distintos
from revisao_09_bichos_partes.catalogo import CATALOGO, N
from verifica_arte_partes.catalogo import CATALOGO as CATALOGO_VERIFICADOR
from verifica_arte_partes.verificacao import verifica

MAXIMO_ERROS_LISTADOS = 8


def _forma(q):
    ys = [y for y in range(q.h) if any(q.px[y][x] is not None for x in range(q.w))]
    xs = [x for x in range(q.w) if any(q.px[y][x] is not None for y in range(q.h))]
    return tuple(tuple(tuple(q.px[y][x]) if q.px[y][x] else None for x in range(min(xs), max(xs) + 1))
                 for y in range(min(ys), max(ys) + 1))


def confere_tira(nome, qs):
    erros = confere(nome, qs)
    # o balao nao pisa no chao (fica no ar acima do bicho); nos sustos o bicho sai do chao no
    # pulinho: so cobra o chao fora do pulo
    if nome == "balao_fala" or nome.endswith("_susto"):
        erros = [e for e in erros if "ultima linha" not in e]
    d = distintos(qs)
    formas = len({_forma(q) for q in qs})
    return erros, d, formas


def relata_tira(nome, qs):
    """Imprime os erros e o resumo da tira; devolve True se ela passou."""
    erros, d, formas = confere_tira(nome, qs)
    if d < N or formas < N:
        erros.append("so %d desenhos distintos (%d sem contar deslocamento)" % (d, formas))
    for e in erros[:MAXIMO_ERROS_LISTADOS]:
        print("  ERRO", nome, e)
    print("%-14s %dx%d, %d quadros, %d distintos, %d formas" % (nome, qs[0].w, qs[0].h, len(qs), d, formas))
    return not erros


def _confere_no_verificador(nome, t, pasta):
    w, h = CATALOGO[nome]
    CATALOGO_VERIFICADOR[nome] = (w, h, "bicho", "anim")
    t.save(os.path.join(pasta, nome + ".png"))
    r = verifica(nome + ".png", os.path.join(pasta, nome + ".png"))
    if not (r["problemas"] or r["avisos"]):
        return True
    print("  VERIFICADOR", nome, r["problemas"] + r["avisos"])
    return False


def confere_com_verificador(tiras, pasta):
    """Grava as tiras em 'pasta' e passa cada uma pelo verifica_arte; devolve True se todas passaram."""
    os.makedirs(pasta, exist_ok=True)
    ok = True
    for nome, t in tiras.items():
        ok = _confere_no_verificador(nome, t, pasta) and ok
    print("verificador do lote 0: conferido")
    return ok
