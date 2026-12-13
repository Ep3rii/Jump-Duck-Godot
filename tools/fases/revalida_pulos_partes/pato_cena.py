"""O pato no mundo da cena: um passo = _step_alive de player.gd, com nado na superficie,
escada (sobe e desce degrau) e a queda que machuca."""
from alcance_pulo_partes.fisica import (GRAVIDADE, MAX_FALL, QUEDA_DANO, SPD_PLAYER, SPD_PULO,
                                        arredonda_godot)

SWIM_SPEED = 1.5
FLOAT_DEPTH = 6.0
DEGRAU_MAX = 4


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
        rx, ry = arredonda_godot(px), arredonda_godot(py)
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
                self.y = arredonda_godot(self.y) + h
                return

    def _move_y(self):
        if self.meet(self.x, self.y + self.spdv):
            self.y = arredonda_godot(self.y)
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
            self._passo_nadando(a, move, aperta)
            return
        self.nadando = False
        self.spdh = move * SPD_PLAYER
        estava = self.chao()
        self._move_x()
        self._desce_degrau(estava)
        if self.chao():
            self._pousa()
        else:
            self._cai()
        self.buffer = 6 if aperta else max(0, self.buffer - 1)
        if self.buffer > 0 and self.pulos > 0:
            self.spdv = SPD_PULO
            self.pulos -= 1
            self.buffer = 0
            self.fall = -1.0
        self._move_y()
        if move:
            self.xscale = move

    def _passo_nadando(self, agua, move, aperta):
        """Boia na superficie; o PULO sai da agua com 1 pulo sobrando."""
        self.agua = agua
        self.nadando = True
        self.fall = -1.0
        self.pulos = 2
        surf = agua[1] + FLOAT_DEPTH
        self.spdh = move * SWIM_SPEED
        self._move_x()
        if aperta:
            self.nadando = False
            self.spdv = SPD_PULO
            self.pulos = 1
        else:
            self.spdv = max(-1.5, min(1.5, surf - self.y))
        self._move_y()
        if move:
            self.xscale = move

    def _pousa(self):
        """No chao: a queda que comecou em self.fall machuca se passou de QUEDA_DANO."""
        if self.fall >= 0.0:
            if self.y - self.fall >= QUEDA_DANO:
                self.machucou = True
            self.fall = -1.0
        self.pulos = 2

    def _cai(self):
        if self.spdv >= 0.0 and self.fall < 0.0:
            self.fall = self.y
        self.spdv = min(self.spdv + GRAVIDADE, MAX_FALL)
