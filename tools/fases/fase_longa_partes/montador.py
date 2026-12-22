"""Montador: o texto de uma cena de fase longa do brejo a partir das tabelas dela.

'relevo' e 'objetos' sao os modulos de tabelas da fase (ver brejo_longo_partes e jacare_longo_partes); as
tabelas que uma fase nao tem ficam vazias."""
import cena_util as cu
from fase1_longa_partes.texto_cena import Cena, fmt, pos, uids_atuais

CENAS = ("block", "decoracao", "agua", "raizes_mangue", "tronco_boiando", "passarela", "plataforma_cai", "flor",
         "vida", "caixa", "checkpoint", "saida", "jacare", "cobra", "animal", "player")
SCRIPTS = {"level": "nucleo/level", "fundo": "cenario/fundo/fundo_fase", "camera": "nucleo/camera"}
LAMA = "res://assets/tilesets/brejo_solida.tres"
NEVOA = 23  # decoracao.gd: a origem dela e o canto esquerdo
T = 16


def _res(ident):
    return 'ExtResource("%s")' % ident


class Montador:
    def __init__(self, fase, relevo, objetos, antiga, cenas_extras=(), tilesets=None):
        self.fase, self.relevo, self.objetos = fase, relevo, objetos
        self.cena = Cena(uids_atuais(antiga))
        self.cenas = CENAS + tuple(cenas_extras)
        self.tilesets = {"lama": LAMA, **(tilesets or {})}
        self.head = cu.celulas(antiga)[1]

    # ---- pecas
    def grupo(self, nome, z):
        self.cena.no(nome, "Node2D", ".", props=[("z_index", z)])

    def poe(self, grupo, cena, nome, x, y, extras=()):
        self.cena.no(nome, None, grupo, "cena_" + cena,
                     props=[("position", pos(x, y))] + [(k, fmt(v)) for k, v in extras])

    def camada(self, nome, celulas, tileset, z):
        ordenadas = dict(sorted(celulas.items()))
        self.cena.no(nome, "TileMapLayer", ".", extra_cab=' groups=["solid_tiles"]',
                     props=[("z_index", z), ("tile_map_data", 'PackedByteArray("%s")' % cu.empacota(self.head, ordenadas)),
                            ("tile_set", _res(tileset))])

    def parede_do_fundo(self, nome, celulas, tileset, z, tom):
        """Camada so de desenho (fora do grupo solid_tiles), escurecida por 'tom'."""
        self.cena.no(nome, "TileMapLayer", ".", props=[
            ("modulate", "Color(%s, %s, %s, 1)" % tom), ("z_index", z),
            ("tile_map_data", 'PackedByteArray("%s")' % cu.empacota(self.head, dict(sorted(celulas.items())))),
            ("tile_set", _res(tileset))])

    @staticmethod
    def x(coluna):
        return coluna * T + T // 2

    def y(self, coluna, altura):
        return self.relevo.pe(self.relevo.altura_em(coluna) if altura is None else altura)

    # ---- a fase, na ordem da arvore
    def cabecalho(self):
        linhas = self.cena.linhas
        linhas += ["[gd_scene format=4]", ""]
        for ident, caminho in SCRIPTS.items():
            linhas.append('[ext_resource type="Script" path="res://scripts/%s.gd" id="%s"]' % (caminho, ident))
        for ident, caminho in self.tilesets.items():
            linhas.append('[ext_resource type="TileSet" path="%s" id="%s"]' % (caminho, ident))
        for cena in self.cenas:
            linhas.append('[ext_resource type="PackedScene" path="res://scenes/%s.tscn" id="cena_%s"]' % (cena, cena))

    def level_e_fundo(self, tema, sobe, camera_y):
        largura, altura = self.relevo.COLS * T, self.relevo.ROWS * T
        self.cena.no("Level", "Node2D", props=[
            ("script", _res("level")), ("level_id", '"%s"' % self.fase),
            ("room_size", "Vector2i(%d, %d)" % (largura, altura)), ("camera_offset_y", camera_y)])
        self.cena.no("Fundo", "Node2D", ".", props=[
            ("z_index", -990), ("script", _res("fundo")), ("tema", tema), ("sobe", sobe),
            ("trecho_escuro", "Vector4(%d, %d, %d, %d)" % tuple(coluna * T for coluna in self.relevo.PENUMBRA))])
        self.grupo("Moldura", -800)
        self.poe("Moldura", "block", "ParedeEsq", -16, altura, [("tiles_h", self.relevo.ROWS + 8)])
        self.poe("Moldura", "block", "ParedeDir", largura, altura, [("tiles_h", self.relevo.ROWS + 8)])
        self.poe("Moldura", "block", "Teto", 0, 0, [("tiles_w", self.relevo.COLS)])

    def agua_e_decoracao(self):
        self.grupo("Agua", -480)
        for nome, c0, c1 in self.relevo.LAGOS:
            fundo = -self.relevo.altura_em(c0)
            self.poe("Agua", "agua", nome, c0 * T, self.relevo.pe(-fundo),
                     [("tiles_w", c1 - c0 + 1), ("tiles_h", fundo), ("estilo", "brejo")])
        self.grupo("Decoracao", -900)
        for i, (tipo, coluna, altura, extras) in enumerate(self.objetos.DECORACAO):
            extras = dict(extras)
            nome, dy = extras.pop("nome", "Decor%02d" % (i + 1)), extras.pop("dy", 0)
            x = coluna * T if tipo == NEVOA else self.x(coluna)
            self.poe("Decoracao", "decoracao", nome, x, self.y(coluna, altura) + dy, [("tipo", tipo)] + list(extras.items()))

    def mecanicas(self):
        self.grupo("Mecanicas", -750)
        relevo, agua = self.relevo, self.relevo.pe(0)
        for nome, coluna, afundados, tronco in relevo.MANGUES:
            self.poe("Mecanicas", "raizes_mangue", nome, coluna * T, agua,
                     [("altura_tiles", tronco or relevo.BASE), ("fundo_px", afundados * T)])
        for nome, coluna, largura, *extras in relevo.TRONCOS:
            self.cena.no(nome, None, "Mecanicas", "cena_tronco_boiando", props=[
                ("position", pos(coluna * T, agua)), ("tiles_w", largura)] + [("fase", fase) for fase in extras])
        # (origem no canto inferior esquerdo do bloco: o topo fica 1 bloco acima)
        for nome, coluna, largura, altura, estilo in relevo.PASSARELAS:
            self.poe("Mecanicas", "passarela", nome, coluna * T, relevo.pe(altura) + T, [
                ("tiles_w", largura), ("estaca_tiles", self._estacas(coluna, altura, estilo)), ("estilo", estilo)])
        for nome, coluna, altura, material in relevo.QUE_CAEM:
            self.poe("Mecanicas", "plataforma_cai", nome, coluna * T, relevo.pe(altura) + T, [("material_da_peca", material)])

    def _estacas(self, coluna, altura, estilo):
        return 0 if estilo == "telhado" else altura - 1 - self.relevo.altura_em(coluna)

    def itens(self):
        objetos = self.objetos
        self.grupo("Itens", -700)
        for cena, lista in (("flor", objetos.FLORES), ("vida", objetos.VIDAS)):
            for nome, coluna, altura in lista:
                self.poe("Itens", cena, nome, self.x(coluna), self.y(coluna, altura))
        for cena, lista in (("caixa", objetos.CAIXAS), ("checkpoint", objetos.CHECKPOINTS)):
            for nome, coluna, *altura in lista:
                self.poe("Itens", cena, nome, self.x(coluna), self.y(coluna, altura[0] if altura else None))
        self.poe("Itens", "saida", "Saida", *objetos.SAIDA)

    def entidades(self):
        self.grupo("Entidades", -600)
        for nome, cena, coluna, altura in self.objetos.INIMIGOS:
            extras = [("comeca_mergulhado", True)] if nome in self.objetos.MERGULHADOS else []
            y = self.y(coluna, altura) + (6 if cena == "jacare" else 0)
            self.poe("Entidades", cena, nome, self.x(coluna), y, extras)

    def sapo(self, nome, coluna, falas):
        self.grupo("Dicas", -450)
        self.cena.no(nome, None, "Dicas", "cena_animal", props=[
            ("position", pos(self.x(coluna), self.y(coluna, None))), ("bicho", '"sapo"'),
            ("falas", "PackedStringArray(%s)" % ", ".join('"%s"' % f for f in falas))])

    def pato_e_camera(self):
        self.grupo("Jogador", -500)
        self.poe("Jogador", "player", "Player", *self.objetos.PLAYER)
        self.cena.no("Camera", "Camera2D", ".", props=[("anchor_mode", 0), ("script", _res("camera"))])

    def texto(self):
        return "\n".join(self.cena.linhas) + "\n"
