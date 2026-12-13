"""Solidos e ventos lidos de scenes/fase8.tscn (Terreno, pedras que caem, moldura, portao)."""
import cena_util as cu


def solidos(s):
    """(retangulos solidos, {nome da pedra: retangulo}) da cena, com o portao fechado."""
    _, _, cells = cu.celulas(s)
    sol = [(x * 16.0, y * 16.0, 16.0, 16.0) for (x, y) in cells]
    pedras = {}
    for nome in _nomes_das_pedras(s):
        x, y = cu.vec(cu.prop(s, nome, "position"))
        w = int(cu.prop(s, nome, "tiles_w") or 2)
        r = (x, y - 16.0, 16.0 * w, 16.0)
        sol.append(r)
        pedras[nome] = r
    # moldura: paredes fora da sala e o teto
    w, h = cu.vec(cu.prop(s, "Level", "room_size"))
    sol += [(-16.0, -200.0, 16.0, h + 400.0), (w, -200.0, 16.0, h + 400.0)]
    # portao fechado (48x64 sobre a soleira)
    px, py = cu.vec(cu.prop(s, "PortaoTopo", "position"))
    sol.append((px - 24.0, py - 64.0, 48.0, 64.0))
    return sol, pedras


def _nomes_das_pedras(s):
    """Pedra1, Pedra2, ... que existem: a numeracao pode pular ate a 12; depois para na 1a falta."""
    i = 1
    while i <= 12 or cu.corpo(s, "Pedra%d" % i) is not None:
        nome = "Pedra%d" % i
        if cu.corpo(s, nome) is not None:
            yield nome
        i += 1


def vento_rect(s, nome):
    x, y = cu.vec(cu.prop(s, nome, "position"))
    tw = int(cu.prop(s, nome, "tiles_w") or 4)
    th = int(cu.prop(s, nome, "tiles_h") or 4)
    return (x, y - 16.0 * th, 16.0 * tw, 16.0 * th)


def forca(s, nome):
    f = cu.prop(s, nome, "forca")
    return min(float(f) if f else 0.5, 0.7)  # vento.gd LIMITE_H
