"""Colocacao da decoracao da torre: o que ja ocupa a sala, o motivo para uma peca nao caber
(decor_erro) e decor(), que poe a peca se ela couber."""
import sys

from gerar_partes.catalogo_objetos import CAIXA_OBJ, TOCHA
from gerar_partes.decor_torre import DECOR_TORRE, TEIA, caixa_decor, cortada_por_coluna
from gerar_partes.tiles import T


def _caixa_da_decoracao(ox, oy, props):
    if props.get("tipo") == TOCHA:
        return ("decor", (ox - 8, oy - 15, ox + 8, oy + 5))
    cx = caixa_decor(props.get("tipo"), props)
    if cx is None:
        return None
    return ("decor", (ox + cx[0], oy + cx[2], ox + cx[1], oy + cx[3]))


def _caixa_da_plataforma(tipo, ox, oy, props):
    w = 16 * props.get("tiles_w", 2 if tipo == "plataforma_cai" else 3)
    dx, dy = props.get("deslocamento", (0, 0)) if tipo == "plataforma" else (0, 0)
    return ("obj", (ox + min(0, dx), oy - 16 + min(0, dy), ox + w + max(0, dx), oy + max(0, dy)))


def _caixa_do_objeto(obj):
    """(tipo da caixa, (x0, y0, x1, y1)) que o objeto ocupa, ou None."""
    tipo, nome, (ox, oy), props = obj
    if tipo == "vento":
        w, h = props.get("tiles_w", 4), props.get("tiles_h", 4)
        return ("vento", (ox, oy - 16 * h, ox + 16 * w, oy))
    if tipo == "decoracao":
        return _caixa_da_decoracao(ox, oy, props)
    if tipo in ("plataforma_cai", "plataforma"):
        return _caixa_da_plataforma(tipo, ox, oy, props)
    if tipo == "lustre":  # o balanco inteiro, da pendura ate embaixo do aro
        folga = 24 + props.get("amplitude", 24.0)
        return ("obj", (ox - folga, oy, ox + folga, oy + props.get("comprimento", 128.0) + 16))
    if tipo not in CAIXA_OBJ:
        return None
    a, b, c, d = CAIXA_OBJ[tipo]
    if tipo == "gaviaozinho":  # a faixa inteira da patrulha (start_x +- alcance)
        al = props.get("alcance", 64.0)
        a, b = a - al, b + al
    return ("obj", (ox + a, oy + c, ox + b, oy + d))


def caixas_ocupadas(fase, sem=None):
    """Retangulos (x0, y0, x1, y1) de objetos, ventos (com 'vento': True) e decoracoes da
    torre/tochas ja postas, menos o objeto 'sem'."""
    caixas = [_caixa_do_objeto(o) for o in fase.objs if o is not sem]
    return [c for c in caixas if c is not None]


def _erro_teto(fase, x, y, tipo, props):
    """Peca de teto: pende da borda de baixo de um bloco cheio (degrau e patamar fino nao
    seguram); a teia tambem encosta numa parede de bloco cheio do lado."""
    ax = x + 4 if tipo == TEIA and not props.get("espelhado") else x - 4
    if y % T or not fase.bloco_cheio((int(ax // T), y // T - 1)):
        return "nao pende de um bloco"
    wx = x - 4 if not props.get("espelhado") else x + 4
    if tipo == TEIA and not fase.bloco_cheio((int(wx // T), y // T)):
        return "nao encosta numa parede"
    return None


def decor_erro(fase, x, y, tipo, props, sem=None):
    """Motivo para a decoracao da torre nao caber em (x, y), ou None: a caixa fica fora dos
    tiles (degraus inclusive), a peca de chao assenta em piso reto, a de teto pende de um
    tile, e nada cobre item, placa, inimigo, outra decoracao ou tocha (nem vento, nas de
    parede e teto)."""
    espaco, _ = DECOR_TORRE[tipo]
    x0, x1, y0, y1 = caixa_decor(tipo, props)
    if not fase.livre(x + x0, y + y0, x + x1, y + y1):
        return "encosta num tile"
    if espaco == "chao" and not fase.piso_reto(x + x0 + 1, x + x1 - 1, y):
        return "sem piso reto embaixo"
    if espaco == "chao" and not fase.livre(x + x0 - 3, y + y0 - 6, x + x1 + 3, y):
        return "colada num degrau ou parede"  # nada enfiado embaixo de lance
    if espaco == "parede" and cortada_por_coluna(x + x0, x + x1):
        return "cortada por uma coluna da parede"
    erro_teto = _erro_teto(fase, x, y, tipo, props) if espaco == "teto" else None
    if erro_teto:
        return erro_teto
    for a, b, c, d in fase.sem_enfeite:
        if x + x0 < c and a < x + x1 and y + y0 < d and b < y + y1:
            return "numa area sem enfeite"
    r = (x + x0 - 2, y + y0 - 2, x + x1 + 2, y + y1 + 2)
    for kind, (a, b, c, d) in caixas_ocupadas(fase, sem):
        if kind == "vento" and espaco == "chao":
            continue
        if r[0] < c and a < r[2] and r[1] < d and b < r[3]:
            return "cobre %s" % kind
    return None


def decor(fase, x, y, tipo, obrigatorio=True, **props):
    """Poe a decoracao da torre se ela couber (decor_erro); com obrigatorio, para o gerador
    com o motivo. Devolve True se pos."""
    erro = decor_erro(fase, x, y, tipo, props)
    if erro and obrigatorio:
        sys.exit("ERRO em %s: decoracao tipo %d em (%s, %s) %s" % (fase.level_id, tipo, x, y, erro))
    if erro:
        return False
    fase.add("decoracao", x, y, tipo=tipo, **props)
    return True
