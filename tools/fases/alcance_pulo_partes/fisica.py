"""Fisica do pato portada de scripts/jogador/player.gd (_step_alive, _move_x, _move_y, _mask,
buffer de pulo, pulo duplo) num mundo de retangulos solidos. Ver a docstring de alcance_pulo.py."""

T = 16
GRAVIDADE = 0.25        # player/corpo_pato.gd GRAVIDADE
SPD_PULO = -3.75        # player/corpo_pato.gd SPD_PULO (atual)
SPD_PULO_ANTIGO = -4.0  # antes do pedido 2026-11-28d
SPD_PLAYER = 2.0        # player/corpo_pato.gd SPD_ANDANDO (nao ha corrida)
MAX_FALL = 6.0          # player/corpo_pato.gd QUEDA_MAX
BUFFER = 6              # quadros do buffer de pulo
QUIQUE = 0.8            # quique do pisao = spd_pulo * 0.8 (player/dano_pato.gd QUIQUE_DO_PISAO)
QUEDA_DANO = 96         # player/andar_pular_pato.gd FALL_DAMAGE_HEIGHT
PICO_QUADROS = 8        # player/corpo_pato.gd PICO_QUADROS (pausa no pico com PULO segurado)
PICO_ANDAR = 0.5        # player/corpo_pato.gd PICO_ANDAR (anda a metade na pausa)


def bate_estrito(r, solidos):
    """Rect2.intersects estrito: r e cada solido sao (x, y, w, h)."""
    x, y, w, h = r
    for sx, sy, sw, sh in solidos:
        if x < sx + sw and sx < x + w and y < sy + sh and sy < y + h:
            return True
    return False


def arredonda_godot(v):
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
        self.pico = 0  # quadros que faltam da pausa no pico

    def mask(self, px, py):
        rx, ry = arredonda_godot(px), arredonda_godot(py)
        if self.xscale >= 0:
            return (rx - 7.0, ry - 15.0, 15.0, 15.0)
        return (rx - 8.0, ry - 15.0, 15.0, 15.0)

    def meet(self, px, py):
        return bate_estrito(self.mask(px, py), self.sol)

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
            self.y = arredonda_godot(self.y)
            s = 1.0 if self.spdv > 0 else -1.0
            guard = 0
            while not self.meet(self.x, self.y + s) and guard < 256:
                self.y += s
                guard += 1
            self.spdv = 0.0
        self.y += self.spdv

    def _cair_com_pico(self):
        """CorpoPato.cair_com_pico com o PULO segurado (o maior alcance): parado PICO_QUADROS."""
        if self.pico > 0 and self.spdv == 0.0:
            self.pico -= 1
            return
        self.pico = 0
        subia = self.spdv < 0.0
        self.spdv = min(self.spdv + GRAVIDADE, MAX_FALL)
        if subia and self.spdv >= 0.0:
            self.spdv = 0.0
            self.pico = PICO_QUADROS

    def passo(self, move, aperta):
        """Um _physics_process de _step_alive (move -1/0/1, aperta = just_pressed do PULO)."""
        self.spdh = move * SPD_PLAYER * (PICO_ANDAR if self.pico > 0 else 1.0)
        self._move_x()
        if self.no_chao():
            self.pulos = 2
            self.pico = 0
        else:
            self._cair_com_pico()
        self.buffer = BUFFER if aperta else max(0, self.buffer - 1)
        if self.buffer > 0 and self.pulos > 0:
            self.spdv = self.spd_pulo
            self.pulos -= 1
            self.buffer = 0
            self.pulou += 1
        self._move_y()
        if move != 0:
            self.xscale = move
