"""Mapa ascii das fases do brejo (camadas de terreno, agua, mecanicas e letras dos objetos)."""
import re
from itertools import product

import cena_util as cu
from brejo_fases_partes.dados import T
from brejo_fases_partes.terreno import aguas, todas_celulas
from brejo_fases_partes.texto_cena import filhos

# grupo da cena -> letra fixa (None = letra pelo nome do no)
PAIS_DE_OBJETOS = (("Itens", None), ("Entidades", None), ("Dicas", "?"), ("Animais", "a"))
LETRA_POR_NOME = {"Flor": "*", "Vida": "V", "Caixa": "b", "Checkpoint": "C", "Saida": "S",
                  "Raposa": "R", "Jacare": "J", "PenaDourada": "p"}


def _letra_do_objeto(nome, marca):
    if marca is not None:
        return marca
    if nome == "JacareGigante":
        return "G"
    return LETRA_POR_NOME.get(re.sub(r"\d+$", "", nome), "o")


def objetos(s):
    """[(marca, x, y)] dos objetos que aparecem no mapa."""
    out = []
    nos = [(n, marca) for pai, marca in PAIS_DE_OBJETOS for n in filhos(s, pai)]
    for n, marca in nos:
        p = cu.prop(s, n, "position")
        if p is None:
            continue
        x, y = cu.vec(p)
        out.append((_letra_do_objeto(n, marca), x, y))
    for n in filhos(s, "Jogador"):
        x, y = cu.vec(cu.prop(s, n, "position"))
        out.append(("P", x, y))
    return out


def _marca_aguas(s, marcas):
    for _, x0, ys, x1, yf in aguas(s):
        for cx, cy in product(range(int(x0 // T), int(x1 // T)), range(int(ys // T), int(yf // T))):
            marcas[(cx, cy)] = "~"


def _marca_raizes(s, n, x, y, marcas):
    alt = int(cu.prop(s, n, "altura_tiles"))
    fundo = int(cu.prop(s, n, "fundo_px"))
    for cx, cy in product((int(x // T), int(x // T) + 1), range(int(y // T) - alt, int((y + fundo) // T))):
        marcas[(cx, cy)] = "M"


def _marca_mecanicas(s, marcas):
    for n in filhos(s, "Mecanicas"):
        p = cu.prop(s, n, "position")
        if p is None:
            continue
        x, y = cu.vec(p)
        if n.startswith("RaizesMangue"):
            _marca_raizes(s, n, x, y, marcas)
        elif n.startswith("Tronco"):
            marcas.update({(int(x // T) + i, int(y // T) - 1): "T"
                           for i in range(int(cu.prop(s, n, "tiles_w") or 3))})
        elif n.startswith("Plataforma"):
            marcas.update({(int(x // T) + i, int(y // T)): "=" for i in range(3)})


def _letra(q, marcas, camadas):
    """Letra da celula: marca, senao a primeira camada (estrada, brejo, umida, terreno) que a tem."""
    if q in marcas:
        return marcas[q]
    for letra, celulas in camadas:
        if q in celulas:
            return letra
    return "."


def mapa(s, c0=None, c1=None):
    cells = todas_celulas(s)
    _, _, umida = cu.celulas(s, "TerrenoUmido")
    _, _, seg = cu.celulas(s, "TerrenoSeguinte")
    _, _, est = cu.celulas(s, "ChaoAnterior")
    w, h = cu.vec(cu.prop(s, "Level", "room_size"))
    cols, rows = int(w // T), int(h // T)
    c0 = 0 if c0 is None else c0
    c1 = cols - 1 if c1 is None else c1
    marcas = {}
    _marca_aguas(s, marcas)
    _marca_mecanicas(s, marcas)
    for m, x, y in objetos(s):
        marcas[(int(x // T), int((y - 1) // T))] = m
    camadas = (("e", est), ("%", seg), ("u", umida), ("#", cells))
    out = []
    for y in range(rows):
        linha = "".join(_letra((x, y), marcas, camadas) for x in range(c0, c1 + 1))
        out.append("%3d %s" % (y, linha))
    return "\n".join(out)
