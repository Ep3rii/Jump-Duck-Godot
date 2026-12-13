"""Mundo de colisao montado a partir da cena (.tscn): celulas solidas, escadas (4 degraus de
4 px, igual a solids.gd), agua, troncos boiando, raizes de mangue, plataformas, cipos e a
moldura (as bordas da sala seguram o pato)."""
import os
import re
from itertools import product

import cena_util as cu

T = 16
TRONCO_TOPO, TRONCO_ALT = -6.0, 9.0
EXT_SIMPLES = r'\[ext_resource type="[^"]+" path="([^"]+)" id="([^"]+)"\]'
EXT_COM_UID = r'\[ext_resource type="[^"]+"(?: uid="[^"]*")? path="([^"]+)" id="([^"]+)"\]'
CAMADA_SOLIDA = r'\[node name="([^"]+)" type="TileMapLayer"[^\n]*groups=\["solid_tiles"\]'
FILHO_DA_AGUA = r'\[node name="([^"]+)"[^\n]*parent="Agua"'
INSTANCIA = r'\[node name="([^"]+)"[^\n]*instance=ExtResource\("([^"]+)"\)\]'


def _rampas_do_tileset(path):
    """{(ax, ay): rampa} das celulas com custom data 'rampa' != 0 no .tres."""
    arq = os.path.join(cu.ROOT, path.replace("res://", ""))
    if not os.path.exists(arq):
        return {}
    s = open(arq, encoding="utf-8").read()
    idx = None
    for m in re.finditer(r'custom_data_layer_(\d+)/name = "([^"]+)"', s):
        if m.group(2) == "rampa":
            idx = m.group(1)
    if idx is None:
        return {}
    out = {}
    for m in re.finditer(r'^(\d+):(\d+)/0/custom_data_%s = (-?\d+)' % idx, s, re.M):
        v = int(m.group(3))
        if v:
            out[(int(m.group(1)), int(m.group(2)))] = v
    return out


def _ext_resources(s):
    """{id: caminho} dos ext_resource (com e sem uid)."""
    ext = {i: p for p, i in re.findall(EXT_SIMPLES, s)}
    com_uid = {}
    for mm in re.finditer(EXT_COM_UID, s):
        com_uid[mm.group(2)] = mm.group(1)
    ext.update(com_uid)
    return ext


def _rampas_da_camada(s, nome, ext):
    ts = cu.prop(s, nome, "tile_set")
    if not ts:
        return {}
    rid = re.search(r'ExtResource\("([^"]+)"\)', ts).group(1)
    return _rampas_do_tileset(ext.get(rid, ""))


def _agua_do_no(s, nome):
    """(x0, y_superficie, x1, y_fundo) do no filho de Agua."""
    x, y = cu.vec(cu.prop(s, nome, "position"))
    tw = int(cu.prop(s, nome, "tiles_w") or 4)
    th = int(cu.prop(s, nome, "tiles_h") or 3)
    return (x, y - th * T, x + tw * T, y)


def _cruza(r, x, y, w, h):
    """Intersecao estrita do retangulo r = (x, y, w, h) com a mascara."""
    sx, sy, sw, sh = r
    return x < sx + sw and sx < x + w and y < sy + sh and sy < y + h


def _bate_degraus(rampa, ox, oy, x, y, w, h):
    """Os 4 degraus de 4 px da escada na celula de canto (ox, oy)."""
    for k in range(4):
        col = k if rampa > 0 else 3 - k
        alto = 4.0 * (k + 1)
        sx, sy = ox + col * 4.0, oy + 16.0 - alto
        if x < sx + 4 and sx < x + w and y < sy + alto and sy < y + h:
            return True
    return False


class Mundo:
    def __init__(self, largura, altura):
        self.w = largura
        self.h = altura
        self.cheio = set()      # celulas solidas inteiras
        self.rampa = {}         # celula -> 1 / -1 (escada de 4 degraus)
        self.rects = []         # solidos extras (x, y, w, h)
        self.aguas = []         # (x0, y_sup, x1, y_fundo)
        self.mergulho = []      # rects que o pato passa por baixo mergulhando (raizes)
        self.cipos = []         # (x, y_topo, y_pe)
        self.start = None
        self.saida = None

    # ------------------------------------------------------------------ leitura
    @classmethod
    def da_cena(cls, fase, texto=None):
        s = texto if texto is not None else cu.ler(fase)
        w, h = cu.vec(cu.prop(s, "Level", "room_size"))
        m = cls(w, h)
        ext = _ext_resources(s)
        for nome in re.findall(CAMADA_SOLIDA, s):
            m._le_camada_solida(s, nome, ext)
        for nome in re.findall(FILHO_DA_AGUA, s):
            m.aguas.append(_agua_do_no(s, nome))
        for mm in re.finditer(INSTANCIA, s):
            m._le_instancia(s, mm.group(1), ext.get(mm.group(2), ""))
        return m

    def _le_camada_solida(self, s, nome, ext):
        _, _, cells = cu.celulas(s, nome)
        rampas = _rampas_da_camada(s, nome, ext)
        for q, (_src, ax, ay, _alt) in cells.items():
            r = rampas.get((ax, ay), 0)
            if r:
                self.rampa[q] = r
            else:
                self.cheio.add(q)

    def _le_instancia(self, s, nome, cena):
        p = cu.prop(s, nome, "position")
        if p is None:
            return
        x, y = cu.vec(p)
        if cena.endswith("tronco_boiando.tscn"):
            tw = int(cu.prop(s, nome, "tiles_w") or 3)
            self.rects.append((x, y + TRONCO_TOPO, 16.0 * tw, TRONCO_ALT))
        elif cena.endswith("raizes_mangue.tscn"):
            alt = int(cu.prop(s, nome, "altura_tiles") or 19)
            fundo = float(cu.prop(s, nome, "fundo_px") or 48)
            r = (x, y - 16.0 * alt, 32.0, 16.0 * alt + fundo)
            self.rects.append(r)
            self.mergulho.append(r)
        elif cena.endswith("plataforma.tscn"):
            self._le_plataforma(s, nome, x, y)
        elif cena.endswith("escalavel.tscn"):
            th = int(cu.prop(s, nome, "tiles_h") or 3)
            self.cipos.append((x, y - 16.0 * th, y))
        elif cena.endswith("player.tscn"):
            self.start = (x, y)
        elif cena.endswith("saida.tscn"):
            self.saida = (x, y)

    def _le_plataforma(self, s, nome, x, y):
        """Plataforma que anda: solida nas duas pontas do trajeto."""
        tw = int(cu.prop(s, nome, "tiles_w") or 3)
        d = cu.prop(s, nome, "deslocamento")
        dx, dy = cu.vec(d) if d else (96.0, 0.0)
        self.rects.append((x, y - 16.0, 16.0 * tw, 16.0))
        self.rects.append((x + dx, y + dy - 16.0, 16.0 * tw, 16.0))

    # ------------------------------------------------------------------ colisao
    def bate(self, x, y, w, h, sem=None):
        if x < 0 or x + w > self.w or y < 0:
            return True
        c0, c1 = int(x // T), int((x + w - 0.001) // T)
        r0, r1 = int(y // T), int((y + h - 0.001) // T)
        for cx, cy in product(range(c0, c1 + 1), range(r0, r1 + 1)):
            if self._bate_celula((cx, cy), x, y, w, h):
                return True
        for r in self.rects:
            if (sem is None or r not in sem) and _cruza(r, x, y, w, h):
                return True
        return False

    def _bate_celula(self, q, x, y, w, h):
        cx, cy = q
        if q in self.cheio:
            # intersecao estrita: as bordas da mascara caem dentro do intervalo
            return x < cx * T + T and cx * T < x + w and y < cy * T + T and cy * T < y + h
        if q in self.rampa:
            return _bate_degraus(self.rampa[q], cx * T, cy * T, x, y, w, h)
        return False

    def escada_perto(self, px, py):
        return (int(px // T), int(py // T)) in self.rampa

    def agua_em(self, px, py):
        """Agua no 'pe' do pato (player.gd _water_here: o ponto 3 px acima do pe)."""
        py -= 3.0
        for a in self.aguas:
            if a[0] <= px < a[2] and a[1] <= py < a[3]:
                return a
        return None
