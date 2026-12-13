"""Busca dos trechos alcancaveis: a partir do chao onde o pato comeca, anda para os dois lados
ate parar (parede ou beirada) e, de pontos desse trecho, simula pulos; cada pouso e um novo
trecho. Ligacoes manuais (cipo, caixa, plataforma que anda) entram prontas."""
from itertools import product

from alcance_pulo_partes.fisica import arredonda_godot
from revalida_pulos_partes.pato_cena import FLOAT_DEPTH, Pato


def _pontos_espacados(pts, passo_x):
    """Pontos do trecho a cada passo_x px (as duas pontas sempre)."""
    ultimo = -999
    escolhidos = []
    for i, (x, y) in enumerate(pts):
        if x - ultimo >= passo_x or i == 0 or i == len(pts) - 1:
            escolhidos.append((x, y))
            ultimo = x
    return escolhidos


def _padrao_serve(rot, t, d, x):
    """Sair andando ("0") so vale na ponta do trecho de chao, no sentido da beirada."""
    if rot != "0":
        return True
    if t["agua"]:
        return False
    pts = t["pts"]
    return (d < 0 and x == pts[0][0]) or (d > 0 and x == pts[-1][0])


def _padroes():
    pads = [("0", lambda q: (1, False))]
    pads.append(("1", lambda q: (1, q == 0)))
    for k in range(3, 31, 2):
        pads.append(("2", lambda q, k=k: (1, q == 0 or q == k)))
    for m0, k in product((6, 12, 18, 24), (None, 10, 15, 20)):
        pads.append(("2" if k else "1",
                     lambda q, m0=m0, k=k: (1 if q >= m0 else 0, q == 0 or q == k)))
    for j, k in product((2, 6, 10, 14, 18), (None, 8, 16)):
        pads.append(("2" if k else "1",
                     lambda q, j=j, k=k: (1, q == j or (k is not None and q == j + k))))
    return pads


class Busca:
    def __init__(self, mundo, ligacoes=(), passo_x=8):
        self.m = mundo
        self.trecho_de = {}     # (x//4, y) -> id
        self.trechos = []       # [{"pts": [(x, y)], "agua": bool, "x0", "x1", "y"}]
        self.arestas = {}       # (a, b) -> (machuca, pulos)
        self.ligacoes = list(ligacoes)  # ((x, y), (x, y), rotulo)
        self.passo_x = passo_x

    def _chave(self, x, y):
        return (int(x // 4), int(arredonda_godot(y)))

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
            self._anda_ate_parar(x, y, d, agua, tid, pts)
        pts.sort()
        self.trechos.append({"pts": pts, "agua": agua, "x0": pts[0][0], "x1": pts[-1][0],
                             "y": pts[0][1]})
        return tid

    def _anda_ate_parar(self, x, y, d, agua, tid, pts):
        """Anda no sentido d desde (x, y), juntando em pts os pontos do trecho tid."""
        p = Pato(self.m, x, y)
        if agua:
            p.sem = self.m.mergulho
        p.xscale = d
        lx = p.x
        for _ in range(4000):
            p.passo(d, False)
            if not self._segue_andando(p, d, agua):
                break
            if abs(p.x - lx) < 0.01:
                break
            lx = p.x
            kk = self._chave(p.x, p.y)
            if kk in self.trecho_de and self.trecho_de[kk] != tid:
                break  # emenda com outro trecho (raro): fica separado
            self.trecho_de[kk] = tid
            pts.append((p.x, p.y))

    def _segue_andando(self, p, d, agua):
        if agua:
            return self.m.agua_em(p.x, p.y) is not None
        if p.chao() and p.spdv == 0.0:
            return True
        # pe de escada: cai uns poucos px e segue andando; mais que isso e beirada
        y_ant = p.y
        for _ in range(8):
            p.passo(d, False)
            if p.chao() and p.spdv == 0.0:
                return p.y - y_ant <= 8.0 and self.m.agua_em(p.x, p.y) is None
        return False

    def _simula(self, x, y, d, comandos, agua, quadros=170):
        """Devolve (trecho, machucou, pulos) do pouso ou None."""
        p = Pato(self.m, x, y)
        p.xscale = d
        no_ar = False
        for q in range(quadros):
            mv, apt = comandos(q)
            p.passo(mv, apt)
            em_pe = not p.nadando and p.chao() and p.spdv == 0.0
            terminou, resultado = self._fim_do_quadro(p, q, mv, agua, no_ar, em_pe)
            if terminou:
                return resultado
            no_ar = no_ar or (not p.nadando and not em_pe)
        return None

    def _fim_do_quadro(self, p, q, mv, agua, no_ar, em_pe):
        """(terminou, resultado) depois de um quadro da simulacao."""
        if p.nadando:
            if no_ar or not agua:
                return True, (self.trecho(p.x, p.agua[1] + FLOAT_DEPTH), False, q)
            return False, None
        if em_pe and no_ar:
            return True, (self.trecho(p.x, p.y), p.machucou, q)
        if em_pe and not agua and q > 0 and mv == 0:
            return True, None
        if p.y > self.m.h + 32:
            return True, None
        return False, None

    def expande(self, tid):
        t = self.trechos[tid]
        alvos = {}
        pads = _padroes()
        escolhidos = _pontos_espacados(t["pts"], self.passo_x)
        for (x, y), d, (rot, f) in product(escolhidos, (-1, 1), pads):
            if not _padrao_serve(rot, t, d, x):
                continue
            cmd = (lambda q, f=f, d=d: (f(q)[0] * d, f(q)[1]))
            r = self._simula(x, y, d, cmd, t["agua"])
            if r is None or r[0] == tid:
                continue
            b, dano, _ = r
            velho = alvos.get(b)
            novo = (dano, int(rot))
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
        while fila and len(feitos) < limite:
            a = fila.pop(0)
            if a in feitos:
                continue
            feitos.add(a)
            fila.extend(b for b in self.expande(a) if b not in feitos)
            self._liga_manuais(a, feitos, fila)
            self._enfileira_manuais(feitos, fila)
        self.inicio = ini
        return ini

    def _liga_manuais(self, a, feitos, fila):
        """Ligacoes manuais que saem do trecho a."""
        for (p1, p2, rot) in self.ligacoes:
            if self.trecho(*p1) != a:
                continue
            b = self.trecho(*p2)
            self.arestas[(a, b)] = (False, rot)
            if b not in feitos:
                fila.append(b)

    def _enfileira_manuais(self, feitos, fila):
        for (p1, p2, rot) in self.ligacoes:
            b = self.trecho(*p2)
            if self.trecho(*p1) in feitos and b not in feitos:
                fila.append(b)

    def caminho(self, a, b, sem_dano=True):
        """Lista de trechos de a ate b (BFS), so por arestas sem dano se sem_dano."""
        ant = {a: None}
        fila = [a]
        while fila:
            u = fila.pop(0)
            if u == b:
                break
            self._visita(u, ant, fila, sem_dano)
        if b not in ant:
            return None
        out = [b]
        while ant[out[-1]] is not None:
            out.append(ant[out[-1]])
        return out[::-1]

    def _visita(self, u, ant, fila, sem_dano):
        for (x, y), (dano, _) in self.arestas.items():
            if x == u and y not in ant and (not dano or not sem_dano):
                ant[y] = u
                fila.append(y)

    def descreve(self, tid):
        t = self.trechos[tid]
        return "%s x %d..%d y %d" % ("agua" if t["agua"] else "chao", t["x0"], t["x1"], t["y"])
