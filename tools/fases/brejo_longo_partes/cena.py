"""O texto inteiro de scenes/fase2.tscn a partir das tabelas."""
import cena_util as cu
from brejo_longo_partes.objetos import (CAIXAS, CHECKPOINTS, DECORACAO, FLORES, INIMIGOS, MERGULHADOS, PLAYER, SAIDA,
                                        SAPO, VIDAS)
from brejo_longo_partes.relevo import (BASE, CEU, COLS, LAGOS, MANGUES, PASSARELAS, PENUMBRA, PODRES, ROWS, T,
                                       TRONCOS, altura_em, pe)
from brejo_longo_partes.terreno import monta_paredoes
from fase1_longa_partes.texto_cena import Cena, fmt, pos, uids_atuais

CENAS = ("block", "decoracao", "agua", "raizes_mangue", "tronco_boiando", "passarela", "plataforma_cai", "flor",
         "vida", "caixa", "checkpoint", "saida", "jacare", "cobra", "animal", "player")
SCRIPTS = {"level": "nucleo/level", "fundo": "cenario/fundo/fundo_fase", "camera": "nucleo/camera"}
LAMA = "res://assets/tilesets/brejo_solida.tres"
TEMA_BREJO = 3
FUNDO_SOBE = 5  # blocos: os montes na altura da linha d'agua
CAMERA_Y = -16.0  # mostra a agua embaixo do pato


def _res(ident):
    return 'ExtResource("%s")' % ident


def _cabecalho(c):
    c.linhas += ["[gd_scene format=4]", ""]
    for ident, caminho in SCRIPTS.items():
        c.linhas.append('[ext_resource type="Script" path="res://scripts/%s.gd" id="%s"]' % (caminho, ident))
    c.linhas.append('[ext_resource type="TileSet" path="%s" id="lama"]' % LAMA)
    for cena in CENAS:
        c.linhas.append('[ext_resource type="PackedScene" path="res://scenes/%s.tscn" id="cena_%s"]' % (cena, cena))


def _grupo(c, nome, z):
    c.no(nome, "Node2D", ".", props=[("z_index", z)])


def _poe(c, grupo, cena, nome, x, y, extras=()):
    c.no(nome, None, grupo, "cena_" + cena, props=[("position", pos(x, y))] + [(k, fmt(v)) for k, v in extras])


def _level_e_moldura(c, head, celulas):
    c.no("Level", "Node2D", props=[("script", _res("level")), ("level_id", '"fase2"'),
                                   ("room_size", "Vector2i(%d, %d)" % (COLS * T, ROWS * T)),
                                   ("camera_offset_y", CAMERA_Y)])
    c.no("Fundo", "Node2D", ".", props=[
        ("z_index", -990), ("script", _res("fundo")), ("tema", TEMA_BREJO), ("sobe", FUNDO_SOBE),
        ("trecho_escuro", "Vector4(%d, %d, %d, %d)" % tuple(coluna * T for coluna in PENUMBRA))])
    _grupo(c, "Moldura", -800)
    _poe(c, "Moldura", "block", "ParedeEsq", -16, ROWS * T, [("tiles_h", ROWS + 8)])
    _poe(c, "Moldura", "block", "ParedeDir", COLS * T, ROWS * T, [("tiles_h", ROWS + 8)])
    _poe(c, "Moldura", "block", "Teto", 0, 0, [("tiles_w", COLS)])
    ordenadas = dict(sorted(celulas.items()))
    c.no("Terreno", "TileMapLayer", ".", extra_cab=' groups=["solid_tiles"]',
         props=[("z_index", -800), ("tile_map_data", 'PackedByteArray("%s")' % cu.empacota(head, ordenadas)),
                ("tile_set", _res("lama"))])
    # na frente da agua (-480), senao a linha d'agua passaria por cima das paredes
    c.no("ParedoesDoCanal", "TileMapLayer", ".", extra_cab=' groups=["solid_tiles"]',
         props=[("z_index", -470), ("tile_map_data", 'PackedByteArray("%s")' % cu.empacota(head, monta_paredoes())),
                ("tile_set", _res("lama"))])


def _x(coluna):
    return coluna * T + T // 2


def _y(coluna, altura):
    return pe(altura_em(coluna) if altura is None else altura)


def _agua_e_decoracao(c):
    _grupo(c, "Agua", -480)
    for nome, c0, c1 in LAGOS:
        fundo = -altura_em(c0)
        _poe(c, "Agua", "agua", nome, c0 * T, pe(-fundo),
             [("tiles_w", c1 - c0 + 1), ("tiles_h", fundo), ("estilo", "brejo")])
    _grupo(c, "Decoracao", -900)
    for i, (tipo, coluna, altura, extras) in enumerate(DECORACAO):
        _poe(c, "Decoracao", "decoracao", "Decor%02d" % (i + 1), _x(coluna), _y(coluna, altura),
             [("tipo", tipo)] + list(extras.items()))


def _mecanicas(c):
    _grupo(c, "Mecanicas", -750)
    for nome, coluna, afundados, tronco in MANGUES:
        _poe(c, "Mecanicas", "raizes_mangue", nome, coluna * T, pe(0),
             [("altura_tiles", BASE if tronco == CEU else tronco), ("fundo_px", afundados * T)])
    for nome, coluna, largura in TRONCOS:
        _poe(c, "Mecanicas", "tronco_boiando", nome, coluna * T, pe(0), [("tiles_w", largura)])
    # (origem no canto inferior esquerdo do bloco: o topo fica 1 bloco acima)
    for nome, coluna, largura, altura, estilo in PASSARELAS:
        _poe(c, "Mecanicas", "passarela", nome, coluna * T, pe(altura) + T,
             [("tiles_w", largura), ("estaca_tiles", _estacas(coluna, altura, estilo)), ("estilo", estilo)])
    for nome, coluna, altura in PODRES:
        _poe(c, "Mecanicas", "plataforma_cai", nome, coluna * T, pe(altura) + T, [("material_da_peca", "madeira")])


def _estacas(coluna, altura, estilo):
    return 0 if estilo == "telhado" else altura - 1 - altura_em(coluna)


def _itens(c):
    _grupo(c, "Itens", -700)
    for cena, lista in (("flor", FLORES), ("vida", VIDAS)):
        for nome, coluna, altura in lista:
            _poe(c, "Itens", cena, nome, _x(coluna), _y(coluna, altura))
    for cena, lista in (("caixa", CAIXAS), ("checkpoint", CHECKPOINTS)):
        for nome, coluna in lista:
            _poe(c, "Itens", cena, nome, _x(coluna), _y(coluna, None))
    _poe(c, "Itens", "saida", "Saida", *SAIDA)


def _personagens(c):
    _grupo(c, "Entidades", -600)
    for nome, cena, coluna, altura in INIMIGOS:
        extras = [("comeca_mergulhado", True)] if nome in MERGULHADOS else []
        _poe(c, "Entidades", cena, nome, _x(coluna), _y(coluna, altura) + (6 if cena == "jacare" else 0), extras)
    _grupo(c, "Dicas", -450)
    nome, coluna, falas = SAPO
    c.no(nome, None, "Dicas", "cena_animal", props=[
        ("position", pos(_x(coluna), _y(coluna, None))), ("bicho", '"sapo"'),
        ("falas", "PackedStringArray(%s)" % ", ".join('"%s"' % f for f in falas))])
    _grupo(c, "Jogador", -500)
    _poe(c, "Jogador", "player", "Player", *PLAYER)
    c.no("Camera", "Camera2D", ".", props=[("anchor_mode", 0), ("script", _res("camera"))])


def monta_cena(antiga, celulas):
    """'antiga': a cena atual (so os unique_id dos nos que continuam)."""
    _, head, _ = cu.celulas(antiga)
    c = Cena(uids_atuais(antiga))
    _cabecalho(c)
    _level_e_moldura(c, head, celulas)
    _agua_e_decoracao(c)
    _mecanicas(c)
    _itens(c)
    _personagens(c)
    return "\n".join(c.linhas) + "\n"
