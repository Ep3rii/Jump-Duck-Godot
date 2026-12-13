"""Escreve na cena o pilar falso (ParedeFalsa, TileMapLayer sem colisao) e a pena dourada."""
import re

import cena_util as cu
from brejo_fases_partes.texto_cena import garante_ext, poe_no, pos
from pena_secreta_partes.busca import LADO

PAREDE = "res://scripts/objetos/parede_falsa.gd"
PENA = "res://scenes/pena_dourada.tscn"
BLOCO_CHEIO = (0, 1, 3, 0)  # o auto-tile da ParedeFalsa escolhe o desenho


def _tileset_do_terreno(s):
    m = cu.corpo(s, "Terreno")
    return re.search(r'tile_set = ExtResource\("([^"]+)"\)', m.group(2)).group(1)


def poe_esconderijo(s, col, linha):
    """Pilar falso de 3x3 com a base no chao 'linha' e a pena no meio (idempotente)."""
    s, pid = garante_ext(s, "Script", PAREDE, "pena_parede_falsa")
    s, eid = garante_ext(s, "PackedScene", PENA, "pena_dourada")
    head = b"\x00\x00"
    cells = {(c, linha - k): BLOCO_CHEIO for c in range(col, col + LADO) for k in range(1, LADO + 1)}
    s = poe_no(s, "ParedeFalsa", ".", tipo="TileMapLayer", props=[
        ("z_index", "-470"), ("tile_map_data", 'PackedByteArray("%s")' % cu.empacota(head, cells)),
        ("tile_set", 'ExtResource("%s")' % _tileset_do_terreno(s)), ("script", 'ExtResource("%s")' % pid)])
    x = (col + 1) * 16 + 8
    return poe_no(s, "PenaDourada", "Itens", inst=eid, props=[("position", pos(x, linha * 16))])
