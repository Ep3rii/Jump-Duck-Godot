"""Alcance do pulo do pato: porte fiel da fisica de scripts/jogador/player.gd (_step_alive, _move_x,
_move_y, _mask, buffer de pulo, pulo duplo) num mundo de blocos de 16 px, para os geradores
de fase revalidarem os pulos obrigatorios sem abrir o Godot.

Uso:
    python tools/fases/alcance_pulo.py            # tabela com o pulo atual (SPD_PULO)
    python tools/fases/alcance_pulo.py --antigo   # tabela com o pulo antigo (-4.0)
    python tools/fases/alcance_pulo.py --compara  # as duas lado a lado
    python tools/fases/alcance_pulo.py --arco     # desenha o arco do pulo simples e do duplo

Como modulo (outros scripts de tools/fases):
    import alcance_pulo as ap
    ap.altura_simples()          # px que o pe sobe no pulo simples
    ap.altura_dupla()            # px que o pe sobe com o 2o pulo no melhor quadro
    ap.vao_max(queda_blocos, pulos)   # maior vao (px) atravessado caindo/subindo N blocos
    ap.sobe(n_blocos, pulos)     # True se da para subir N blocos encostado na parede

Fisica portada (60 passos por segundo, um passo = um _physics_process):
  1. spdh = move * SPD_PLAYER (2 px/quadro; o pato NAO tem corrida: andar = correr);
  2. _move_x: se a mascara na posicao nova bate num solido, encosta pixel a pixel e zera spdh;
  3. no chao (mascara 1 px abaixo bate): pulos = 2; no ar: spdv = min(spdv + 0.25, 6);
  4. buffer de pulo: apertar poe 6 quadros; com buffer > 0 e pulos > 0: spdv = SPD_PULO, pulos -1
     (sair andando da beirada NAO gasta pulo: ainda ha 2 no ar);
  5. _move_y: se bate, arredonda o y, encosta pixel a pixel e zera spdv; senao y += spdv.
  Mascara: Rect2(round(x) - 7, round(y) - 15, 15, 15) olhando para a direita (pe = y), e a
  intersecao e estrita (encostar a borda nao conta), igual ao Rect2.intersects do Godot.
Fora do porte: escadas diagonais (_sobe_degrau), degraus finos, vento, agua, cipo e caixas.
O quique do pisao e SPD_PULO * 0.8; pular da agua e do cipo usa SPD_PULO (com 1 pulo sobrando).
"""
import argparse
import sys

T = 16
GRAVIDADE = 0.25        # player/corpo_pato.gd GRAVIDADE
SPD_PULO = -3.75        # player/corpo_pato.gd SPD_PULO (atual)
SPD_PULO_ANTIGO = -4.0  # antes do pedido 2026-11-28d
SPD_PLAYER = 2.0        # player/corpo_pato.gd SPD_ANDANDO (nao ha corrida)
MAX_FALL = 6.0          # player/corpo_pato.gd QUEDA_MAX
BUFFER = 6              # quadros do buffer de pulo
QUIQUE = 0.8            # quique do pisao = spd_pulo * 0.8 (player/dano_pato.gd QUIQUE_DO_PISAO)
QUEDA_DANO = 96         # player/andar_pular_pato.gd FALL_DAMAGE_HEIGHT


def _bate(r, solidos):
    """Rect2.intersects estrito: r e cada solido sao (x, y, w, h)."""
    x, y, w, h = r
    for sx, sy, sw, sh in solidos:
        if x < sx + sw and sx < x + w and y < sy + sh and sy < y + h:
            return True
    return False


def _rnd(v):
    """roundf do Godot (meio para longe do zero)."""
    return float(int(v + 0.5)) if v >= 0 else -float(int(-v + 0.5))


class Pato:
    def __init__(self, x, y, solidos, spd_pulo=None):
        self.x = float(x)
        self.y = float(y)
        self.spdh = 0.0
        self.spdv = 0.0
        self.pulos = 2
        self.buffer = 0
        self.xscale = 1
        self.sol = solidos
        self.spd_pulo = SPD_PULO if spd_pulo is None else spd_pulo
        self.pulou = 0  # pulos que sairam de fato

    def mask(self, px, py):
        rx, ry = _rnd(px), _rnd(py)
        if self.xscale >= 0:
            return (rx - 7.0, ry - 15.0, 15.0, 15.0)
        return (rx - 8.0, ry - 15.0, 15.0, 15.0)

    def meet(self, px, py):
        return _bate(self.mask(px, py), self.sol)

    def no_chao(self):
        return self.meet(self.x, self.y + 1.0)

    def _move_x(self):
        if self.spdh != 0.0 and self.meet(self.x + self.spdh, self.y):
            s = 1.0 if self.spdh > 0 else -1.0
            guard = 0
            while not self.meet(self.x + s, self.y) and guard < 256:
                self.x += s
                guard += 1
            self.spdh = 0.0
        self.x += self.spdh

    def _move_y(self):
        if self.meet(self.x, self.y + self.spdv):
            self.y = _rnd(self.y)
            s = 1.0 if self.spdv > 0 else -1.0
            guard = 0
            while not self.meet(self.x, self.y + s) and guard < 256:
                self.y += s
                guard += 1
            self.spdv = 0.0
        self.y += self.spdv

    def passo(self, move, aperta):
        """Um _physics_process de _step_alive (move -1/0/1, aperta = just_pressed do PULO)."""
        self.spdh = move * SPD_PLAYER
        self._move_x()
        if self.no_chao():
            self.pulos = 2
        else:
            self.spdv = min(self.spdv + GRAVIDADE, MAX_FALL)
        self.buffer = BUFFER if aperta else max(0, self.buffer - 1)
        if self.buffer > 0 and self.pulos > 0:
            self.spdv = self.spd_pulo
            self.pulos -= 1
            self.buffer = 0
            self.pulou += 1
        self._move_y()
        if move != 0:
            self.xscale = move


# ------------------------------------------------------------------ medidas
CHAO_LONGE = (-4000.0, 0.0, 8000.0, 64.0)  # chao plano com topo em y = 0


def _rodar(p, comandos, quadros, parar=None):
    """comandos: funcao(quadro) -> (move, aperta). Devolve lista de (x, y) por quadro."""
    rastro = []
    for q in range(quadros):
        m, a = comandos(q)
        p.passo(m, a)
        rastro.append((p.x, p.y))
        if parar is not None and parar(p, q):
            break
    return rastro


def altura_simples(spd=None):
    p = Pato(0, 0, [CHAO_LONGE], spd)
    r = _rodar(p, lambda q: (0, q == 0), 120)
    return -min(y for _, y in r)


def altura_dupla(spd=None):
    """Melhor quadro para o 2o pulo (o mais alto que o pe chega) -> (altura, quadro)."""
    melhor = (0.0, 0)
    for k in range(1, 60):
        p = Pato(0, 0, [CHAO_LONGE], spd)
        r = _rodar(p, lambda q, k=k: (0, q == 0 or q == k), 200)
        h = -min(y for _, y in r)
        if h > melhor[0]:
            melhor = (h, k)
    return melhor


def tempo_no_ar(spd=None):
    p = Pato(0, 0, [CHAO_LONGE], spd)
    q = 0
    p.passo(0, True)
    q += 1
    while not p.no_chao() and q < 400:
        p.passo(0, False)
        q += 1
    return q


def _mundo_vao(gap, queda):
    """Chao da esquerda ate x = 0 (topo y = 0); outro chao a partir de x = gap, com topo em
    y = queda * 16 (queda negativa = subir). O da direita vai bem para baixo (parede)."""
    esq = (-4000.0, 0.0, 4000.0, 400.0)
    topo = queda * T
    dir_ = (float(gap), float(topo), 4000.0, 400.0 - topo + 200.0)
    return [esq, dir_], topo


def _tenta(gap, queda, js, spd):
    """Anda para a direita desde x = -40; aperta PULO nos quadros js. True se pousa no chao
    da direita."""
    sol, topo = _mundo_vao(gap, queda)
    p = Pato(-40, 0, sol, spd)
    for q in range(400):
        p.passo(1, q in js)
        if p.no_chao() and abs(p.y - topo) < 0.01 and p.x + 8.0 > gap:
            return True  # em pe no chao da direita (a mascara passa da beirada dele)
        if p.y > topo + 4 * T or p.y > 300:
            return False
    return False


# quadro em que o pato, andando desde x = -40, sai da beirada (mascara deixa o chao em x = 0)
_BEIRADA = 23


def _consegue(gap, queda, pulos, spd):
    js_range = range(_BEIRADA - 25, _BEIRADA + 30)
    if pulos == 0:
        return _tenta(gap, queda, set(), spd)
    if pulos == 1:
        return any(_tenta(gap, queda, {j}, spd) for j in js_range)
    for j in js_range:
        for k in range(j + 1, j + 60):
            if _tenta(gap, queda, {j, k}, spd):
                return True
    return False


def vao_max(queda, pulos, spd=None, limite=320):
    """Maior vao em px (entre a beirada e o chao do outro lado) atravessado andando para a
    direita, caindo `queda` blocos (negativo = subir), apertando PULO `pulos` vezes (0 = so
    sair andando). -1 = impossivel. Busca binaria (alcance e monotono no vao)."""
    if not _consegue(0, queda, pulos, spd):
        return -1
    lo, hi = 0, limite
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if _consegue(mid, queda, pulos, spd):
            lo = mid
        else:
            hi = mid - 1
    return lo


def sobe(n, pulos, spd=None):
    """Sobe N blocos encostado na parede (vao 0)?"""
    return _consegue(0, -n, pulos, spd)


# ------------------------------------------------------------------ saida
def _blocos(px):
    return "impossivel" if px < 0 else "%3d px = %d blocos" % (px, px // T)


def tabela(spd, titulo):
    hs = altura_simples(spd)
    hd, kd = altura_dupla(spd)
    print("== %s (spd_pulo %.2f, gravidade %.2f, %.1f px/quadro) ==" % (
        titulo, spd, GRAVIDADE, SPD_PLAYER))
    print("pulo simples: o pe sobe %.2f px (%d quadros no ar ate pousar no mesmo nivel)" % (
        hs, tempo_no_ar(spd)))
    print("pulo duplo:   o pe sobe %.2f px (2o pulo %d quadros depois do 1o)" % (hd, kd))
    print("duplo apos correr: %.2f px (nao ha corrida: a velocidade nao muda a altura)" % hd)
    print("quique do pisao: spdv %.2f -> sobe %.2f px" % (
        spd * QUIQUE, _altura_v(spd * QUIQUE)))
    print("vao maximo andando (= correndo) para a direita, beirada ate o chao do outro lado:")
    for queda in (0, 1, 2, 3):
        print("  cair %d bloco(s): sem pular %s | simples %s | duplo %s" % (
            queda, _blocos(vao_max(queda, 0, spd)), _blocos(vao_max(queda, 1, spd)),
            _blocos(vao_max(queda, 2, spd))))
    print("subir N blocos (encostado = vao 0; vao maximo com o duplo):")
    for n in range(1, 6):
        print("  subir %d: simples %-3s duplo %-3s | vao max simples %s | duplo %s" % (
            n, "sim" if sobe(n, 1, spd) else "nao", "sim" if sobe(n, 2, spd) else "nao",
            _blocos(vao_max(-n, 1, spd)), _blocos(vao_max(-n, 2, spd))))


def _altura_v(v0):
    h, v = 0.0, v0
    while v < 0:
        h -= v
        v += GRAVIDADE
    return h


def arco(spd):
    """ASCII: o pe do pato pulando parado (S = simples) e com o duplo no melhor quadro (D)."""
    hd, kd = altura_dupla(spd)
    p1 = Pato(0, 0, [CHAO_LONGE], spd)
    r1 = _rodar(p1, lambda q: (1, q == 0), 80, lambda p, q: q > 0 and p.no_chao())
    p2 = Pato(0, 0, [CHAO_LONGE], spd)
    r2 = _rodar(p2, lambda q: (1, q == 0 or q == kd), 120, lambda p, q: q > 0 and p.no_chao())
    alto = int(hd) // 4 + 2
    larg = int(max(x for x, _ in r2)) // 4 + 2
    tela = [[" "] * larg for _ in range(alto)]
    for (rr, c) in ((r2, "D"), (r1, "S")):
        for x, y in rr:
            cx, cy = int(x) // 4, alto - 1 - int(-y) // 4
            if 0 <= cx < larg and 0 <= cy < alto:
                tela[cy][cx] = c
    print("arco (1 caractere = 4 px; linha de baixo = chao; pato andando para a direita):")
    for i, linha in enumerate(tela):
        h = (alto - 1 - i) * 4
        print("%3d |%s" % (h, "".join(linha)))
    print("    +" + "-" * larg)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--antigo", action="store_true", help="usa o pulo antigo (-4.0)")
    ap.add_argument("--compara", action="store_true", help="atual e antigo")
    ap.add_argument("--arco", action="store_true", help="desenha o arco do pulo")
    a = ap.parse_args()
    lista = [(SPD_PULO, "ATUAL")]
    if a.antigo:
        lista = [(SPD_PULO_ANTIGO, "ANTIGO")]
    if a.compara:
        lista = [(SPD_PULO, "ATUAL"), (SPD_PULO_ANTIGO, "ANTIGO")]
    for spd, nome in lista:
        tabela(spd, nome)
        if a.arco:
            arco(spd)
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
