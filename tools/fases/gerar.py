"""Gerador de cenas de fase (.tscn) a partir de um mapa montado em codigo.

As fases reconstruidas na reforma da torre (Fase 5 = fase4, Fase 6 = fase5, Fase 10 =
fase_final) saem daqui: o mapa de tiles e montado com funcoes (chao, degraus, escadas) e os
objetos sao listados com posicao em px do mundo. Assim da para mexer no desenho da fase e
gerar de novo, sem editar o tile_map_data (base64) na mao.

Uso: python tools/fases/gerar.py <fase4|fase5|fase_final|todas>
Sem argumento so mostra o uso e a previa ascii (nao grava nada).
Grava scenes/<fase>.tscn (o Godot reimporta ao abrir; rode o --import nos testes).

Tiles (tileset de pedra 16x16, auto-tile em level.gd _retile_grass):
  bloco cheio = atlas (1, 3); escada que sobe para a direita = (0, 9); para a esquerda = (1, 9);
  laje fina (plataforma de pedra) = linha 8.
Origens dos objetos (ver os scripts): porta, placa, block, plataforma, escalavel, perigo e vento
no canto INFERIOR esquerdo; o resto no pe/centro (pato, caixa, flor, chave, checkpoint...)."""
import base64
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCENES = os.path.join(ROOT, "scenes")
T = 16

CHEIO = (1, 3)
SOBE_DIR = (0, 9)
SOBE_ESQ = (1, 9)
LAJE = (1, 8)


# ------------------------------------------------------------------ valores do Godot
class V2(tuple):
    def gd(self):
        return "Vector2(%s, %s)" % (_n(self[0]), _n(self[1]))


class R2(tuple):
    def gd(self):
        return "Rect2(%s)" % ", ".join(_n(v) for v in self)


class NP(str):
    def gd(self):
        return 'NodePath("%s")' % self


class NPA(list):
    def gd(self):
        return "Array[NodePath]([%s])" % ", ".join('NodePath("%s")' % p for p in self)


class PV2(list):
    def gd(self):
        return "PackedVector2Array(%s)" % ", ".join("%s, %s" % (_n(a), _n(b)) for a, b in self)


class PSA(list):
    def gd(self):
        return "PackedStringArray(%s)" % ", ".join('"%s"' % s for s in self)


def _n(v):
    return str(int(v)) if float(v).is_integer() else str(v)


def gd(v):
    if hasattr(v, "gd"):
        return v.gd()
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return _n(v) if isinstance(v, int) else (str(v) if not float(v).is_integer() else "%s.0" % int(v))
    if isinstance(v, str):
        return '"%s"' % v.replace('"', '\\"').replace("\n", "\\n")
    raise TypeError(v)


# ------------------------------------------------------------------------ mapa
class Mapa:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.cells = {}

    def bloco(self, x0, y0, x1, y1, t=CHEIO):
        """Retangulo de celulas (inclusive)."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.cols and 0 <= y < self.rows:
                    self.cells[(x, y)] = t

    def vazio(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.cells.pop((x, y), None)

    def chao(self, x0, x1, topo):
        """Chao com a superficie na linha 'topo' (solido de topo ate o fundo)."""
        self.bloco(x0, topo, x1, self.rows - 1)

    def escada_sobe(self, x, base, n):
        """n degraus subindo para a direita a partir do chao 'base' (superficie). Depois da
        escada o chao fica em base - n (coloque o patamar a partir da coluna x + n)."""
        for i in range(n):
            self.cells[(x + i, base - 1 - i)] = SOBE_DIR
            self.bloco(x + i, base - i, x + i, self.rows - 1)

    def escada_desce(self, x, topo, n):
        """n degraus descendo para a direita a partir do patamar 'topo' ate topo + n."""
        for i in range(n):
            self.cells[(x + i, topo + i)] = SOBE_ESQ
            self.bloco(x + i, topo + i + 1, x + i, self.rows - 1)

    def moldura(self, teto=2):
        """Teto de 'teto' linhas e paredes nas pontas."""
        self.bloco(0, 0, self.cols - 1, teto - 1)
        self.bloco(0, 0, 0, self.rows - 1)
        self.bloco(self.cols - 1, 0, self.cols - 1, self.rows - 1)

    def dados(self):
        b = bytearray(struct.pack("<H", 0))
        for (x, y), (ax, ay) in sorted(self.cells.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            b += struct.pack("<hhHHHH", x, y, 0, ax, ay, 0)
        return base64.b64encode(bytes(b)).decode()


# ---------------------------------------------------------------------- cena
CENAS = {
    "block": "block", "porta": "porta", "placa": "placa", "escalavel": "escalavel",
    "plataforma": "plataforma", "plataforma_cai": "plataforma_cai", "vento": "vento",
    "caixa": "caixa", "chave": "chave", "flor": "flor", "vida": "vida", "checkpoint": "checkpoint",
    "saida": "saida", "gaviaozinho": "gaviaozinho", "aguia": "aguia", "dica": "dica",
    "player": "player", "decoracao": "decoracao", "arena_chefe": "arena_chefe",
    "gaviao_chefe": "gaviao_chefe", "porta_trono": "porta_trono", "perigo": "perigo",
}
# grupo de cada tipo (no pai) e z_index do grupo
GRUPO = {
    "decoracao": "Decoracao", "block": "Mecanicas", "porta": "Mecanicas", "placa": "Mecanicas",
    "escalavel": "Mecanicas", "plataforma": "Mecanicas", "plataforma_cai": "Mecanicas",
    "vento": "Mecanicas", "arena_chefe": "Mecanicas", "porta_trono": "Mecanicas",
    "perigo": "Mecanicas", "caixa": "Itens", "chave": "Itens", "flor": "Itens", "vida": "Itens",
    "checkpoint": "Itens", "saida": "Itens", "gaviaozinho": "Entidades", "aguia": "Entidades",
    "gaviao_chefe": "Entidades", "dica": "Dicas", "player": "Jogador",
}
Z = {"Decoracao": -850, "Mecanicas": -750, "Itens": -700, "Entidades": -600, "Dicas": -450,
     "Jogador": -500}


class Fase:
    def __init__(self, level_id, cols, rows, hora=3, andar=0, portal_inicio="", camera_offset_y=-50.0,
                 tileset="pedra_solida"):
        self.level_id = level_id
        self.mapa = Mapa(cols, rows)
        self.hora, self.andar = hora, andar
        self.portal_inicio = portal_inicio
        self.camera_offset_y = camera_offset_y
        self.tileset = tileset
        self.objs = []  # (tipo, nome, pos, props)
        self._n = {}

    def add(self, tipo_obj, x, y, nome=None, **props):
        tipo = tipo_obj
        if nome is None:
            base = tipo.capitalize().replace("_", "")
            self._n[base] = self._n.get(base, 0) + 1
            nome = "%s%d" % (base, self._n[base])
        self.objs.append((tipo, nome, (x, y), props))
        return "%s/%s" % (GRUPO[tipo], nome)

    def tscn(self):
        W, H = self.mapa.cols * T, self.mapa.rows * T
        tipos = sorted({o[0] for o in self.objs} | {"block"})
        ext = []
        ids = {}
        def add_ext(kind, path, key):
            ids[key] = "%d_%s" % (len(ext) + 1, key)
            ext.append('[ext_resource type="%s" path="%s" id="%s"]' % (kind, path, ids[key]))
        add_ext("Script", "res://scripts/level.gd", "level")
        add_ext("Script", "res://scripts/parallax.gd", "parallax")
        add_ext("TileSet", "res://assets/tilesets/%s.tres" % self.tileset, "tileset")
        add_ext("Script", "res://scripts/camera.gd", "camera")
        for t in tipos:
            add_ext("PackedScene", "res://scenes/%s.tscn" % CENAS[t], t)
        out = ["[gd_scene format=4]", ""] + ext + [""]
        lvl = ['[node name="Level" type="Node2D"]', 'script = ExtResource("%s")' % ids["level"],
               'level_id = "%s"' % self.level_id, "room_size = Vector2i(%d, %d)" % (W, H)]
        if self.camera_offset_y != -50.0:
            lvl.append("camera_offset_y = %s" % gd(float(self.camera_offset_y)))
        if self.portal_inicio:
            lvl.append('portal_inicio = "%s"' % self.portal_inicio)
        out += lvl + [""]
        out += ['[node name="Parallax" type="Node2D" parent="."]', "z_index = -990",
                'script = ExtResource("%s")' % ids["parallax"], "cenario = 1",
                "hora = %d" % self.hora, "andar = %d" % self.andar, ""]
        # moldura: paredes e teto fora da sala (so seguram o pato)
        out += ['[node name="Moldura" type="Node2D" parent="."]', "z_index = -800", ""]
        for nome, pos, props in [("ParedeEsq", (-16, H), {"tiles_h": H // T + 8}),
                                 ("ParedeDir", (W, H), {"tiles_h": H // T + 8}),
                                 ("Teto", (0, 0), {"tiles_w": W // T})]:
            out += ['[node name="%s" type="Node2D" parent="Moldura" instance=ExtResource("%s")]' % (nome, ids["block"])]
            if pos != (0, 0):
                out.append("position = Vector2(%d, %d)" % pos)
            out += ["%s = %s" % (k, gd(v)) for k, v in props.items()] + [""]
        out += ['[node name="Terreno" type="TileMapLayer" parent="." groups=["solid_tiles"]]',
                "z_index = -800", 'tile_map_data = PackedByteArray("%s")' % self.mapa.dados(),
                'tile_set = ExtResource("%s")' % ids["tileset"], ""]
        grupos = []
        for o in self.objs:
            g = GRUPO[o[0]]
            if g not in grupos:
                grupos.append(g)
        ordem = ["Decoracao", "Mecanicas", "Itens", "Entidades", "Dicas", "Jogador"]
        for g in [g for g in ordem if g in grupos]:
            out += ['[node name="%s" type="Node2D" parent="."]' % g, "z_index = %d" % Z[g], ""]
            for tipo, nome, (x, y), props in [o for o in self.objs if GRUPO[o[0]] == g]:
                out.append('[node name="%s" type="Node2D" parent="%s" instance=ExtResource("%s")]' % (nome, g, ids[tipo]))
                if (x, y) != (0, 0):
                    out.append("position = %s" % V2((x, y)).gd())
                out += ["%s = %s" % (k, gd(v)) for k, v in props.items()]
                out.append("")
        out += ['[node name="Camera" type="Camera2D" parent="."]', "anchor_mode = 0",
                'script = ExtResource("%s")' % ids["camera"], ""]
        return "\n".join(out)

    def nos_emitidos(self):
        """Caminhos (relativos ao Level) de todos os nos que tscn() escreve."""
        nos = {"", "Parallax", "Moldura", "Moldura/ParedeEsq", "Moldura/ParedeDir", "Moldura/Teto",
               "Terreno", "Camera"}
        for tipo, nome, pos, props in self.objs:
            nos.add(GRUPO[tipo])
            nos.add("%s/%s" % (GRUPO[tipo], nome))
        return nos

    def conferir_caminhos(self):
        """Lista de erros: NodePath (NP/NPA) que nao aponta para um no emitido na mesma cena."""
        nos = self.nos_emitidos()
        erros = []
        for tipo, nome, pos, props in self.objs:
            origem = [GRUPO[tipo], nome]
            for k, v in props.items():
                caminhos = [v] if isinstance(v, NP) else list(v) if isinstance(v, NPA) else []
                for c in caminhos:
                    if c.startswith("/"):
                        erros.append("%s/%s.%s: caminho absoluto '%s'" % (origem[0], nome, k, c))
                        continue
                    atual = list(origem)
                    ok = True
                    for parte in c.split("/"):
                        if parte in ("", "."):
                            continue
                        if parte == "..":
                            if not atual:
                                ok = False
                                break
                            atual.pop()
                        else:
                            atual.append(parte)
                    if not ok or "/".join(atual) not in nos:
                        erros.append("%s/%s.%s: '%s' nao aponta para um no da cena" % (origem[0], nome, k, c))
        return erros

    def gravar(self):
        erros = self.conferir_caminhos()
        if erros:
            sys.exit("ERRO em %s, nada gravado:\n  %s" % (self.level_id, "\n  ".join(erros)))
        path = os.path.join(SCENES, self.level_id + ".tscn")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(self.tscn())
        print("gravado", path)

    def ascii(self):
        """Previa do mapa (so tiles e letras dos objetos), para conferir no terminal."""
        let = {"flor": "f", "chave": "k", "porta": "D", "caixa": "x", "gaviaozinho": "g", "aguia": "A",
               "checkpoint": "C", "saida": "S", "player": "P", "vida": "v", "placa": "_",
               "plataforma": "=", "plataforma_cai": "~", "escalavel": "|", "dica": "i",
               "gaviao_chefe": "G", "porta_trono": "O", "vento": "w"}
        g = [[" "] * self.mapa.cols for _ in range(self.mapa.rows)]
        for (x, y), t in self.mapa.cells.items():
            g[y][x] = "/" if t == SOBE_DIR else "\\" if t == SOBE_ESQ else "-" if t[1] == 8 else "#"
        for tipo, nome, (x, y), props in self.objs:
            if tipo in let:
                gx, gy = int(x // T), int((y - 1) // T)
                if 0 <= gy < self.mapa.rows and 0 <= gx < self.mapa.cols:
                    g[gy][gx] = let[tipo]
        head = "".join(str((i // 10) % 10) if i % 10 == 0 else " " for i in range(self.mapa.cols))
        return "\n".join(["   " + head] + ["%2d %s" % (i, "".join(r)) for i, r in enumerate(g)])


def px(c):
    """Coluna/linha -> px (borda)."""
    return c * T


def meio(c):
    return c * T + 8


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import fases_torre
    uso = "Uso: python tools/fases/gerar.py <%s|todas>" % "|".join(fases_torre.FASES)
    if len(sys.argv) < 2:
        # sem argumento: so a previa, nada e gravado (evita regravar as cenas sem querer)
        for nome, fn in fases_torre.FASES.items():
            print("== %s (previa, nao gravada)" % nome)
            print(fn().ascii())
        print(uso)
        sys.exit(0)
    alvo = sys.argv[1]
    if alvo != "todas" and alvo not in fases_torre.FASES:
        sys.exit("fase desconhecida: %s\n%s" % (alvo, uso))
    fases = [fn() for nome, fn in fases_torre.FASES.items() if alvo in (nome, "todas")]
    erros = [e for f in fases for e in f.conferir_caminhos()]
    if erros:
        sys.exit("ERRO: NodePath sem no correspondente, nada gravado:\n  " + "\n  ".join(erros))
    for f in fases:
        print(f.ascii())
        f.gravar()
