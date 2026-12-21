"""Conferencias da arena do brejo (fase3): objetos no chao, troncos e barreira. Cada funcao acrescenta
os erros na lista 'erros'."""
import cena_util as cu
from brejo_fases_partes.dados import F3_MECANICAS, F3_TIRA_CELULAS, T
from brejo_fases_partes.mapa import objetos
from brejo_fases_partes.terreno import superficie, todas_celulas


def _solido(cells, x, y):
    return (int(x // T), int(y // T)) in cells


def _confere_objetos(s, cells, erros):
    # objetos no chao (ou na agua / num tronco)
    for m, x, y in objetos(s):
        if m in ("J", "G", "p"):  # (a pena fica dentro da ParedeFalsa)
            continue
        no_chao = _solido(cells, x, y) and not _solido(cells, x, y - 1)
        if not no_chao and superficie(s, x) is None and m not in ("*", "V"):
            erros.append("%s fora do chao em (%d, %d)" % (m, x, y))


def _confere_brejo(s, erros):
    if "tipo = 7" in s:
        erros.append("pilar de pedra ainda na fase")
    if 'estilo = "brejo"' not in s:
        erros.append("agua sem estilo brejo")


def _confere_fase3(s, cells, erros):
    for (cx, cy) in F3_TIRA_CELULAS:
        if (cx, cy) in cells:
            erros.append("celula %s ainda no terreno" % ((cx, cy),))
            break
    if cu.prop(s, "ArenaChefe", "portoes_invisiveis") != "true":
        erros.append("arena sem barreira invisivel")
    # troncos dentro da agua da arena, sem encostar nos portoes (16 px cada)
    troncos = [mec for mec in F3_MECANICAS if mec[0].startswith("TroncoArena")]
    for n, _, x, y, ex in troncos:
        x1 = x + ex["tiles_w"] * T
        if not (816 + 32 <= x and x1 <= 1296 - 32):  # lago da arena alargada (alarga_arena.py)
            erros.append("%s encosta no portao" % n)
        if y != 304:
            erros.append("%s fora da superficie" % n)


def confere(fase, s):
    erros = []
    cells = todas_celulas(s)
    _confere_objetos(s, cells, erros)
    if fase == "fase3":
        _confere_brejo(s, erros)
        _confere_fase3(s, cells, erros)
    return erros
