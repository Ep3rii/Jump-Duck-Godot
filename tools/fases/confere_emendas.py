"""Confere as EMENDAS entre as fases (regra do dono: a paisagem e o chao do FIM de cada fase sao
o COMECO da seguinte). Nao mexe em nada; so le as cenas.

Para cada par (fase A -> fase B):
  - paisagem: o tema_seguinte de A e o tema de B (ou o tema_anterior de B, se B comeca ao ar
    livre); a hora, o cenario, o andar, a torre e a distancia dela no Parallax de B batem com o
    tema (TEMAS de scripts/cenario/parallax/temas_parallax.gd); se B comeca ao ar livre, A tem
    comeco_seguinte = x na tela da fachada de B no 1o quadro (parallax.gd);
  - chao: o que forma o chao junto da borda (tileset de cada camada solida, estrada por cima,
    tapete) nas 2 ultimas colunas de A e nas 2 primeiras de B (linha do chao e as 2 de baixo);
  - porta: altura da abertura na parede da borda (fases da torre);
  - camera: altura do chao na tela no fim de A (pato na placa) e no comeco de B (so aviso:
    vem do camera_offset_y e da altura da sala).

Uso: python tools/fases/confere_emendas.py [--cenas DIR]   (DIR: pasta com as .tscn; padrao
     scenes/). Sai com 1 se alguma emenda de paisagem, chao ou porta falha.
"""
import base64
import itertools
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORDEM = ["tutorial", "fase1", "fase2", "fase3", "fase4", "fase5", "fase6", "fase7", "fase8",
         "fase_final"]
T = 16
TEMAS_GD = os.path.join(ROOT, "scripts", "cenario", "parallax", "temas_parallax.gd")
TELA_GD = os.path.join(ROOT, "scripts", "nucleo", "game", "tela_janela.gd")
CAMERA_GD = os.path.join(ROOT, "scripts", "nucleo", "camera.gd")
CAMADAS_SOLIDAS = ("Terreno", "TerrenoUmido", "TerrenoSeguinte", "TerrenoBrejo")
CAMADAS_ESTRADA = ("ChaoSeguinte", "ChaoAnterior")  # enfeite por cima (level.gd: estrada)
# padroes do scripts/cenario/parallax.gd (o que a cena nao grava)
PADRAO = {"cenario": 0, "hora": 1, "mostrar_torre": False, "torre_distancia": 0, "andar": 0,
          "tema": 0, "tema_seguinte": 0, "tema_anterior": 0, "anterior_ate": -1.0,
          "comeco_seguinte": -1.0}
NOMES_TS = {"grama_solida": "grama", "grama_umida_solida": "grama umida",
            "brejo_solida": "brejo", "pedra_solida": "pedra"}


def _constante(caminho, padrao):
    """Primeiro grupo de 'padrao' no script 'caminho' (constante lida do jogo, nao copiada)."""
    txt = open(caminho, encoding="utf-8").read()
    m = re.search(padrao, txt, re.M)
    if m is None:
        raise SystemExit("constante nao encontrada em %s (padrao %r)" % (caminho, padrao))
    return m.groups()


def _tela():
    """TELA de tela_janela.gd (tamanho da tela do jogo em px)."""
    w, h = _constante(TELA_GD, r"^const TELA := Vector2i\((\d+), (\d+)\)")
    return float(w), float(h)


def _off_x():
    """OFF_X de camera.gd (desvio do pato no enquadramento)."""
    return float(_constante(CAMERA_GD, r"^const OFF_X := ([-\d.]+)")[0])


TELA = _tela()
OFF_X = _off_x()


def temas():
    """TEMAS de temas_parallax.gd: lista de dicts (indice 0 = Nenhum)."""
    txt = open(TEMAS_GD, encoding="utf-8").read()
    bloco = txt[re.search(r"^const TEMAS\b[^=]*= \[", txt, re.M).start():]
    bloco = bloco[:bloco.index("\n]")]
    out = [{}]
    for m in re.finditer(r'\{"cenario": (\d), "hora": (\d), "torre": (true|false), "dist": (\d), '
                         r'"andar": (\d)', bloco):
        out.append({"cenario": int(m.group(1)), "hora": int(m.group(2)),
                    "mostrar_torre": m.group(3) == "true", "torre_distancia": int(m.group(4)),
                    "andar": int(m.group(5))})
    return out


class Cena:
    def __init__(self, pasta, nome):
        self.nome = nome
        self.s = open(os.path.join(pasta, nome + ".tscn"), encoding="utf-8").read()
        self.ext = dict((i, p) for p, i in re.findall(r'\[ext_resource type="TileSet" path="([^"]+)" id="([^"]+)"\]', self.s))
        w, h = self.vec(self.prop("Level", "room_size"))
        self.w, self.h = w, h
        self.cols, self.rows = int(w // T), int(h // T)
        off = self.prop("Level", "camera_offset_y")
        self.off_y = float(off) if off is not None else -50.0
        self.camadas = {}
        for nome_c in re.findall(r'\[node name="([^"]+)" type="TileMapLayer"', self.s):
            self.camadas[nome_c] = (self.tileset(nome_c), self.celulas(nome_c))

    def corpo(self, nome):
        return re.search(r'(\[node name="%s"[^\n]*\]\n)((?:[^\[\n][^\n]*\n|\n(?!\[))*)' % re.escape(nome), self.s)

    def prop(self, nome, chave):
        m = self.corpo(nome)
        if m is None:
            return None
        v = re.search(r'^%s = (.*)$' % re.escape(chave), m.group(2), re.M)
        return v.group(1) if v else None

    @staticmethod
    def vec(txt):
        v = re.match(r'Vector2i?\(([-\d.]+), ([-\d.]+)\)', txt)
        return float(v.group(1)), float(v.group(2))

    def tileset(self, nome):
        t = self.prop(nome, "tile_set") or ""
        m = re.search(r'ExtResource\("([^"]+)"\)', t)
        p = self.ext.get(m.group(1), "") if m else ""
        base = os.path.splitext(os.path.basename(p))[0]
        return NOMES_TS.get(base, base or "?")

    def celulas(self, nome):
        m = self.corpo(nome)
        d = re.search(r'tile_map_data = PackedByteArray\("([^"]*)"\)', m.group(2)) if m else None
        b = base64.b64decode(d.group(1)) if d else b""
        out = {}
        for i in range(2, len(b), 12):
            x, y, src, ax, ay, alt = struct.unpack("<hhHHHH", b[i:i + 12])
            out[(x, y)] = (ax, ay)
        return out

    def solido(self, x, y):
        """(camada, tileset, atlas) da celula solida em (x, y) ou None."""
        for nome_c in CAMADAS_SOLIDAS:
            ts, cells = self.camadas.get(nome_c, (None, {}))
            if (x, y) in cells:
                return nome_c, ts, cells[(x, y)]
        return None

    def material(self, x, y):
        s = self.solido(x, y)
        if s is None:
            return None
        _, ts, (ax, ay) = s
        if ts == "pedra" and ay == 11:
            return "tapete"
        for nome_c in CAMADAS_ESTRADA:
            if nome_c in self.camadas and (x, y) in self.camadas[nome_c][1]:
                return "estrada"
        return ts

    def no_com_pos(self, padrao):
        for m in re.finditer(r'\[node name="([^"]+)"[^\n]*\]\nposition = (Vector2\([^)]*\))', self.s):
            if re.match(padrao, m.group(1)):
                return self.vec(m.group(2))
        return None

    def jogador(self):
        m = re.search(r'\[node name="[^"]+" type="Node2D" parent="Jogador"[^\n]*\]\nposition = (Vector2\([^)]*\))', self.s)
        return self.vec(m.group(1))

    def saida(self):
        return self.no_com_pos(r"Saida$")

    def parallax(self):
        out = dict(PADRAO)
        for k in PADRAO:
            v = self.prop("Parallax", k)
            if v is None:
                continue
            out[k] = v == "true" if isinstance(PADRAO[k], bool) else type(PADRAO[k])(float(v))
        return out

    def camera(self, x, y):
        """Canto da camera centrada no pato em (x, y) (camera.gd _alvo_livre)."""
        vw, vh = TELA
        cx = x + OFF_X - vw / 2.0
        cx = (self.w - vw) * 0.5 if self.w <= vw else min(max(cx, 0.0), self.w - vw)
        cy = y + self.off_y - vh / 2.0
        cy = self.h - vh if self.h <= vh else min(max(cy, 0.0), self.h - vh)
        return cx, cy

    def porta(self, col, lin_chao):
        """Altura (blocos) da abertura acima do chao na coluna da borda; None = sem parede."""
        n = 0
        y = lin_chao - 1
        while y >= 0 and self.solido(col, y) is None:
            n += 1
            y -= 1
        return n if y >= 0 else None

    def composicao(self, colunas, lin_chao):
        """{material: fracao} no chao (topo e 2 linhas de baixo) das colunas dadas."""
        cont, tot = {}, 0
        for x, y in itertools.product(colunas, range(lin_chao, min(self.rows, lin_chao + 3))):
            m = self.material(x, y)
            if m is None:
                continue
            cont[m] = cont.get(m, 0) + 1
            tot += 1
        return dict((k, v / float(tot)) for k, v in cont.items()) if tot else {}


def fmt_comp(c):
    return ", ".join("%s %.0f%%" % (k, 100 * v) for k, v in sorted(c.items(), key=lambda kv: -kv[1]))


def emenda(a, b, tms):
    erros, avisos, linhas = [], [], []
    _emenda_paisagem(a, b, tms, erros, linhas)
    sx, sy = a.saida()
    jx, jy = b.jogador()
    la, lb = int(sy // T), int(jy // T)
    _emenda_chao(a, b, la, lb, erros, linhas)
    _emenda_porta(a, b, la, lb, erros, linhas)
    # ---- camera (aviso)
    _, cya = a.camera(sx, sy)
    _, cyb = b.camera(jx, jy)
    ga, gb = sy - cya, jy - cyb
    linhas.append("camera: chao na tela em y %.0f (fim) -> %.0f (comeco)" % (ga, gb))
    if abs(ga - gb) > 16:
        avisos.append("altura do chao na tela muda %.0f px (camera_offset_y %s: %.0f, %s: %.0f)"
                      % (gb - ga, a.nome, a.off_y, b.nome, b.off_y))
    return erros, avisos, linhas


def _emenda_paisagem(a, b, tms, erros, linhas):
    pa, pb = a.parallax(), b.parallax()
    ts = pa["tema_seguinte"]
    alvo = pb["tema_anterior"] if pb["tema_anterior"] > 0 and pb["anterior_ate"] > 0 else pb["tema"]
    linhas.append("paisagem: %s tema_seguinte %d -> %s %s %d" % (
        a.nome, ts, b.nome, "tema_anterior" if alvo != pb["tema"] else "tema", alvo))
    if ts != alvo:
        erros.append("tema_seguinte de %s (%d) nao e o comeco de %s (%d)" % (a.nome, ts, b.nome, alvo))
    if 0 < pb["tema"] < len(tms):
        _confere_tema(b.nome, pb, tms[pb["tema"]], erros)
    if alvo != pb["tema"]:
        _confere_ar_livre(a, b, pa, pb, erros, linhas)


def _confere_tema(nome_b, pb, t, erros):
    """O Parallax de B bate com o tema dele (a distancia da torre so conta se ela aparece)."""
    for k in ("cenario", "hora", "andar", "mostrar_torre", "torre_distancia"):
        if t[k] != pb[k] and not (k == "torre_distancia" and not t["mostrar_torre"]):
            erros.append("Parallax de %s: %s = %s, o tema %d pede %s" % (nome_b, k, pb[k], pb["tema"], t[k]))


def _confere_ar_livre(a, b, pa, pb, erros, linhas):
    """B comeca ao ar livre: o comeco_seguinte de A e a fachada de B na tela no 1o quadro."""
    cam0, _ = b.camera(*b.jogador())
    esperado = pb["anterior_ate"] - cam0
    linhas.append("  %s comeca ao ar livre: fachada na tela em x %.0f; %s comeco_seguinte = %.0f"
                  % (b.nome, esperado, a.nome, pa["comeco_seguinte"]))
    if abs(pa["comeco_seguinte"] - esperado) > 0.5:
        erros.append("%s: comeco_seguinte %.1f, devia ser %.1f (o 1o quadro de %s)"
                     % (a.nome, pa["comeco_seguinte"], esperado, b.nome))


def _emenda_chao(a, b, la, lb, erros, linhas):
    """Chao junto da borda: bloco de cima e mistura de materiais nas 2 colunas de cada lado."""
    ca = a.composicao([a.cols - 2, a.cols - 1], la)
    cb = b.composicao([0, 1], lb)
    ma, mb = a.material(a.cols - 1, la), b.material(0, lb)
    linhas.append("chao: fim de %s (linha %d) [%s] | comeco de %s (linha %d) [%s]"
                  % (a.nome, la, fmt_comp(ca), b.nome, lb, fmt_comp(cb)))
    linhas.append("  bloco de cima na borda: %s -> %s" % (ma, mb))
    if ma != mb and not (ma in ("pedra", "brejo") and mb in ("pedra", "brejo")):
        erros.append("chao da borda: %s termina em %s e %s comeca em %s" % (a.nome, ma, b.nome, mb))
    for k in set(ca) | set(cb):
        if abs(ca.get(k, 0.0) - cb.get(k, 0.0)) > 0.375:
            erros.append("mistura do chao nao emenda (%s: %.0f%% -> %.0f%%)"
                         % (k, 100 * ca.get(k, 0.0), 100 * cb.get(k, 0.0)))


def _emenda_porta(a, b, la, lb, erros, linhas):
    """Altura da abertura na parede da borda (fases da torre)."""
    pa_, pb_ = a.porta(a.cols - 1, la), b.porta(0, lb)
    if pa_ is None and pb_ is None:
        return
    linhas.append("porta: %s blocos -> %s blocos" % (pa_, pb_))
    if pa_ != pb_:
        erros.append("porta de saida de %s (%s) e de entrada de %s (%s) diferentes" % (a.nome, pa_, b.nome, pb_))


def main():
    pasta = os.path.join(ROOT, "scenes")
    if "--cenas" in sys.argv:
        pasta = sys.argv[sys.argv.index("--cenas") + 1]
    tms = temas()
    cenas = [Cena(pasta, n) for n in ORDEM]
    total = 0
    for a, b in zip(cenas, cenas[1:]):
        erros, avisos, linhas = emenda(a, b, tms)
        print("== %s -> %s: %s" % (a.nome, b.nome, "OK" if not erros else "FALHA"))
        for l in linhas:
            print("   " + l)
        for e in erros:
            print("   ERRO: " + e)
        for v in avisos:
            print("   aviso: " + v)
        total += len(erros)
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
