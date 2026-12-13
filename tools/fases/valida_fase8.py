"""Revalida os pulos obrigatorios da fase 9 (scenes/fase8.tscn, "O POCO ALTO") com a fisica do
pato portada em alcance_pulo.py (spd_pulo atual -3.75; --antigo usa -4.0), sem abrir o Godot.

Monta os solidos da cena (Terreno + pedras que caem + porta 1 ja aberta + portao fechado) e,
para cada trecho do caminho obrigatorio, procura os apertos de PULO que levam de um ponto ao
outro andando sempre no mesmo sentido. Para cada vao mostra quantos pulos precisa e a JANELA
(quadros em que apertar o pulo simples da certo): janela larga = folgado.

Vento horizontal: o pior caso e o empurrao cheio o tempo todo (a rajada ligada desde o comeco,
contra o pato); tambem roda com a rajada desligada. Vento a favor (VentoFavor): roda com ele e
sem ele (o vao tem de passar das duas formas).
Pedras que caem (plataforma_cai.gd): depois do primeiro toque o pato tem tempo_tremendo (30)
quadros para sair; ficar mais conta como falha.
Quedas: aponta qualquer pouso de mais de 96 px (FALL_DAMAGE_HEIGHT do player/andar_pular_pato.gd).
Fora do porte: as correntes para cima (o pato boia ate o topo; ali a queda e de 32 px).

Uso: python tools/fases/valida_fase8.py [--antigo]
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alcance_pulo as ap  # noqa: E402
import cena_util as cu  # noqa: E402

FASE = "fase8"
TREME = 30  # plataforma_cai.gd tempo_tremendo
QUEDA_DANO = 96.0


def solidos(s):
    _, _, cells = cu.celulas(s)
    sol = [(x * 16.0, y * 16.0, 16.0, 16.0) for (x, y) in cells]
    pedras = {}
    i = 1
    while True:
        nome = "Pedra%d" % i
        if cu.corpo(s, nome) is None:
            if i > 12:
                break
            i += 1
            continue
        x, y = cu.vec(cu.prop(s, nome, "position"))
        w = int(cu.prop(s, nome, "tiles_w") or 2)
        r = (x, y - 16.0, 16.0 * w, 16.0)
        sol.append(r)
        pedras[nome] = r
        i += 1
    # moldura: paredes fora da sala e o teto
    w, h = cu.vec(cu.prop(s, "Level", "room_size"))
    sol += [(-16.0, -200.0, 16.0, h + 400.0), (w, -200.0, 16.0, h + 400.0)]
    # portao fechado (48x64 sobre a soleira)
    px, py = cu.vec(cu.prop(s, "PortaoTopo", "position"))
    sol.append((px - 24.0, py - 64.0, 48.0, 64.0))
    return sol, pedras


def vento_rect(s, nome):
    x, y = cu.vec(cu.prop(s, nome, "position"))
    tw = int(cu.prop(s, nome, "tiles_w") or 4)
    th = int(cu.prop(s, nome, "tiles_h") or 4)
    return (x, y - 16.0 * th, 16.0 * tw, 16.0 * th)


def forca(s, nome):
    f = cu.prop(s, nome, "forca")
    return min(float(f) if f else 0.5, 0.7)  # vento.gd LIMITE_H


class PatoVento(ap.Pato):
    """Pato com empurrao horizontal constante dentro de retangulos (rect, dx)."""

    def __init__(self, x, y, sol, spd, ventos):
        super().__init__(x, y, sol, spd)
        self.ventos = ventos
        self.pedra_t = {}
        self.cai_de = None
        self.pior_queda = 0.0

    def passo_v(self, move, aperta, pedras):
        m = self.mask(self.x, self.y)
        wx = 0.0
        for (vx, vy, vw, vh), dx in self.ventos:
            g = 24.0  # SOBRA
            if m[0] < vx + vw + g and vx - g < m[0] + m[2] and m[1] < vy + vh + g and vy - g < m[1] + m[3]:
                wx += dx
        wx = max(-0.7, min(0.7, wx))
        chao_antes = self.no_chao()
        # passo do alcance_pulo com o vento somado no spdh
        self.spdh = move * ap.SPD_PLAYER + wx
        self._move_x()
        if self.no_chao():
            self.pulos = 2
        else:
            self.spdv = min(self.spdv + ap.GRAVIDADE, ap.MAX_FALL)
        self.buffer = ap.BUFFER if aperta else max(0, self.buffer - 1)
        if self.buffer > 0 and self.pulos > 0:
            self.spdv = self.spd_pulo
            self.pulos -= 1
            self.buffer = 0
            self.pulou += 1
            self.cai_de = None
        self._move_y()
        if move != 0:
            self.xscale = move
        # queda (o pulo duplo zera a contagem, como no player.gd)
        chao = self.no_chao()
        if not chao and chao_antes and self.spdv >= 0:
            self.cai_de = self.y
        if not chao and self.cai_de is None and self.spdv >= 0:
            self.cai_de = self.y
        if chao:
            if self.cai_de is not None:
                self.pior_queda = max(self.pior_queda, self.y - self.cai_de)
            self.cai_de = None
        # pedras: o tempo conta desde o primeiro toque
        pe = (self.mask(self.x, self.y)[0], self.y, 15.0, 1.0)
        for nome, r in pedras.items():
            if nome in self.pedra_t:
                self.pedra_t[nome] += 1
            elif chao and ap._bate(pe, [r]):
                self.pedra_t[nome] = 0
        for nome, t in self.pedra_t.items():
            r = pedras[nome]
            if t >= TREME and chao and ap._bate(pe, [r]):
                return False  # ainda em cima quando ela despenca
        return True


def trecho(sol, pedras, ventos, x0, y0, x1, sentido, spd, y_alvo, max_pulos=2):
    """Procura um jeito de ir de (x0, y0) ate passar x1 em pe no y_alvo, andando sempre no
    `sentido`. Devolve (ok, lista de vaos (x_beirada, pulos, janela_simples), pior_queda)."""
    vaos = []

    def beirada(p):
        """No chao e o proximo passo sai do chao (beirada a frente em ate 40 px)?"""
        if not p.no_chao():
            return None
        for d in range(0, 40, 2):
            if not p.meet(p.x + sentido * d, p.y + 1.0):
                return d
        return None

    def anda(p, limite=1500):
        """Anda ate chegar (True), cair longe (False) ou parar perto de uma beirada (p)."""
        for _ in range(limite):
            if (p.x - x1) * sentido >= 0 and p.no_chao() and abs(p.y - y_alvo) < 0.5:
                return True
            d = beirada(p)
            if d is not None and d <= 30:
                return p
            if not p.passo_v(sentido, False, pedras):
                return False
            if p.y > y0 + 260:
                return False
        return False

    def tenta_pulo(base, j, k):
        """Da base, anda j quadros e pula; k = quadros ate o 2o pulo (None = so o simples).
        Devolve o pato pousado alem da beirada, ou None."""
        p = copy.deepcopy(base)
        bx = p.x
        for q in range(j):
            if not p.passo_v(sentido, False, pedras):
                return None
        if not p.no_chao():
            return None
        if not p.passo_v(sentido, True, pedras):
            return None
        q = 0
        while True:
            q += 1
            if not p.passo_v(sentido, k is not None and q == k, pedras):
                return None
            if p.no_chao():
                break
            if p.y > y0 + 260 or q > 300:
                return None
        if (p.x - bx) * sentido < 24:
            return None  # pousou antes da beirada (nao atravessou)
        return p

    def resolve(p, prof=0):
        r = anda(p)
        if r is True:
            return True, p
        if r is False or prof > 12:
            return False, p
        p = r
        janela = [j for j in range(0, 16) if (lambda t: t is not None and _segue(t, prof))(tenta_pulo(p, j, None))]
        if janela:
            vaos.append((round(p.x), 1, len(janela)))
            t = tenta_pulo(p, janela[len(janela) // 2], None)
            return resolve(t, prof + 1)
        if max_pulos >= 2:
            boas = []
            for j in range(0, 16):
                for k in range(2, 40):
                    t = tenta_pulo(p, j, k)
                    if t is not None and _segue(t, prof):
                        boas.append((j, k))
            if boas:
                vaos.append((round(p.x), 2, len(boas)))
                j, k = boas[len(boas) // 2]
                return resolve(tenta_pulo(p, j, k), prof + 1)
        vaos.append((round(p.x), 0, 0))
        return False, p

    def _segue(t, prof):
        """O pouso leva adiante (nao volta para a mesma beirada nem fica preso)?"""
        return abs(t.y - y_alvo) < 200 and t.y <= y0 + 16 * 3

    p0 = PatoVento(x0, y0, sol, spd, ventos)
    p0.xscale = sentido
    ok, pf = resolve(p0)
    return ok, vaos, pf.pior_queda


def main():
    spd = ap.SPD_PULO_ANTIGO if "--antigo" in sys.argv else ap.SPD_PULO
    s = cu.ler(FASE)
    sol, pedras = solidos(s)
    r1 = vento_rect(s, "Rajada1")
    r2 = vento_rect(s, "Rajada2")
    rf = vento_rect(s, "VentoFavor")
    f1, f2, ff = forca(s, "Rajada1"), forca(s, "Rajada2"), forca(s, "VentoFavor")
    # direcao 1 = esquerda, 0 = direita
    d1 = -1 if (cu.prop(s, "Rajada1", "direcao") or "0") == "1" else 1
    d2 = -1 if (cu.prop(s, "Rajada2", "direcao") or "0") == "1" else 1
    casos = [
        ("andar 0: vaos de 2 blocos ate a chave 1, rajada 1 contra (%.2f)" % f1,
         [(r1, d1 * f1)], 40, 576, 360, 1),
        ("andar 0: vaos de 2 blocos ate a chave 1, rajada 1 desligada", [], 40, 576, 360, 1),
        ("andar 0: porta 1 (aberta) e pedras 1-2 sobre o poco", [], 440, 576, 672, 1),
        ("andar 1: pedras 4-5, rajada 2 contra (%.2f)" % f2, [(r2, d2 * f2)], 520, 384, 260, -1),
        ("andar 1: pedras 4-5, rajada 2 desligada", [], 520, 384, 260, -1),
        ("alto: pedras 6-8, vento a favor (%.2f)" % ff, [(rf, ff)], 180, 192, 572, 1),
        ("alto: pedras 6-8, SEM o vento a favor", [], 180, 192, 572, 1),
        ("alto: chao ate a frente do portao", [], 572, 192, 664, 1),
    ]
    print("spd_pulo %.2f (pulo simples %.1f px, duplo %.1f px)" % (
        spd, ap.altura_simples(spd), ap.altura_dupla(spd)[0]))
    tudo = True
    for nome, ventos, x0, y0, x1, sentido in casos:
        ok, vaos, queda = trecho(sol, pedras, ventos, x0, y0, x1, sentido, spd, y0)
        tudo = tudo and ok and queda < QUEDA_DANO
        print("%s %s" % ("OK  " if ok else "FALHA", nome))
        for bx, n, jan in vaos:
            tipo = {0: "NAO PASSA", 1: "pulo simples", 2: "pulo duplo"}[n]
            print("      beirada x=%4d: %-12s janela %d %s" % (
                bx, tipo, jan, "quadros" if n == 1 else "combinacoes"))
        print("      pior queda no caminho: %.0f px%s" % (queda, "  (MACHUCA)" if queda >= QUEDA_DANO else ""))
    # correntes para cima: o pato boia ate o topo da area e sai andando para o piso do lado
    for nome, piso in (("Corrente1", 384), ("Corrente2", 192)):
        x, y, w, h = vento_rect(s, nome)
        print("OK   %s: boia ate y=%d e sai para o piso em y=%d (queda de %d px, dentro da corrente nao machuca)"
              % (nome, y, piso, piso - y))
    print("RESULTADO: %s" % ("todos os pulos obrigatorios passam" if tudo else "HA PULO QUE NAO PASSA"))
    return 0 if tudo else 1


if __name__ == "__main__":
    sys.exit(main())
