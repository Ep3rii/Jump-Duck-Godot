"""Terreno, agua, decoracao e mecanicas das fases do brejo (leitura e edicao da cena)."""
import cena_util as cu
from brejo_fases_partes.dados import DEC, RAIZES, TRONCO, VITORIA, Z_VITORIA, T
from brejo_fases_partes.texto_cena import filhos, garante_ext, poe_no, pos
from mescla_fim_partes.config import BREJO_ID, BREJO_TRES


def todas_celulas(s):
    cells = {}
    for nome in ("Terreno", "TerrenoUmido", "TerrenoSeguinte"):
        _, _, c = cu.celulas(s, nome)
        cells.update(c)
    return cells


def topo(cells, col, abaixo_de=0):
    ys = [y for (x, y) in cells if x == col and y >= abaixo_de]
    return min(ys) if ys else None


def aguas(s):
    """[(nome, Rect em px: x0, y_superficie, x1, y_fundo)] dos nos Agua."""
    out = []
    for nome in filhos(s, "Agua"):
        x, y = cu.vec(cu.prop(s, nome, "position"))
        w = int(cu.prop(s, nome, "tiles_w") or 4)
        h = int(cu.prop(s, nome, "tiles_h") or 3)
        out.append((nome, x, y - h * T, x + w * T, y))
    return out


def superficie(s, x):
    for _, x0, ys, x1, _ in aguas(s):
        if x0 <= x < x1:
            return ys
    return None


def decor_props(s, cells, tipo, x, extra):
    if extra.get("agua"):
        y = superficie(s, x)
        assert y is not None, "vitoria-regia fora d'agua (x=%d)" % x
    else:
        t = topo(cells, int(x // T))
        assert t is not None, "decoracao sem chao (x=%d)" % x
        y = t * T
    y += extra.get("dy", 0)  # nevoa: um pouco acima do chao
    props = [("position", pos(x, y)), ("tipo", tipo)]
    for k in ("tiles_w", "tiles_h"):
        if k in extra:
            props.append((k, extra[k]))
    if tipo == VITORIA:
        props += [("z_as_relative", False), ("z_index", Z_VITORIA)]
    return props


def poe_decoracao(s, cells, lista):
    s, dec = garante_ext(s, "PackedScene", DEC, "brejo_decoracao")
    for nome, tipo, x, extra in lista:
        s = poe_no(s, nome, "Decoracao", dec, props=decor_props(s, cells, tipo, x, extra))
    return s


def poe_mecanicas(s, lista):
    s, rid = garante_ext(s, "PackedScene", RAIZES, "brejo_raizes")
    s, tid = garante_ext(s, "PackedScene", TRONCO, "brejo_tronco")
    if cu.corpo(s, "Mecanicas") is None:
        s = poe_no(s, "Mecanicas", ".", tipo="Node2D", props=[("z_index", -750)])
    for nome, cena, x, y, extra in lista:
        props = [("position", pos(x, y))] + list(extra.items())
        s = poe_no(s, nome, "Mecanicas", rid if cena == "raizes" else tid, props=props)
    return s


def terreno_do_brejo(s):
    s, bid = garante_ext(s, "TileSet", BREJO_TRES, BREJO_ID)
    s = cu.poe_prop(s, "Terreno", "tile_set", 'ExtResource("%s")' % bid)
    for nome in filhos(s, "Agua"):
        s = cu.poe_prop(s, nome, "estilo", '"brejo"')
    return s


def mexe_celulas(s, poe=(), tira=()):
    m, head, cells = cu.celulas(s)
    for q in tira:
        cells.pop(q, None)
    for q in poe:
        cells[q] = (0, 1, 3, 0)  # bloco cheio; o auto-tile do level.gd escolhe o desenho
    return cu.troca_celulas(s, "Terreno", head, cells)


def tira_terreno_das_camadas(s, tira):
    """Tira as celulas tambem das camadas de mescla (rodando de novo depois do mescla_fim)."""
    for nome in ("TerrenoUmido", "TerrenoSeguinte"):
        m, head, cells = cu.celulas(s, nome)
        if m is None:
            continue
        for q in tira:
            cells.pop(q, None)
        s = cu.troca_celulas(s, nome, head, cells)
    return s
