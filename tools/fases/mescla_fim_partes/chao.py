"""Chao do fim de cada tipo de mescla (ver a docstring do mescla_fim.py). Cada funcao recebe o
texto da cena, a fase, o cabecalho e as celulas do Terreno, as colunas da mescla (c0, c1), o
numero de colunas da sala e o tile_set do Terreno, e devolve o texto novo."""
import re

import cena_util as cu
from mescla_fim_partes.config import (BREJO_ID, BREJO_TRES, LAJES_SEGUINTE, MESCLA_BREJO,
                                      PEDRA_ID, TERRA, UMIDA_ID, UMIDA_TRES)
from mescla_fim_partes.regras import (colunas_dos_pilares, entra, entra_celula, entra_laje, entra_mancha,
                                      entra_par, fracao_lajes, pilar_umido)
from mescla_fim_partes.texto_cena import garante_ext, garante_ext_pedra, poe_camada

BLOCO_CHEIO = (0, 1, 3, 0)  # bloco cheio; o auto-tile do level.gd escolhe o desenho


def _chao_de_pedra(s, head, cells, c0, c1, regra):
    """Celulas do Terreno que a 'regra' escolhe passam para a camada solida de pedra."""
    seg = {}
    for (x, y), v in list(cells.items()):
        if regra(x, y, c0, c1) and v[2] not in (8, 9):
            seg[(x, y)] = (0, 1, 3, 0)  # bloco cheio de pedra; o auto-tile escolhe o desenho
            del cells[(x, y)]
    s = cu.troca_celulas(s, "Terreno", head, cells)
    s = garante_ext_pedra(s)
    s = poe_camada(s, "TerrenoSeguinte", "Terreno",
                   '[node name="TerrenoSeguinte" type="TileMapLayer" parent="." groups=["solid_tiles"]]',
                   ["z_index = -800", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, seg),
                    'tile_set = ExtResource("%s")' % PEDRA_ID])
    return cu.tira_no(s, "ChaoSeguinte")


def chao_pedra(s, fase, head, cells, c0, c1, cols, tset):
    """Tipo "pedra": quadriculado celula a celula (Bayer 4x4)."""
    return _chao_de_pedra(s, head, cells, c0, c1, entra_celula)


def chao_lajes(s, fase, head, cells, c0, c1, cols, tset):
    """Tipo "lajes": a mesma regra da fase seguinte (fase4), emendando a fracao de pedra."""
    seguinte, f0 = LAJES_SEGUINTE[fase]
    assert cols % 4 == 0, "lajes: largura da sala fora do Bayer 4x4 da fase seguinte"
    assert abs(fracao_lajes(cols - 1, c0, c1) - f0) <= 0.25, "lajes: emenda com %s" % seguinte
    return _chao_de_pedra(s, head, cells, c0, c1, entra_laje)


def _estrada_em(cells, cols, x, y):
    """Bloco de topo de chao (com vizinhos dos lados) que pode levar a estrada por cima."""
    topo = (x, y - 1) not in cells
    lados = (x - 1, y) in cells and (x + 1, y) in cells or x in (0, cols - 1)
    return topo and lados and cells[(x, y)][2] not in (8, 9)


def chao_terra(s, fase, head, cells, c0, c1, cols, tset):
    """Tipo "terra": camada de enfeite ChaoSeguinte (estrada) no topo do chao."""
    s = cu.troca_celulas(s, "Terreno", head, cells)
    enfeite = {}
    for (x, y) in cells:
        if not entra(x, c0, c1) or x >= cols:
            continue
        if _estrada_em(cells, cols, x, y):
            ax, ay = TERRA[(x * 5 + y * 3) % len(TERRA)]
            enfeite[(x, y)] = (0, ax, ay, 0)
    s = cu.tira_no(s, "TerrenoSeguinte")
    return poe_camada(s, "ChaoSeguinte", "Terreno",
                      '[node name="ChaoSeguinte" type="TileMapLayer" parent="."]',
                      ["z_index = -799", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, enfeite),
                       "tile_set = %s" % tset])


def chao_nenhum(s, fase, head, cells, c0, c1, cols, tset):
    """Tipo "nenhum": o chao ja e o da proxima fase; so tira as camadas de mescla."""
    s = cu.troca_celulas(s, "Terreno", head, cells)
    for nome in ("TerrenoSeguinte", "ChaoSeguinte", "ChaoAnterior"):
        s = cu.tira_no(s, nome)
    return s


def _separa_brejo(cells, b0, b1, u0, u1):
    """Tira do Terreno as celulas que viram grama umida e lama do brejo: (umida, brejo)."""
    umida, brejo = {}, {}
    pilares = colunas_dos_pilares(cells)
    for (x, y), v in list(cells.items()):
        if v[2] in (8, 9):
            continue  # pontes/troncos e escadas ficam no Terreno
        if entra_mancha(x, y, b0, b1):
            brejo[(x, y)] = BLOCO_CHEIO
            del cells[(x, y)]
        elif pilar_umido(pilares[x], u0, u1) if x in pilares else entra_par(x, u0, u1):
            umida[(x, y)] = BLOCO_CHEIO
            del cells[(x, y)]
    return umida, brejo


def chao_brejo(s, fase, head, cells, b0, b1, cols, tset):
    """Tipo "brejo" (ver o comeco do mescla_fim.py): grama -> grama umida -> brejo, coluna a coluna."""
    cfg = MESCLA_BREJO[fase]
    u0, u1 = cfg["umida"]
    e0, e1 = cfg["estrada"]
    umida, brejo = _separa_brejo(cells, b0, b1, u0, u1)
    s = cu.troca_celulas(s, "Terreno", head, cells)
    s = garante_ext(s, UMIDA_TRES, UMIDA_ID)
    s = garante_ext(s, BREJO_TRES, BREJO_ID)
    s = cu.tira_no(s, "ChaoSeguinte")
    s = poe_camada(s, "TerrenoUmido", "Terreno",
                   '[node name="TerrenoUmido" type="TileMapLayer" parent="." groups=["solid_tiles"]]',
                   ["z_index = -800", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, umida),
                    'tile_set = ExtResource("%s")' % UMIDA_ID])
    s = poe_camada(s, "TerrenoSeguinte", "TerrenoUmido",
                   '[node name="TerrenoSeguinte" type="TileMapLayer" parent="." groups=["solid_tiles"]]',
                   ["z_index = -800", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, brejo),
                    'tile_set = ExtResource("%s")' % BREJO_ID])
    # estrada do comeco: a mesma do fim da fase anterior, sumindo (o contrario do "terra")
    enfeite = {}
    for (x, y) in cells:
        if x < cols and not entra(x, e0, e1) and _estrada_em(cells, cols, x, y):
            ax, ay = TERRA[(x * 5 + y * 3) % len(TERRA)]
            enfeite[(x, y)] = (0, ax, ay, 0)
    return poe_camada(s, "ChaoAnterior", "TerrenoSeguinte",
                      '[node name="ChaoAnterior" type="TileMapLayer" parent="."]',
                      ["z_index = -799", 'tile_map_data = PackedByteArray("%s")' % cu.empacota(head, enfeite),
                       "tile_set = %s" % tset])
