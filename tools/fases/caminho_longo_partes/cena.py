"""O texto inteiro de scenes/fase1.tscn a partir das tabelas (o chao umido, a lama e a estrada do
comeco entram depois, por mescla_fim)."""
import cena_util as cu
from caminho_longo_partes.novidades import CENAS_NOVAS, poe_novidades
from caminho_longo_partes.objetos import (ANIMAIS, CAIXAS, CHECKPOINTS, DECORACAO, FLORES, INIMIGOS,
                                          PLAYER, SAIDA, VIDAS)
from caminho_longo_partes.relevo import (COLS, LAGOS, PLATAFORMAS, ROWS, T, altura_em, linha, pe)
from caminho_longo_partes.terreno import monta_fundo_da_toca
from fase1_longa_partes.texto_cena import Cena, fmt, pos, uids_atuais

CENAS = ("block", "decoracao", "agua", "plataforma", "flor", "vida", "caixa", "checkpoint", "saida",
         "raposa", "cobra", "animal", "player") + CENAS_NOVAS
SCRIPTS = {"level": "nucleo/level", "fundo": "cenario/fundo/fundo_fase", "camera": "nucleo/camera"}
GRAMA = "res://assets/tilesets/grama_solida.tres"
FUNDO_DO_LAGO = 3  # blocos de agua
VIRA_BREJO = (7680, 8580)  # px: entre estes x o fundo passa do campo para o brejo
Z_FUNDO_DA_TOCA = -985
TOM_DA_TOCA = "Color(0.66, 0.6, 0.62, 1)"  # so um pouco mais escura: a toca e clara (decisao do dono)
FUNDO_SOBE = 4  # blocos: os montes ficam entre a estrada (altura 0) e a ponte (altura 8 a 12)


def _res(ident):
    return 'ExtResource("%s")' % ident


def _cabecalho(c):
    c.linhas += ["[gd_scene format=4]", ""]
    for ident, caminho in SCRIPTS.items():
        c.linhas.append('[ext_resource type="Script" path="res://scripts/%s.gd" id="%s"]' % (caminho, ident))
    c.linhas.append('[ext_resource type="TileSet" path="%s" id="grama"]' % GRAMA)
    for cena in CENAS:
        c.linhas.append('[ext_resource type="PackedScene" path="res://scenes/%s.tscn" id="cena_%s"]' % (cena, cena))


def _grupo(c, nome, z):
    c.no(nome, "Node2D", ".", props=[("z_index", z)])


def _poe(c, grupo, cena, nome, x, y, extras=()):
    c.no(nome, None, grupo, "cena_" + cena,
         props=[("position", pos(x, y))] + [(k, fmt(v)) for k, v in extras])


def _level_e_moldura(c, head, celulas):
    c.no("Level", "Node2D", props=[("script", _res("level")), ("level_id", '"fase1"'),
                                   ("room_size", "Vector2i(%d, %d)" % (COLS * T, ROWS * T))])
    c.no("Fundo", "Node2D", ".", props=[("z_index", -990), ("script", _res("fundo")), ("tema", 2),
                                        ("sobe", FUNDO_SOBE), ("tema_do_fim", 3),
                                        ("muda_entre", "Vector2(%d, %d)" % VIRA_BREJO)])
    _grupo(c, "Moldura", -800)
    _poe(c, "Moldura", "block", "ParedeEsq", -16, ROWS * T, [("tiles_h", ROWS + 8)])
    _poe(c, "Moldura", "block", "ParedeDir", COLS * T, ROWS * T, [("tiles_h", ROWS + 8)])
    _poe(c, "Moldura", "block", "Teto", 0, 0, [("tiles_w", COLS)])
    c.no("FundoDaToca", "TileMapLayer", ".", extra_cab=' groups=["comodo_fechado"]', props=[
        ("modulate", TOM_DA_TOCA), ("z_index", Z_FUNDO_DA_TOCA),
        ("tile_map_data", 'PackedByteArray("%s")' % cu.empacota(head, dict(sorted(monta_fundo_da_toca().items())))),
        ("tile_set", _res("grama"))])
    ordenadas = dict(sorted(celulas.items()))
    c.no("Terreno", "TileMapLayer", ".", extra_cab=' groups=["solid_tiles"]',
         props=[("z_index", -800), ("tile_map_data", 'PackedByteArray("%s")' % cu.empacota(head, ordenadas)),
                ("tile_set", _res("grama"))])


def meio(coluna):
    return coluna * T + T // 2


def _pe_na_coluna(coluna, altura):
    return pe(altura_em(coluna) if altura is None else altura)


def _agua_e_decoracao(c):
    _grupo(c, "Agua", -480)
    for nome, c0, c1, altura, estilo in LAGOS:
        fundo = (linha(altura) + FUNDO_DO_LAGO) * T
        _poe(c, "Agua", "agua", nome, c0 * T, fundo,
             [("tiles_w", c1 - c0 + 1), ("tiles_h", FUNDO_DO_LAGO), ("estilo", estilo)])
    _grupo(c, "Decoracao", -900)
    for i, (tipo, coluna, extras) in enumerate(DECORACAO):
        _poe(c, "Decoracao", "decoracao", "Decor%02d" % (i + 1), meio(coluna), _pe_na_coluna(coluna, None),
             [("tipo", tipo)] + list(extras.items()))


def _mecanicas(c):
    _grupo(c, "Mecanicas", -750)
    for nome, coluna, altura, (dx, sobe), tema in PLATAFORMAS:
        # (origem da plataforma: canto inferior esquerdo; o topo fica 1 bloco acima)
        c.no(nome, None, "Mecanicas", "cena_plataforma", props=[
            ("position", pos(coluna * T, pe(altura) + T)), ("deslocamento", pos(dx * T, -sobe * T)),
            ("espera", 40), ("tema", tema)])


def _itens(c):
    _grupo(c, "Itens", -700)
    for cena, lista in (("flor", FLORES), ("vida", VIDAS)):
        for nome, coluna, altura in lista:
            _poe(c, "Itens", cena, nome, meio(coluna), _pe_na_coluna(coluna, altura))
    for cena, lista in (("caixa", CAIXAS), ("checkpoint", CHECKPOINTS)):
        for nome, coluna in lista:
            _poe(c, "Itens", cena, nome, meio(coluna), _pe_na_coluna(coluna, None))
    _poe(c, "Itens", "saida", "Saida", *SAIDA)


def _personagens(c):
    _grupo(c, "Entidades", -600)
    for nome, cena, coluna, altura in INIMIGOS:
        _poe(c, "Entidades", cena, nome, meio(coluna), _pe_na_coluna(coluna, altura))
    _grupo(c, "Animais", -450)
    for nome, bicho, coluna, esquerda, falas in ANIMAIS:
        lista = ", ".join('"%s"' % f for f in falas)
        c.no(nome, None, "Animais", "cena_animal", props=[
            ("position", pos(meio(coluna), _pe_na_coluna(coluna, None))), ("bicho", '"%s"' % bicho),
            ("olha_esquerda", fmt(esquerda)), ("falas", "PackedStringArray(%s)" % lista)])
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
    poe_novidades(c)
    _itens(c)
    _personagens(c)
    return "\n".join(c.linhas) + "\n"
