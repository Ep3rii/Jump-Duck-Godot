"""Uma fase em montagem: as camadas de tiles, os objetos e as consultas de geometria que as
conferencias, as tochas e os enfeites usam. Gravar, conferir e desenhar a previa ficam nos
outros modulos de gerar_partes (cada um recebe a fase)."""
import itertools
import math

from gerar_partes.catalogo_objetos import GRUPO, TOCHA, Z_ESCADAS_FRENTE, Z_ESCADAS_FUNDO
from gerar_partes.mapa import Mapa
from gerar_partes.tiles import FINO_PATAMAR, T, topo_em


class Fase:
    def __init__(self, level_id, cols, rows, hora=3, andar=0, tema=0, tema_seguinte=0,
                 transicao=None, camera_offset_y=-50.0, tileset="pedra_solida",
                 entrada_andando=True, tema_anterior=0, anterior_ate=None, cenario=1):
        self.level_id = level_id
        self.mapa = Mapa(cols, rows)
        self.frente = Mapa(cols, rows)  # lances finos na frente do pato (EscadasFrente)
        self.fundo = Mapa(cols, rows)  # lances finos atras do pato (EscadasFundo)
        self.extras = []  # (nome, Mapa, tileset): outras camadas solidas (outro tileset)
        # parallax.gd cenario: 1 = torre por dentro (padrao das fases da torre), 0 = ceu aberto
        self.hora, self.andar, self.cenario = hora, andar, cenario
        self.tema, self.tema_seguinte, self.transicao = tema, tema_seguinte, transicao
        # parallax.gd tema_anterior / anterior_ate: a esquerda da fachada aparece o tema anterior
        self.tema_anterior, self.anterior_ate = tema_anterior, anterior_ate
        self.entrada_andando = entrada_andando
        self.camera_offset_y = camera_offset_y
        self.tileset = tileset
        self.objs = []  # (tipo, nome, pos, props)
        self.contador_nomes = {}  # base do nome -> ultimo numero usado (Flor1, Flor2...)
        self.sem_enfeite = []  # retangulos (x0, y0, x1, y1) px onde a decoracao da torre nao vai
        self.poligonos = []  # (nome, z, cor "r, g, b, a", [(x, y), ...]): Polygon2D lisos

    def camada(self, nome, tileset):
        """Outra camada solida de blocos de 16 (grupo solid_tiles, z do Terreno) com outro
        tileset (ex.: brejo_solida no comeco da fase4); o auto-tile do level.gd emenda os
        vizinhos de todas as camadas. Devolve o Mapa dela."""
        m = Mapa(self.mapa.cols, self.mapa.rows)
        self.extras.append((nome, m, tileset))
        return m

    def proximo_numero(self, base):
        """Conta mais um objeto com o nome 'base' e devolve o numero dele."""
        self.contador_nomes[base] = self.contador_nomes.get(base, 0) + 1
        return self.contador_nomes[base]

    def add(self, tipo_obj, x, y, nome=None, **props):
        tipo = tipo_obj
        if nome is None:
            base = tipo.capitalize().replace("_", "")
            nome = "%s%d" % (base, self.proximo_numero(base))
        self.objs.append((tipo, nome, (x, y), props))
        return "%s/%s" % (GRUPO[tipo], nome)

    def abertura(self, col, base, altura=3):
        """Tira 'altura' celulas da parede logo acima do chao 'base' (o pato entra/sai andando
        pela borda; a Moldura, fora da sala, continua segurando)."""
        self.mapa.vazio(col, base - altura, col, base - 1)

    def tocha(self, x, y):
        """Tocha de parede (decoracao tipo Tocha): (x, y) = meio da placa de ferro."""
        return self.add("decoracao", x, y, nome="Tocha%d" % self.proximo_numero("Tocha"), tipo=TOCHA)

    def camadas_finas(self):
        """Camadas de lances finos que tem alguma celula: (nome, mapa, z_index)."""
        return [(nome, m, z) for nome, m, z in [("EscadasFundo", self.fundo, Z_ESCADAS_FUNDO),
                                                ("EscadasFrente", self.frente, Z_ESCADAS_FRENTE)]
                if m.cells]

    # ------------------------------------------------------------ consultas de geometria
    def tile(self, cel):
        """Tile em qualquer camada (Terreno primeiro)."""
        for m in [self.mapa, self.fundo, self.frente] + [e[1] for e in self.extras]:
            if cel in m.cells:
                return m.cells[cel]
        return None

    def livre(self, x0, y0, x1, y1, ignora_degraus=False):
        """Retangulo de px [x0, x1) x [y0, y1) sem tile em nenhuma camada (com ignora_degraus,
        celulas de degrau, solido ou fino, nao contam: quem pisa num degrau fica dentro dela)."""
        linhas = range(int(y0 // T), int(math.ceil(y1 / T)))
        colunas = range(int(x0 // T), int(math.ceil(x1 / T)))
        for cy, cx in itertools.product(linhas, colunas):
            t = self.tile((cx, cy))
            if t is not None and not (ignora_degraus and t[1] in (9, 10) and t != FINO_PATAMAR):
                return False
        return True

    def superficies(self):
        """Celulas de piso (bloco cheio, tapete ou patamar fino com espaco livre em cima) em
        ordem de linha e coluna."""
        out = []
        for (x, y), t in self.mapa.cells.items():
            if t[1] in (8, 9) or (t[1] == 10 and t != FINO_PATAMAR):
                continue
            if 0 < x < self.mapa.cols - 1 and y > 0 and self.tile((x, y - 1)) is None:
                out.append((x, y))
        return sorted(out, key=lambda c: (c[1], c[0]))

    def apoio(self, x, y):
        """Ha algo para pisar exatamente na altura y sob o ponto x? (tile de qualquer camada,
        degrau, patamar fino ou pedra que cai)."""
        # a base do caule/pe fica no pixel logo a esquerda da origem
        for dx, sobe in itertools.product((-1, 0), (0, 1)):
            px_ = x + dx
            c = (int(px_ // T), int(y // T) - sobe)
            t = self.tile(c)
            if t is not None and t[1] != 8 and topo_em(t, c, px_) == y:
                return True
        for tipo, nome, (ox, oy), props in self.objs:
            if tipo == "plataforma_cai" and oy - T == y and ox <= x < ox + T * props.get("tiles_w", 2):
                return True
        return False

    def bloco_cheio(self, cel):
        """Bloco cheio (ou tapete) do Terreno ou de uma camada extra na celula."""
        for m in [self.mapa] + [e[1] for e in self.extras]:
            t = m.cells.get(cel)
            if t is not None:
                return t[1] not in (8, 9, 10)
        return False

    def piso_reto(self, x0, x1, y):
        """Todo o trecho [x0, x1) tem piso reto (bloco, tapete, laje ou patamar fino, nada de
        lance) com o topo em y."""
        if y % T:
            return False
        for xx in range(int(x0), int(x1), 4):
            t = self.tile((xx // T, y // T))
            if t is None or t[1] in (9, 10) and t != FINO_PATAMAR:
                return False
        t = self.tile(((int(x1) - 1) // T, y // T))
        return t is not None and not (t[1] in (9, 10) and t != FINO_PATAMAR)
