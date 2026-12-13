"""Gerador de cenas de fase (.tscn) a partir de um mapa montado em codigo.

As fases da torre feitas por codigo (Fase 5 = fase4, Fase 6 = fase5, Fase 7 = fase6, Fase 8 =
fase7 e Fase 10 = fase_final) saem daqui: o mapa de tiles e montado com funcoes (chao, degraus,
escadas, lances finos, tapete) e os objetos sao listados com posicao em px do mundo. Assim da
para mexer no desenho da fase e gerar de novo, sem editar o tile_map_data (base64) na mao.

Uso: python tools/fases/gerar.py <fase4|fase5|fase6|fase7|fase_final|todas>
Sem argumento so mostra o uso e a previa ascii (nao grava nada).
Grava scenes/<fase>.tscn (o Godot reimporta ao abrir; rode o --import nos testes).

Tiles (tileset de pedra 16x16, auto-tile em level.gd _retile_grass):
  bloco cheio = atlas (1, 3); escada solida que sobe para a direita = (0, 9), para a esquerda
  = (1, 9); laje fina (plataforma de pedra) = linha 8;
  degraus FINOS (linha 10, mao unica, BAIXO + PULO desce): (0, 10) sobe para a direita,
  (1, 10) sobe para a esquerda, (2, 10) patamar fino (laje de 4 px no topo da celula);
  piso com tapete (linha 11, bloco cheio na linha de topo do chao): (0, 11) ponta esquerda,
  (1, 11) meio, (2, 11) ponta direita, (3, 11) meio sem enfeite.
Camadas extras com outro tileset (Fase.camada, ex.: "TerrenoBrejo" com brejo_solida no comeco
da fase4): solidas, no z do Terreno; o auto-tile do level.gd emenda os vizinhos entre elas.
Decoracao da torre (decoracao.gd tipos 24..36): Fase.decor confere a caixa de cada peca (fora
dos tiles, peca de chao em piso reto, de teto pendurada num bloco, sem cobrir item, inimigo,
placa, tocha, vento nem f.sem_enfeite); conferir_desenho repete a conferencia na gravacao. O
espalhamento por regras fica em enfeites_torre.py (chame depois de tochas_auto).
Camadas: "Terreno" (chao, paredes, escadas solidas, patamares finos e tapete) e, para os lances
finos que se cruzam, "EscadasFundo" (atras do pato) e "EscadasFrente" (na frente dele), ambas
filhas do Level no grupo solid_tiles (level.gd poe o z_index; o pato num lance ignora os lances
da outra camada).
Origens dos objetos (ver os scripts): porta, placa, block, plataforma, plataforma_cai,
escalavel, perigo e vento no canto INFERIOR esquerdo; o resto no pe/centro (pato, caixa, flor,
chave, checkpoint...). A tocha de parede (decoracao tipo 16) fica no meio da placa de ferro.

Fim de fase (saida.gd / level.gd / parallax.gd): a saida e a placa com seta (sem portal); a
fase comeca com o pato entrando andando pela borda (entrada_andando); o Parallax recebe tema e
tema_seguinte (e 'transicao' quando a mudanca deve ficar so nas ultimas telas); o chao do fim
de pedra com pedra e o tapete da linha 11 ate a borda (Mapa.tapete com ponta_dir=False)."""
import base64
import math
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
FINO_SOBE_DIR = (0, 10)
FINO_SOBE_ESQ = (1, 10)
FINO_PATAMAR = (2, 10)
TAPETE_ESQ = (0, 11)
TAPETE_MEIO = (1, 11)
TAPETE_DIR = (2, 11)
TAPETE_LISO = (3, 11)

TOCHA = 16  # decoracao.gd: indice de "Tocha" no export_enum (TOCHA := 16)
Z_ESCADAS_FRENTE = -480  # level.gd Z_ESCADAS_FRENTE (o level tambem forca, isto e para o editor)
Z_ESCADAS_FUNDO = -790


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

    def lance(self, x, base, n, sobe):
        """Lance de n degraus FINOS (linha 10) com o pe no chao/patamar de superficie 'base'
        na coluna x: sobe = 1 vai para a direita (celulas (x+k, base-1-k)), sobe = -1 para a
        esquerda ((x-k, base-1-k)). A celula (x, base) tem de ser chao ou patamar (o degrau mais
        baixo fica 4 px acima dela). Termina na linha base - n, coluna x + (n-1)*sobe: o patamar
        de cima vai ao lado (coluna x + n*sobe, linha base - n). Devolve essa celula."""
        t = FINO_SOBE_DIR if sobe > 0 else FINO_SOBE_ESQ
        for k in range(n):
            self.cells[(x + k * sobe, base - 1 - k)] = t
        return (x + n * sobe, base - n)

    def patamar(self, x0, x1, linha):
        """Patamar FINO (laje de 4 px no topo da celula) nas colunas x0..x1 da linha."""
        for x in range(x0, x1 + 1):
            self.cells[(x, linha)] = FINO_PATAMAR

    def tapete(self, x0, x1, linha, ponta_esq=True, ponta_dir=True):
        """Piso com tapete embutido (linha 11 do tileset) na linha de topo do chao, colunas
        x0..x1 (o chao ja tem de estar la; o tapete troca os blocos de topo). As pontas emendam
        com piso comum; sem ponta (tapete saindo da sala, fim de fase) o meio vai ate x1."""
        for x in range(x0, x1 + 1):
            assert (x, linha) in self.cells, "tapete sem chao em (%d, %d)" % (x, linha)
            if x == x0 and ponta_esq:
                t = TAPETE_ESQ
            elif x == x1 and ponta_dir:
                t = TAPETE_DIR
            else:
                t = TAPETE_LISO if x % 5 == 3 else TAPETE_MEIO
            self.cells[(x, linha)] = t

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


def eh_fino(t):
    return t is not None and t[1] == 10


def topo_em(t, cel, x):
    """Topo (px) em que algo pisa na coluna de pixel x da celula 'cel' com o tile t, ou None.
    Bloco cheio, tapete, laje e patamar fino: a borda de cima; degraus (solidos e finos): os
    4 degraus de 4 px (topos 12, 8, 4, 0 dentro da celula)."""
    cx, cy = cel
    sub = int(x - cx * T) // 4  # 0..3
    if t in (SOBE_DIR, FINO_SOBE_DIR):
        return cy * T + 12 - 4 * sub
    if t in (SOBE_ESQ, FINO_SOBE_ESQ):
        return cy * T + 4 * sub
    return cy * T


# ---------------------------------------------------------------------- cena
CENAS = {
    "block": "block", "porta": "porta", "placa": "placa", "escalavel": "escalavel",
    "plataforma": "plataforma", "plataforma_cai": "plataforma_cai", "vento": "vento",
    "caixa": "caixa", "chave": "chave", "flor": "flor", "vida": "vida", "checkpoint": "checkpoint",
    "saida": "saida", "gaviaozinho": "gaviaozinho", "aguia": "aguia", "dica": "dica",
    "player": "player", "decoracao": "decoracao", "arena_chefe": "arena_chefe",
    "gaviao_chefe": "gaviao_chefe", "porta_trono": "porta_trono", "perigo": "perigo",
    "portao_topo": "portao_topo",
}
# grupo de cada tipo (no pai) e z_index do grupo
GRUPO = {
    "decoracao": "Decoracao", "block": "Mecanicas", "porta": "Mecanicas", "placa": "Mecanicas",
    "escalavel": "Mecanicas", "plataforma": "Mecanicas", "plataforma_cai": "Mecanicas",
    "vento": "Mecanicas", "arena_chefe": "Mecanicas", "porta_trono": "Mecanicas",
    "perigo": "Mecanicas", "portao_topo": "Mecanicas", "caixa": "Itens", "chave": "Itens",
    "flor": "Itens", "vida": "Itens",
    "checkpoint": "Itens", "saida": "Itens", "gaviaozinho": "Entidades", "aguia": "Entidades",
    "gaviao_chefe": "Entidades", "dica": "Dicas", "player": "Jogador",
}
Z = {"Decoracao": -850, "Mecanicas": -750, "Itens": -700, "Entidades": -600, "Dicas": -450,
     "Jogador": -500}
# objetos que ficam em pe no chao (conferir_apoio) e meia largura que a tocha evita na frente
EM_PE = ("flor", "vida", "checkpoint", "saida", "player", "chave", "caixa", "dica")
AFASTA_TOCHA = {"flor": 16, "vida": 16, "checkpoint": 20, "saida": 24, "chave": 16, "caixa": 20,
                "dica": 24, "placa": 24, "porta": 24, "porta_trono": 48, "portao_topo": 40,
                "decoracao": 20, "player": 16}


# Decoracao da torre (decoracao.gd tipos 24..36, tools/arte/revisao_34_torre_decor.py): caixa
# ocupada (x0, x1, y0, y1) em px relativa a origem e onde a peca fica presa. CHAO = origem no
# meio da base (a base assenta no piso); PAREDE = origem no meio da borda de cima (pendurada na
# parede do fundo, nao precisa de tile encostado); TETO = presa na borda de baixo de um tile.
ESTANTE, BARRIL, PILHA_BARRIS, ARMADURA, CORRENTES, TAPECARIA = 24, 25, 26, 27, 28, 29
CAIXOTES, RETRATO, JANELA_GRADE, TEIA, VELAS, CANDELABRO, ESCUDO = 30, 31, 32, 33, 34, 35, 36
DECOR_TORRE = {
    ESTANTE: ("chao", (-16, 16, -48, 0)), BARRIL: ("chao", (-8, 8, -18, 0)),
    PILHA_BARRIS: ("chao", (-20, 20, -32, 0)), ARMADURA: ("chao", (-12, 18, -46, 0)),
    CAIXOTES: ("chao", (-16, 16, -32, 0)), VELAS: ("chao", (-8, 8, -16, 0)),
    CANDELABRO: ("chao", (-9, 9, -40, 0)), TAPECARIA: ("parede", (-12, 12, 0, 56)),
    RETRATO: ("parede", (-12, 12, 0, 30)), JANELA_GRADE: ("parede", (-12, 12, 0, 32)),
    ESCUDO: ("parede", (-14, 14, 0, 28)), CORRENTES: ("teto", None), TEIA: ("teto", None),
}
# pecas que acendem (contam no limite de luzes por tela de luz.gd)
DECOR_LUZ = (VELAS, CANDELABRO, JANELA_GRADE)
# letras da previa ascii
DECOR_LETRA = {ESTANTE: "e", BARRIL: "b", PILHA_BARRIS: "b", ARMADURA: "a", CAIXOTES: "c",
               VELAS: "v", CANDELABRO: "v", RETRATO: "r", JANELA_GRADE: "j", ESCUDO: "s",
               TAPECARIA: "~", CORRENTES: "|", TEIA: "w"}


def caixa_decor(tipo, props):
    """Caixa (x0, x1, y0, y1) relativa a origem de uma decoracao da torre, ou None."""
    if tipo == CORRENTES:
        return (-12, 12, 0, 16 * max(3, props.get("tiles_h", 4)))
    if tipo == TEIA:
        return (-32, 0, 0, 32) if props.get("espelhado") else (0, 32, 0, 32)
    d = DECOR_TORRE.get(tipo)
    return d[1] if d else None


class Fase:
    def __init__(self, level_id, cols, rows, hora=3, andar=0, tema=0, tema_seguinte=0,
                 transicao=None, camera_offset_y=-50.0, tileset="pedra_solida",
                 entrada_andando=True, tema_anterior=0, anterior_ate=None):
        self.level_id = level_id
        self.mapa = Mapa(cols, rows)
        self.frente = Mapa(cols, rows)  # lances finos na frente do pato (EscadasFrente)
        self.fundo = Mapa(cols, rows)  # lances finos atras do pato (EscadasFundo)
        self.extras = []  # (nome, Mapa, tileset): outras camadas solidas (outro tileset)
        self.hora, self.andar = hora, andar
        self.tema, self.tema_seguinte, self.transicao = tema, tema_seguinte, transicao
        # parallax.gd tema_anterior / anterior_ate: a esquerda da fachada aparece o tema anterior
        self.tema_anterior, self.anterior_ate = tema_anterior, anterior_ate
        self.entrada_andando = entrada_andando
        self.camera_offset_y = camera_offset_y
        self.tileset = tileset
        self.objs = []  # (tipo, nome, pos, props)
        self._n = {}
        self.sem_enfeite = []  # retangulos (x0, y0, x1, y1) px onde a decoracao da torre nao vai

    def camada(self, nome, tileset):
        """Outra camada solida de blocos de 16 (grupo solid_tiles, z do Terreno) com outro
        tileset (ex.: brejo_solida no comeco da fase4); o auto-tile do level.gd emenda os
        vizinhos de todas as camadas. Devolve o Mapa dela."""
        m = Mapa(self.mapa.cols, self.mapa.rows)
        self.extras.append((nome, m, tileset))
        return m

    def add(self, tipo_obj, x, y, nome=None, **props):
        tipo = tipo_obj
        if nome is None:
            base = tipo.capitalize().replace("_", "")
            self._n[base] = self._n.get(base, 0) + 1
            nome = "%s%d" % (base, self._n[base])
        self.objs.append((tipo, nome, (x, y), props))
        return "%s/%s" % (GRUPO[tipo], nome)

    # --------------------------------------------------------- abertura e tochas
    def abertura(self, col, base, altura=3):
        """Tira 'altura' celulas da parede logo acima do chao 'base' (o pato entra/sai andando
        pela borda; a Moldura, fora da sala, continua segurando)."""
        self.mapa.vazio(col, base - altura, col, base - 1)

    def tocha(self, x, y):
        """Tocha de parede (decoracao tipo Tocha): (x, y) = meio da placa de ferro."""
        self._n["Tocha"] = self._n.get("Tocha", 0) + 1
        return self.add("decoracao", x, y, nome="Tocha%d" % self._n["Tocha"], tipo=TOCHA)

    def _tile(self, cel):
        """Tile em qualquer camada (Terreno primeiro)."""
        for m in [self.mapa, self.fundo, self.frente] + [e[1] for e in self.extras]:
            if cel in m.cells:
                return m.cells[cel]
        return None

    def _livre(self, x0, y0, x1, y1, ignora_degraus=False):
        """Retangulo de px [x0, x1) x [y0, y1) sem tile em nenhuma camada (com ignora_degraus,
        celulas de degrau, solido ou fino, nao contam: quem pisa num degrau fica dentro dela)."""
        for cy in range(int(y0 // T), int(math.ceil(y1 / T))):
            for cx in range(int(x0 // T), int(math.ceil(x1 / T))):
                t = self._tile((cx, cy))
                if t is not None and not (ignora_degraus and t[1] in (9, 10) and t != FINO_PATAMAR):
                    return False
        return True

    def tocha_ok(self, x, y, tochas=(), dist_min=0.0):
        """A tocha em (x, y) cabe na parede: o desenho (x-4..x+4, y-13..y+3) com 4 px de folga
        dos lados nao encosta em tile nenhum, nao fica atras de item/placa/porta e fica longe
        das outras tochas."""
        if not self._livre(x - 8, y - 15, x + 8, y + 5):
            return False
        for tipo, nome, (ox, oy), props in self.objs:
            meia = AFASTA_TOCHA.get(tipo)
            if meia is None:
                continue
            if tipo == "decoracao" and props.get("tipo") == TOCHA:
                continue
            cx = caixa_decor(props.get("tipo"), props) if tipo == "decoracao" else None
            if cx is not None:
                # decoracao da torre: so nao pode encostar no desenho da tocha (folga de 6 px)
                x0, x1, y0, y1 = cx
                if ox + x0 - 6 < x + 8 and x - 8 < ox + x1 + 6 and oy + y0 - 6 < y + 5 and y - 15 < oy + y1 + 6:
                    return False
                continue
            if tipo == "decoracao" and props.get("tipo") == 13:
                meia = 40  # trono
            perto_em_y = -24 <= oy - y <= 96 or tipo == "decoracao"  # estandarte pende do alto
            if abs(ox - x) < meia and perto_em_y:
                return False
        return all(math.hypot(tx - x, ty - y) >= dist_min for tx, ty in tochas)

    def superficies(self):
        """Celulas de piso (bloco cheio, tapete ou patamar fino com espaco livre em cima) em
        ordem de linha e coluna."""
        out = []
        for (x, y), t in self.mapa.cells.items():
            if t[1] in (8, 9) or (t[1] == 10 and t != FINO_PATAMAR):
                continue
            if 0 < x < self.mapa.cols - 1 and y > 0 and self._tile((x, y - 1)) is None:
                out.append((x, y))
        return sorted(out, key=lambda c: (c[1], c[0]))

    def tochas_auto(self, dist_min=150.0, altura=40, col_min=2, evita=()):
        """Espalha tochas de parede: sobre cada piso, 'altura' px acima dele (2 a 3 blocos), com
        pelo menos dist_min px entre elas (em media uma a cada ~10 colunas), longe das bordas
        da sala, dos itens e placas e dos retangulos 'evita' (x0, y0, x1, y1 em px)."""
        tochas = [(o[2][0], o[2][1]) for o in self.objs
                  if o[0] == "decoracao" and o[3].get("tipo") == TOCHA]
        for (cx, cy) in self.superficies():
            if cx < col_min or cx > self.mapa.cols - 1 - col_min:
                continue
            x, y = cx * T + 8, cy * T - altura
            if y - 16 < 0:
                continue
            if any(a <= x < c and b <= y < d for a, b, c, d in evita):
                continue
            if not self._livre(cx * T, y, cx * T + T, cy * T):
                continue  # o espaco entre o piso e a tocha tem de ser aberto
            if self.tocha_ok(x, y, tochas, dist_min):
                self.tocha(x, y)
                tochas.append((x, y))
        return len(tochas)

    # ------------------------------------------------------------------ cena
    def tscn(self):
        W, H = self.mapa.cols * T, self.mapa.rows * T
        tipos = sorted({o[0] for o in self.objs} | {"block"})
        ext = []
        ids = {}
        def add_ext(kind, path, key):
            ids[key] = "%d_%s" % (len(ext) + 1, key)
            ext.append('[ext_resource type="%s" path="%s" id="%s"]' % (kind, path, ids[key]))
        add_ext("Script", "res://scripts/nucleo/level.gd", "level")
        add_ext("Script", "res://scripts/cenario/parallax.gd", "parallax")
        add_ext("TileSet", "res://assets/tilesets/%s.tres" % self.tileset, "tileset")
        for ts in sorted({e[2] for e in self.extras}):
            add_ext("TileSet", "res://assets/tilesets/%s.tres" % ts, "ts_" + ts)
        add_ext("Script", "res://scripts/nucleo/camera.gd", "camera")
        for t in tipos:
            add_ext("PackedScene", "res://scenes/%s.tscn" % CENAS[t], t)
        out = ["[gd_scene format=4]", ""] + ext + [""]
        lvl = ['[node name="Level" type="Node2D"]', 'script = ExtResource("%s")' % ids["level"],
               'level_id = "%s"' % self.level_id, "room_size = Vector2i(%d, %d)" % (W, H)]
        if self.camera_offset_y != -50.0:
            lvl.append("camera_offset_y = %s" % gd(float(self.camera_offset_y)))
        if self.entrada_andando:
            lvl.append("entrada_andando = true")
        out += lvl + [""]
        par = ['[node name="Parallax" type="Node2D" parent="."]', "z_index = -990",
               'script = ExtResource("%s")' % ids["parallax"], "cenario = 1",
               "hora = %d" % self.hora, "andar = %d" % self.andar]
        if self.tema:
            par.append("tema = %d" % self.tema)
        if self.tema_seguinte:
            par.append("tema_seguinte = %d" % self.tema_seguinte)
        if self.transicao is not None:
            par.append("transicao = %s" % gd(float(self.transicao)))
        if self.tema_anterior and self.anterior_ate is not None:
            par.append("tema_anterior = %d" % self.tema_anterior)
            par.append("anterior_ate = %s" % gd(float(self.anterior_ate)))
        out += par + [""]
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
        for nome, m, ts in self.extras:
            out += ['[node name="%s" type="TileMapLayer" parent="." groups=["solid_tiles"]]' % nome,
                    "z_index = -800", 'tile_map_data = PackedByteArray("%s")' % m.dados(),
                    'tile_set = ExtResource("%s")' % ids["ts_" + ts], ""]
        for nome, m, z in self._camadas():
            out += ['[node name="%s" type="TileMapLayer" parent="." groups=["solid_tiles"]]' % nome,
                    "z_index = %d" % z, 'tile_map_data = PackedByteArray("%s")' % m.dados(),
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

    def _camadas(self):
        """Camadas de lances finos que tem alguma celula: (nome, mapa, z_index)."""
        return [(nome, m, z) for nome, m, z in [("EscadasFundo", self.fundo, Z_ESCADAS_FUNDO),
                                                ("EscadasFrente", self.frente, Z_ESCADAS_FRENTE)]
                if m.cells]

    def nos_emitidos(self):
        """Caminhos (relativos ao Level) de todos os nos que tscn() escreve."""
        nos = {"", "Parallax", "Moldura", "Moldura/ParedeEsq", "Moldura/ParedeDir", "Moldura/Teto",
               "Terreno", "Camera"}
        nos |= {nome for nome, m, z in self._camadas()}
        nos |= {nome for nome, m, ts in self.extras}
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

    def _apoio(self, x, y):
        """Ha algo para pisar exatamente na altura y sob o ponto x? (tile de qualquer camada,
        degrau, patamar fino ou pedra que cai)."""
        for dx in (-1, 0):  # a base do caule/pe fica no pixel logo a esquerda da origem
            px_ = x + dx
            cel = (int(px_ // T), int(y // T))
            for c in (cel, (cel[0], cel[1] - 1)):
                t = self._tile(c)
                if t is not None and t[1] != 8 and topo_em(t, c, px_) == y:
                    return True
        for tipo, nome, (ox, oy), props in self.objs:
            if tipo == "plataforma_cai" and oy - T == y and ox <= x < ox + T * props.get("tiles_w", 2):
                return True
        return False

    # ------------------------------------------------------- decoracao da torre
    # caixa aproximada (x0, x1, y0, y1) dos objetos que a decoracao nao pode cobrir
    _CAIXA_OBJ = {"flor": (-8, 8, -16, 0), "vida": (-8, 8, -16, 0), "chave": (-8, 8, -16, 0),
                  "dica": (-12, 12, -24, 0), "saida": (-16, 16, -32, 0), "caixa": (-8, 8, -16, 0),
                  "gaviaozinho": (-14, 14, -16, 14), "aguia": (-16, 16, -16, 16),
                  "player": (-8, 8, -16, 0), "porta": (0, 16, -48, 0), "placa": (0, 32, -8, 0)}

    def _caixas_ocupadas(self, sem=None):
        """Retangulos (x0, y0, x1, y1) de objetos, ventos (com 'vento': True) e decoracoes da
        torre/tochas ja postas, menos o objeto 'sem'."""
        out = []
        for o in self.objs:
            if o is sem:
                continue
            tipo, nome, (ox, oy), props = o
            if tipo == "vento":
                w, h = props.get("tiles_w", 4), props.get("tiles_h", 4)
                out.append(("vento", (ox, oy - 16 * h, ox + 16 * w, oy)))
            elif tipo == "decoracao":
                if props.get("tipo") == TOCHA:
                    out.append(("decor", (ox - 8, oy - 15, ox + 8, oy + 5)))
                else:
                    cx = caixa_decor(props.get("tipo"), props)
                    if cx is not None:
                        out.append(("decor", (ox + cx[0], oy + cx[2], ox + cx[1], oy + cx[3])))
            elif tipo in ("plataforma_cai", "plataforma"):
                w = 16 * props.get("tiles_w", 2 if tipo == "plataforma_cai" else 3)
                dx, dy = props.get("deslocamento", (0, 0)) if tipo == "plataforma" else (0, 0)
                out.append(("obj", (ox + min(0, dx), oy - 16 + min(0, dy), ox + w + max(0, dx),
                                    oy + max(0, dy))))
            elif tipo in self._CAIXA_OBJ:
                a, b, c, d = self._CAIXA_OBJ[tipo]
                if tipo == "gaviaozinho":  # a faixa inteira da patrulha (start_x +- alcance)
                    al = props.get("alcance", 64.0)
                    a, b = a - al, b + al
                out.append(("obj", (ox + a, oy + c, ox + b, oy + d)))
        return out

    def _bloco_cheio(self, cel):
        """Bloco cheio (ou tapete) do Terreno ou de uma camada extra na celula."""
        for m in [self.mapa] + [e[1] for e in self.extras]:
            t = m.cells.get(cel)
            if t is not None:
                return t[1] not in (8, 9, 10)
        return False

    def _piso_reto(self, x0, x1, y):
        """Todo o trecho [x0, x1) tem piso reto (bloco, tapete, laje ou patamar fino, nada de
        lance) com o topo em y."""
        if y % T:
            return False
        for xx in range(int(x0), int(x1), 4):
            t = self._tile((xx // T, y // T))
            if t is None or t[1] in (9, 10) and t != FINO_PATAMAR:
                return False
        t = self._tile(((int(x1) - 1) // T, y // T))
        return t is not None and not (t[1] in (9, 10) and t != FINO_PATAMAR)

    def decor_erro(self, x, y, tipo, props, sem=None):
        """Motivo para a decoracao da torre nao caber em (x, y), ou None: a caixa fica fora dos
        tiles (degraus inclusive), a peca de chao assenta em piso reto, a de teto pende de um
        tile, e nada cobre item, placa, inimigo, outra decoracao ou tocha (nem vento, nas de
        parede e teto)."""
        espaco, _ = DECOR_TORRE[tipo]
        x0, x1, y0, y1 = caixa_decor(tipo, props)
        if not self._livre(x + x0, y + y0, x + x1, y + y1):
            return "encosta num tile"
        if espaco == "chao" and not self._piso_reto(x + x0 + 1, x + x1 - 1, y):
            return "sem piso reto embaixo"
        if espaco == "chao" and not self._livre(x + x0 - 3, y + y0 - 6, x + x1 + 3, y):
            return "colada num degrau ou parede"  # nada enfiado embaixo de lance
        if espaco == "teto":
            # pende da borda de baixo de um bloco cheio (degrau e patamar fino nao seguram); a
            # teia tambem encosta numa parede de bloco cheio do lado
            ax = x + 4 if tipo == TEIA and not props.get("espelhado") else x - 4
            if y % T or not self._bloco_cheio((int(ax // T), y // T - 1)):
                return "nao pende de um bloco"
            if tipo == TEIA:
                wx = x - 4 if not props.get("espelhado") else x + 4
                if not self._bloco_cheio((int(wx // T), y // T)):
                    return "nao encosta numa parede"
        for a, b, c, d in self.sem_enfeite:
            if x + x0 < c and a < x + x1 and y + y0 < d and b < y + y1:
                return "numa area sem enfeite"
        r = (x + x0 - 2, y + y0 - 2, x + x1 + 2, y + y1 + 2)
        for kind, (a, b, c, d) in self._caixas_ocupadas(sem):
            if kind == "vento" and espaco == "chao":
                continue
            if r[0] < c and a < r[2] and r[1] < d and b < r[3]:
                return "cobre %s" % kind
        return None

    def decor(self, x, y, tipo, obrigatorio=True, **props):
        """Poe a decoracao da torre se ela couber (decor_erro); com obrigatorio, para o gerador
        com o motivo. Devolve True se pos."""
        erro = self.decor_erro(x, y, tipo, props)
        if erro:
            if obrigatorio:
                sys.exit("ERRO em %s: decoracao tipo %d em (%s, %s) %s" % (self.level_id, tipo, x, y, erro))
            return False
        self.add("decoracao", x, y, tipo=tipo, **props)
        return True

    def conferir_desenho(self):
        """Erros de desenho: item/pato/placa flutuando ou enterrado, chao do Terreno em cima de
        um lance fino, tochas encostando em tile, decoracao da torre fora do lugar."""
        erros = []
        for o in self.objs:
            tipo, nome, (x, y), props = o
            if tipo == "decoracao" and props.get("tipo") in DECOR_TORRE:
                e = self.decor_erro(x, y, props["tipo"], props, sem=o)
                if e:
                    erros.append("decoracao %s em (%s, %s) %s" % (nome, x, y, e))
        for nome, m, ts in self.extras:
            for c in m.cells:
                if c in self.mapa.cells:
                    erros.append("camada %s em %s por cima de um tile do Terreno" % (nome, c))
        for tipo, nome, (x, y), props in self.objs:
            if tipo in EM_PE and not self._apoio(x, y):
                erros.append("%s %s em (%s, %s) nao esta em cima de chao/degrau" % (tipo, nome, x, y))
            if tipo in EM_PE and not self._livre(x - 4, y - 12, x + 4, y, ignora_degraus=True):
                erros.append("%s %s em (%s, %s) esta dentro de um tile" % (tipo, nome, x, y))
            if tipo == "decoracao" and props.get("tipo") == TOCHA and not self._livre(x - 4, y - 13, x + 4, y + 3):
                erros.append("tocha %s em (%s, %s) encosta num tile" % (nome, x, y))
        for cam in (self.fundo, self.frente):
            for c in cam.cells:
                if c in self.mapa.cells:
                    erros.append("lance fino em %s por cima de um tile do Terreno" % (c,))
        erros += self.conferir_gavioezinhos()
        return erros

    # mascara do gaviaozinho (gaviaozinho.gd): +-8 px em x em volta do corpo
    GAVIAOZINHO_MASK = 8

    def conferir_gavioezinhos(self):
        """Gaviaozinho nunca entre plataformas na diagonal: na faixa start_x +- alcance, com a
        mascara de +-8 px incluida, nao pode haver degrau (solido ou fino) da altura do corpo
        ate o chao. Se ha chao 20 px abaixo da origem (patrulha baixa, altura_voo), o piso tem
        de ser reto em toda a faixa (amostras a cada 4 px, degrau fino conta como lance)."""
        erros = []
        for tipo, nome, (x, y), props in self.objs:
            if tipo != "gaviaozinho":
                continue
            al = props.get("alcance", 64.0)
            x0, x1 = x - al - self.GAVIAOZINHO_MASK, x + al + self.GAVIAOZINHO_MASK
            if props.get("altura_voo", 20.0) > 0:
                # como o _assenta: procura o chao ate 112 px abaixo; se o piso e reto na faixa
                # toda, ele desce para 20 px acima dele, e a faixa e conferida ali
                for yy in range(int(y), int(y) + 113):
                    if yy % T == 0 and self._tile((int(x // T), yy // T)) is not None:
                        if self._piso_reto(x0, x1, yy):
                            y = yy - 20
                        break
            chao = y + 20
            for xx in list(range(int(x0), int(x1), 4)) + [int(x1) - 1]:  # corpo em [x0, x1)
                for cy in range(int((y - 16) // T), int(chao // T) + 1):
                    t = self._tile((int(xx // T), cy))
                    if t is not None and (t in (SOBE_DIR, SOBE_ESQ) or t[1] in (9, 10) and t != FINO_PATAMAR):
                        erros.append("gaviaozinho %s em (%s, %s) alc %s: degrau %s na faixa %d..%d"
                                     % (nome, x, y, al, (int(xx // T), cy), x0, x1))
                        break
                else:
                    continue
                break
            if self._tile((int(x // T), int(chao // T))) is not None and chao % T == 0 \
                    and not self._piso_reto(x0, x1, chao):
                erros.append("gaviaozinho %s em (%s, %s) alc %s: piso nao e reto em %d..%d"
                             % (nome, x, y, al, x0, x1))
        return erros

    def gravar(self):
        erros = self.conferir_caminhos() + self.conferir_desenho()
        if erros:
            sys.exit("ERRO em %s, nada gravado:\n  %s" % (self.level_id, "\n  ".join(erros)))
        path = os.path.join(SCENES, self.level_id + ".tscn")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(self.tscn())
        print("gravado", path)

    def ascii(self):
        """Previa do mapa (tiles e letras dos objetos), para conferir no terminal.
        # bloco, / \\ degraus (solidos no Terreno, finos nas camadas; X = dois lances que se
        cruzam), - laje ou patamar fino, T tapete, % camada extra (outro tileset), t tocha.
        Decoracao da torre: e estante, b barril/pilha, a armadura, c caixotes, v velas/candelabro,
        r retrato, j janela, s escudo, ~ tapecaria, | correntes, w teia (chao na linha de cima
        do piso; parede e teto na linha onde a peca fica presa)."""
        let = {"flor": "f", "chave": "k", "porta": "D", "caixa": "x", "gaviaozinho": "g", "aguia": "A",
               "checkpoint": "C", "saida": "S", "player": "P", "vida": "v", "placa": "_",
               "plataforma": "=", "plataforma_cai": "~", "escalavel": "|", "dica": "i",
               "gaviao_chefe": "G", "porta_trono": "O", "portao_topo": "H", "vento": "w"}
        g = [[" "] * self.mapa.cols for _ in range(self.mapa.rows)]
        for (x, y), t in self.mapa.cells.items():
            g[y][x] = ("/" if t == SOBE_DIR else "\\" if t == SOBE_ESQ else "-" if t[1] in (8, 10)
                       else "T" if t[1] == 11 else "#")
        for nome, m, ts in self.extras:
            for (x, y), t in m.cells.items():
                g[y][x] = "%"
        for cam in (self.fundo, self.frente):
            for (x, y), t in cam.cells.items():
                ch = "/" if t == FINO_SOBE_DIR else "\\" if t == FINO_SOBE_ESQ else "-"
                g[y][x] = "X" if g[y][x] in "/\\" and g[y][x] != ch else ch
        for tipo, nome, (x, y), props in self.objs:
            if tipo == "vento":
                w, h = props.get("tiles_w", 4), props.get("tiles_h", 4)
                for yy in range(int(y // T) - h, int(y // T)):
                    for xx in range(int(x // T), int(x // T) + w):
                        if 0 <= yy < self.mapa.rows and 0 <= xx < self.mapa.cols and g[yy][xx] == " ":
                            g[yy][xx] = "^" if props.get("direcao") == 2 else ":"
        for tipo, nome, (x, y), props in self.objs:
            if tipo == "decoracao" and props.get("tipo") == TOCHA:
                ch, gy = "t", int(y // T)
            elif tipo == "decoracao" and props.get("tipo") in DECOR_LETRA:
                # chao: na linha de cima do piso; parede/teto: na linha do ponto de fixacao
                ch = DECOR_LETRA[props["tipo"]]
                gy = int((y - 1) // T) if DECOR_TORRE[props["tipo"]][0] == "chao" else int(y // T)
                if props["tipo"] == TEIA:
                    x = x + (-8 if props.get("espelhado") else 8)
            elif tipo == "plataforma_cai":
                for i in range(props.get("tiles_w", 2)):
                    xx, yy = int(x // T) + i, int(y // T) - 1
                    if 0 <= yy < self.mapa.rows and 0 <= xx < self.mapa.cols:
                        g[yy][xx] = "~"
                continue
            elif tipo in let:
                ch, gy = let[tipo], int((y - 1) // T)
            else:
                continue
            gx = int(x // T)
            if 0 <= gy < self.mapa.rows and 0 <= gx < self.mapa.cols:
                g[gy][gx] = ch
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
    erros = [e for f in fases for e in f.conferir_caminhos() + f.conferir_desenho()]
    if erros:
        sys.exit("ERRO, nada gravado:\n  " + "\n  ".join(erros))
    for f in fases:
        print(f.ascii())
        f.gravar()
