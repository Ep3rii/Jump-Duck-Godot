"""Esconderijo da pena dourada (ideias extras de 2026-12-13): um pilar FALSO de 3x3 blocos
(ParedeFalsa: sem colisao, na frente do pato, desbota quando ele entra) em cima de um trecho de
chao livre, com a pena dourada no meio. Por fora parece um pilar de pedra da torre."""
import itertools

from gerar_partes.catalogo_objetos import CAIXA_OBJ
from gerar_partes.tiles import CHEIO, meio, px

LADO = 3  # blocos do pilar falso (largura e altura)
# o que pode ficar junto do pilar: enfeites (atras dele) e aves (voam por cima)
IGNORA = ("decoracao", "gaviaozinho", "aguia", "corvo")


def _cabe(f, col, linha):
    """O pilar cabe com a base no chao da 'linha' (superficie) nas colunas col..col+2?"""
    for c in range(col, col + LADO):
        if f.tile((c, linha)) is None or not f.bloco_cheio((c, linha)):
            return False
        if any(f.tile((c, linha - k)) is not None for k in range(1, LADO + 1)):
            return False
    return f.livre(px(col) - 8, px(linha - LADO), px(col + LADO) + 8, px(linha) - 1)


def _sem_objeto(f, col, linha):
    x0, x1, y0, y1 = px(col) - 16, px(col + LADO) + 16, px(linha - LADO - 1), px(linha)
    for tipo, _, (x, y), _ in [o for o in f.objs if o[0] not in IGNORA]:
        cx0, cx1, cy0, cy1 = CAIXA_OBJ.get(tipo, (-8, 8, -16, 0))
        if x + cx1 > x0 and x + cx0 < x1 and y + cy1 > y0 and y + cy0 < y1:
            return False
    return True


def _poe(f, col, linha):
    for c, k in itertools.product(range(col, col + LADO), range(1, LADO + 1)):
        f.falsa.cells[(c, linha - k)] = CHEIO
    f.add("pena_dourada", meio(col + 1), px(linha), nome="PenaDourada")


def esconderijo(f, colunas, linhas):
    """Poe o pilar falso e a pena no primeiro lugar que cabe (colunas e linhas: ranges da busca,
    linha = superficie do chao). Devolve (col, linha) ou levanta erro com o contexto."""
    for linha, col in itertools.product(linhas, colunas):
        if _cabe(f, col, linha) and _sem_objeto(f, col, linha):
            _poe(f, col, linha)
            return col, linha
    raise ValueError("%s: sem lugar para o esconderijo da pena (colunas %s, linhas %s)"
                     % (f.level_id, colunas, linhas))


