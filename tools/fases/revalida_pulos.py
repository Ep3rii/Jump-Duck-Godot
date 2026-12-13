"""Revalida os pulos obrigatorios das fases feitas a mao (fazenda e brejo) com a fisica do pato
(porte de scripts/jogador/player.gd em tools/fases/alcance_pulo.py, mais agua, escadas e cipos).

Monta o mundo a partir da cena (.tscn): celulas das camadas "solid_tiles" (escadas = 4 degraus
de 4 px, igual a solids.gd), agua (nos filhos de Agua), troncos boiando, raizes de mangue,
plataformas (as duas pontas do trajeto) e a moldura (paredes nas bordas da sala).
Depois faz uma busca: a partir do chao onde o pato comeca, anda para os dois lados ate parar
(parede ou beirada) e, de pontos desse trecho, simula pulos (simples, duplo com o 2o pulo em
cada quadro, pulo reto e depois de lado, sair andando da beirada e pular no ar). Cada pouso e um
novo trecho. Pousos com queda que machuca (player/andar_pular_pato.gd FALL_DAMAGE_HEIGHT) ficam marcados.
Ligacoes que a fisica nao cobre (cipo, caixa, plataforma que anda) entram como LIGACOES manuais
(cada uma conferida com uma simulacao propria em quem chama).

Uso:  python tools/fases/revalida_pulos.py <fase> [--mapa]
      (como modulo: import revalida_pulos as rp; m = rp.Mundo.da_cena("tutorial"); ...)
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alcance_pulo as ap  # noqa: E402
import cena_util as cu  # noqa: E402

T = 16
SPD = ap.SPD_PULO
GRAV = ap.GRAVIDADE
MAX_FALL = ap.MAX_FALL
QUEDA_DANO = ap.QUEDA_DANO
SWIM_SPEED = 1.5
FLOAT_DEPTH = 6.0
DEGRAU_MAX = 4
TRONCO_TOPO, TRONCO_ALT = -6.0, 9.0


def _rnd(v):
    return float(int(v + 0.5)) if v >= 0 else -float(int(-v + 0.5))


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
        ext = {i: p for p, i in re.findall(r'\[ext_resource type="[^"]+" path="([^"]+)" id="([^"]+)"\]', s)}
        ext2 = {}
        for mm in re.finditer(r'\[ext_resource type="[^"]+"(?: uid="[^"]*")? path="([^"]+)" id="([^"]+)"\]', s):
            ext2[mm.group(2)] = mm.group(1)
        ext.update(ext2)
        for nome in re.findall(r'\[node name="([^"]+)" type="TileMapLayer"[^\n]*groups=\["solid_tiles"\]', s):
            corpo, _, cells = cu.celulas(s, nome)
            ts = cu.prop(s, nome, "tile_set")
            rampas = {}
            if ts:
                rid = re.search(r'ExtResource\("([^"]+)"\)', ts).group(1)
                rampas = _rampas_do_tileset(ext.get(rid, ""))
            for q, (src, ax, ay, alt) in cells.items():
                r = rampas.get((ax, ay), 0)
                if r:
                    m.rampa[q] = r
                else:
                    m.cheio.add(q)
        for nome in re.findall(r'\[node name="([^"]+)"[^\n]*parent="Agua"', s):
            x, y = cu.vec(cu.prop(s, nome, "position"))
            tw = int(cu.prop(s, nome, "tiles_w") or 4)
            th = int(cu.prop(s, nome, "tiles_h") or 3)
            m.aguas.append((x, y - th * T, x + tw * T, y))
        for mm in re.finditer(r'\[node name="([^"]+)"[^\n]*instance=ExtResource\("([^"]+)"\)\]', s):
            nome, rid = mm.group(1), mm.group(2)
            cena = ext.get(rid, "")
            p = cu.prop(s, nome, "position")
            if p is None:
                continue
            x, y = cu.vec(p)
            if cena.endswith("tronco_boiando.tscn"):
                tw = int(cu.prop(s, nome, "tiles_w") or 3)
                m.rects.append((x, y + TRONCO_TOPO, 16.0 * tw, TRONCO_ALT))
            elif cena.endswith("raizes_mangue.tscn"):
                alt = int(cu.prop(s, nome, "altura_tiles") or 19)
                fundo = float(cu.prop(s, nome, "fundo_px") or 48)
                r = (x, y - 16.0 * alt, 32.0, 16.0 * alt + fundo)
                m.rects.append(r)
                m.mergulho.append(r)
            elif cena.endswith("plataforma.tscn"):
                tw = int(cu.prop(s, nome, "tiles_w") or 3)
                d = cu.prop(s, nome, "deslocamento")
                dx, dy = cu.vec(d) if d else (96.0, 0.0)
                m.rects.append((x, y - 16.0, 16.0 * tw, 16.0))
                m.rects.append((x + dx, y + dy - 16.0, 16.0 * tw, 16.0))
            elif cena.endswith("escalavel.tscn"):
                th = int(cu.prop(s, nome, "tiles_h") or 3)
                m.cipos.append((x, y - 16.0 * th, y))
            elif cena.endswith("player.tscn"):
                m.start = (x, y)
            elif cena.endswith("saida.tscn"):
                m.saida = (x, y)
        return m

    # ------------------------------------------------------------------ colisao
    def bate(self, x, y, w, h, sem=None):
        if x < 0 or x + w > self.w or y < 0:
            return True
        c0, c1 = int(x // T), int((x + w - 0.001) // T)
        r0, r1 = int(y // T), int((y + h - 0.001) // T)
        for cx in range(c0, c1 + 1):
            for cy in range(r0, r1 + 1):
                q = (cx, cy)
                if q in self.cheio:
                    # intersecao estrita: as bordas da mascara caem dentro do intervalo
                    if x < cx * T + T and cx * T < x + w and y < cy * T + T and cy * T < y + h:
                        return True
                elif q in self.rampa:
                    rp = self.rampa[q]
                    ox, oy = cx * T, cy * T
                    for k in range(4):
                        col = k if rp > 0 else 3 - k
                        alto = 4.0 * (k + 1)
                        sx, sy = ox + col * 4.0, oy + 16.0 - alto
                        if x < sx + 4 and sx < x + w and y < sy + alto and sy < y + h:
                            return True
        for r in self.rects:
            if sem is not None and r in sem:
                continue
            sx, sy, sw, sh = r
            if x < sx + sw and sx < x + w and y < sy + sh and sy < y + h:
                return True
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


class Pato:
    """Um passo = _step_alive (com nado na superficie, escada e queda que machuca)."""

    def __init__(self, mundo, x, y, extras=()):
        self.m = mundo
        self.x, self.y = float(x), float(y)
        self.spdh = self.spdv = 0.0
        self.pulos = 2
        self.buffer = 0
        self.xscale = 1
        self.fall = -1.0
        self.machucou = False
        self.nadando = False
        self.extras = list(extras)
        self.sem = None  # rects ignorados (raizes, nadando mergulhado)

    def mask(self, px, py):
        rx, ry = _rnd(px), _rnd(py)
        return (rx - 7.0 if self.xscale >= 0 else rx - 8.0, ry - 15.0, 15.0, 15.0)

    def meet(self, px, py):
        x, y, w, h = self.mask(px, py)
        if self.m.bate(x, y, w, h, self.sem):
            return True
        for sx, sy, sw, sh in self.extras:
            if x < sx + sw and sx < x + w and y < sy + sh and sy < y + h:
                return True
        return False

    def chao(self):
        return self.meet(self.x, self.y + 1.0)

    def _move_x(self):
        if self.spdh != 0.0 and self.meet(self.x + self.spdh, self.y) and self._sobe_degrau():
            return
        if self.spdh != 0.0 and self.meet(self.x + self.spdh, self.y):
            s = 1.0 if self.spdh > 0 else -1.0
            g = 0
            while not self.meet(self.x + s, self.y) and g < 256:
                self.x += s
                g += 1
            self.spdh = 0.0
        self.x += self.spdh

    def _sobe_degrau(self):
        if self.spdv < 0.0 or not self.chao():
            return False
        if not self.m.escada_perto(self.x + (8.0 if self.spdh > 0 else -8.0), self.y - 2.0):
            return False
        for h in range(1, DEGRAU_MAX + 1):
            if not self.meet(self.x + self.spdh, self.y - h):
                self.y -= h
                self.x += self.spdh
                return True
        return False

    def _desce_degrau(self, estava):
        if not estava or self.spdv < 0.0 or self.chao():
            return
        if not self.m.escada_perto(self.x, self.y):
            return
        for h in range(1, DEGRAU_MAX + 2):
            if self.meet(self.x, self.y + h + 1.0):
                self.y = _rnd(self.y) + h
                return

    def _move_y(self):
        if self.meet(self.x, self.y + self.spdv):
            self.y = _rnd(self.y)
            s = 1.0 if self.spdv > 0 else -1.0
            g = 0
            while not self.meet(self.x, self.y + s) and g < 256:
                self.y += s
                g += 1
            self.spdv = 0.0
        self.y += self.spdv

    def passo(self, move, aperta):
        a = self.m.agua_em(self.x, self.y)
        if a is not None:
            self.agua = a
            self.nadando = True
            self.fall = -1.0
            self.pulos = 2
            surf = a[1] + FLOAT_DEPTH
            self.spdh = move * SWIM_SPEED
            self._move_x()
            if aperta:
                self.nadando = False
                self.spdv = SPD
                self.pulos = 1
                self._move_y()
                if move:
                    self.xscale = move
                return
            self.spdv = max(-1.5, min(1.5, surf - self.y))
            self._move_y()
            if move:
                self.xscale = move
            return
        self.nadando = False
        self.spdh = move * ap.SPD_PLAYER
        estava = self.chao()
        self._move_x()
        self._desce_degrau(estava)
        if self.chao():
            if self.fall >= 0.0:
                if self.y - self.fall >= QUEDA_DANO:
                    self.machucou = True
                self.fall = -1.0
            self.pulos = 2
        else:
            if self.spdv >= 0.0 and self.fall < 0.0:
                self.fall = self.y
            self.spdv = min(self.spdv + GRAV, MAX_FALL)
        self.buffer = 6 if aperta else max(0, self.buffer - 1)
        if self.buffer > 0 and self.pulos > 0:
            self.spdv = SPD
            self.pulos -= 1
            self.buffer = 0
            self.fall = -1.0
        self._move_y()
        if move:
            self.xscale = move


# ---------------------------------------------------------------------- busca
class Busca:
    def __init__(self, mundo, ligacoes=(), passo_x=8):
        self.m = mundo
        self.trecho_de = {}     # (x//4, y) -> id
        self.trechos = []       # [{"pts": [(x, y)], "agua": bool, "x0", "x1", "y"}]
        self.arestas = {}       # (a, b) -> (machuca, pulos)
        self.ligacoes = list(ligacoes)  # ((x, y), (x, y), rotulo)
        self.passo_x = passo_x

    def _chave(self, x, y):
        return (int(x // 4), int(_rnd(y)))

    def trecho(self, x, y):
        """Id do trecho (andando) que contem o ponto em pe (x, y); cria se for novo."""
        k = self._chave(x, y)
        if k in self.trecho_de:
            return self.trecho_de[k]
        tid = len(self.trechos)
        agua = self.m.agua_em(x, y) is not None
        pts = [(x, y)]
        self.trecho_de[k] = tid
        for d in (-1, 1):
            p = Pato(self.m, x, y)
            if agua:
                p.sem = self.m.mergulho
            p.xscale = d
            lx = p.x
            for _ in range(4000):
                p.passo(d, False)
                if agua:
                    if self.m.agua_em(p.x, p.y) is None:
                        break
                elif not p.chao() or p.spdv != 0.0:
                    # pe de escada: cai uns poucos px e segue andando; mais que isso e beirada
                    y_ant, ok = p.y, False
                    for _ in range(8):
                        p.passo(d, False)
                        if p.chao() and p.spdv == 0.0:
                            ok = p.y - y_ant <= 8.0 and self.m.agua_em(p.x, p.y) is None
                            break
                    if not ok:
                        break
                if abs(p.x - lx) < 0.01:
                    break
                lx = p.x
                kk = self._chave(p.x, p.y)
                if kk in self.trecho_de and self.trecho_de[kk] != tid:
                    break  # emenda com outro trecho (raro): fica separado
                self.trecho_de[kk] = tid
                pts.append((p.x, p.y))
        pts.sort()
        self.trechos.append({"pts": pts, "agua": agua, "x0": pts[0][0], "x1": pts[-1][0],
                             "y": pts[0][1]})
        return tid

    def _simula(self, x, y, d, comandos, agua, quadros=170):
        """Devolve (trecho, machucou, pulos) do pouso ou None."""
        p = Pato(self.m, x, y)
        p.xscale = d
        no_ar = False
        for q in range(quadros):
            mv, apt = comandos(q)
            p.passo(mv, apt)
            if p.nadando:
                if no_ar or not agua:
                    return (self.trecho(p.x, p.agua[1] + FLOAT_DEPTH), False, q)
                continue
            if p.chao() and p.spdv == 0.0:
                if no_ar:
                    return (self.trecho(p.x, p.y), p.machucou, q)
                if not agua and q > 0 and mv == 0:
                    return None
            else:
                no_ar = True
            if p.y > self.m.h + 32:
                return None
        return None

    def _padroes(self):
        pads = [("0", lambda q: (1, False))]
        pads.append(("1", lambda q: (1, q == 0)))
        for k in range(3, 31, 2):
            pads.append(("2", lambda q, k=k: (1, q == 0 or q == k)))
        for m0 in (6, 12, 18, 24):
            for k in (None, 10, 15, 20):
                pads.append(("2" if k else "1",
                             lambda q, m0=m0, k=k: (1 if q >= m0 else 0, q == 0 or q == k)))
        for j in (2, 6, 10, 14, 18):
            for k in (None, 8, 16):
                pads.append(("2" if k else "1",
                             lambda q, j=j, k=k: (1, q == j or (k is not None and q == j + k))))
        return pads

    def expande(self, tid):
        t = self.trechos[tid]
        pts = t["pts"]
        alvos = {}
        pads = self._padroes()
        ultimo = -999
        escolhidos = []
        for i, (x, y) in enumerate(pts):
            if x - ultimo >= self.passo_x or i == 0 or i == len(pts) - 1:
                escolhidos.append((x, y))
                ultimo = x
        for (x, y) in escolhidos:
            for d in (-1, 1):
                for rot, f in pads:
                    if rot == "0" and not t["agua"] and not ((d < 0 and x == pts[0][0]) or (d > 0 and x == pts[-1][0])):
                        continue
                    if t["agua"] and rot == "0":
                        continue
                    cmd = (lambda q, f=f, d=d: (f(q)[0] * d, f(q)[1]))
                    r = self._simula(x, y, d, cmd, t["agua"])
                    if r is None or r[0] == tid:
                        continue
                    b, dano, _ = r
                    pul = int(rot)
                    velho = alvos.get(b)
                    novo = (dano, pul)
                    if velho is None or novo < velho:
                        alvos[b] = novo
        for b, v in alvos.items():
            self.arestas[(tid, b)] = v
        return list(alvos)

    def roda(self, limite=4000):
        sx, sy = self.m.start
        ini = self.trecho(sx, sy)
        feitos = set()
        fila = [ini]
        lig = []
        while fila and len(feitos) < limite:
            a = fila.pop(0)
            if a in feitos:
                continue
            feitos.add(a)
            for b in self.expande(a):
                if b not in feitos:
                    fila.append(b)
            # ligacoes manuais que saem deste trecho
            for (p1, p2, rot) in self.ligacoes:
                if self.trecho(*p1) == a:
                    b = self.trecho(*p2)
                    self.arestas[(a, b)] = (False, rot)
                    lig.append((a, b, rot))
                    if b not in feitos:
                        fila.append(b)
            for (p1, p2, rot) in self.ligacoes:
                b = self.trecho(*p2)
                if self.trecho(*p1) in feitos and b not in feitos:
                    fila.append(b)
        self.inicio = ini
        return ini

    def caminho(self, a, b, sem_dano=True):
        """Lista de trechos de a ate b (BFS), so por arestas sem dano se sem_dano."""
        ant = {a: None}
        fila = [a]
        while fila:
            u = fila.pop(0)
            if u == b:
                break
            for (x, y), (dano, _) in self.arestas.items():
                if x == u and y not in ant and (not dano or not sem_dano):
                    ant[y] = u
                    fila.append(y)
        if b not in ant:
            return None
        out = [b]
        while ant[out[-1]] is not None:
            out.append(ant[out[-1]])
        return out[::-1]

    def descreve(self, tid):
        t = self.trechos[tid]
        return "%s x %d..%d y %d" % ("agua" if t["agua"] else "chao", t["x0"], t["x1"], t["y"])


# ---------------------------------------------------------------------- testes diretos
def alcanca(mundo, x, y, alvo, extras=(), dirs=(1, -1), quadros=170):
    """Do ponto em pe (x, y) (pode estar em cima de um extra, ex. caixa), algum pulo pousa no
    retangulo alvo (x0, y_pe, x1) (pe exatamente em y_pe, x entre x0 e x1)? Devolve o melhor
    numero de pulos (1/2) e se machucou, ou None."""
    x0, ype, x1 = alvo
    melhor = None
    pads = []
    for j in range(0, 24, 2):  # anda ate a beirada e pula no quadro j
        pads.append((1, lambda q, j=j: (1, q == j)))
    for k in range(3, 31, 1):
        pads.append((2, lambda q, k=k: (1, q == 0 or q == k)))
    for m0 in range(2, 30, 2):
        for k in (None, 8, 10, 12, 14, 15, 16, 18, 20):
            pads.append((2 if k else 1, lambda q, m0=m0, k=k: (1 if q >= m0 else 0, q == 0 or q == k)))
    for d in dirs:
        for pul, f in pads:
            p = Pato(mundo, x, y, extras)
            p.xscale = d
            no_ar = False
            for q in range(quadros):
                mv, apt = f(q)
                p.passo(mv * d, apt)
                if p.chao() and p.spdv == 0.0 and not p.nadando:
                    if no_ar:
                        if abs(p.y - ype) < 0.5 and x0 <= p.x <= x1:
                            r = (p.machucou, pul)
                            if melhor is None or r < melhor:
                                melhor = r
                        break
                else:
                    no_ar = True
    return melhor


def relatorio(fase, ligacoes=(), texto=None, mostrar=True):
    m = Mundo.da_cena(fase, texto)
    b = Busca(m, ligacoes)
    ini = b.roda()
    sx, sy = m.saida
    fim = None
    for tid, t in enumerate(b.trechos):
        if not t["agua"] and abs(t["y"] - sy) < 1 and t["x0"] - 8 <= sx <= t["x1"] + 8:
            fim = tid
    if fim is None:
        for tid, t in enumerate(b.trechos):
            if any(abs(px - sx) < 6 and abs(py - sy) < 1 for px, py in t["pts"]):
                fim = tid
    cam = b.caminho(ini, fim) if fim is not None else None
    if mostrar:
        print("== %s: %d trechos alcancados" % (fase, len(b.trechos)))
        if cam is None:
            print("SAIDA NAO ALCANCADA sem dano (saida em %s)" % (m.saida,))
            cam2 = b.caminho(ini, fim, False) if fim is not None else None
            if cam2:
                print("  (so com dano)")
        else:
            print("caminho ate a saida (sem dano):")
            for u, v in zip(cam, cam[1:]):
                dano, pul = b.arestas[(u, v)]
                como = {0: "anda/cai", 1: "pulo simples", 2: "pulo duplo"}.get(pul, pul)
                print("  %-28s -> %-28s %s" % (b.descreve(u), b.descreve(v), como))
    return m, b, cam


if __name__ == "__main__":
    relatorio(sys.argv[1])
