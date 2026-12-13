"""Pato do alcance_pulo com vento horizontal, contagem de queda e pedras que caem."""
from alcance_pulo_partes import fisica as ap_fisica

TREME = 30  # plataforma_cai.gd tempo_tremendo


class PatoVento(ap_fisica.Pato):
    """Pato com empurrao horizontal constante dentro de retangulos (rect, dx)."""

    def __init__(self, x, y, sol, spd, ventos):
        super().__init__(x, y, sol, spd)
        self.ventos = ventos
        self.pedra_t = {}
        self.cai_de = None
        self.pior_queda = 0.0

    def passo_v(self, move, aperta, pedras):
        """Um quadro; False se o pato ainda esta numa pedra quando ela despenca."""
        wx = self._vento_x()
        chao_antes = self.no_chao()
        # passo do alcance_pulo com o vento somado no spdh
        self.spdh = move * ap_fisica.SPD_PLAYER + wx
        self._move_x()
        if self.no_chao():
            self.pulos = 2
        else:
            self.spdv = min(self.spdv + ap_fisica.GRAVIDADE, ap_fisica.MAX_FALL)
        self._pula_se_apertou(aperta)
        self._move_y()
        if move != 0:
            self.xscale = move
        chao = self.no_chao()
        self._conta_queda(chao, chao_antes)
        return self._fora_das_pedras(chao, pedras)

    def _vento_x(self):
        m = self.mask(self.x, self.y)
        wx = 0.0
        for (vx, vy, vw, vh), dx in self.ventos:
            g = 24.0  # SOBRA
            if m[0] < vx + vw + g and vx - g < m[0] + m[2] and m[1] < vy + vh + g and vy - g < m[1] + m[3]:
                wx += dx
        return max(-0.7, min(0.7, wx))

    def _pula_se_apertou(self, aperta):
        self.buffer = ap_fisica.BUFFER if aperta else max(0, self.buffer - 1)
        if self.buffer <= 0 or self.pulos <= 0:
            return
        self.spdv = self.spd_pulo
        self.pulos -= 1
        self.buffer = 0
        self.pulou += 1
        self.cai_de = None

    def _conta_queda(self, chao, chao_antes):
        """Queda (o pulo duplo zera a contagem, como no player.gd)."""
        if not chao and chao_antes and self.spdv >= 0:
            self.cai_de = self.y
        if not chao and self.cai_de is None and self.spdv >= 0:
            self.cai_de = self.y
        if not chao:
            return
        if self.cai_de is not None:
            self.pior_queda = max(self.pior_queda, self.y - self.cai_de)
        self.cai_de = None

    def _fora_das_pedras(self, chao, pedras):
        """Pedras: o tempo conta desde o primeiro toque."""
        pe = (self.mask(self.x, self.y)[0], self.y, 15.0, 1.0)
        for nome, r in pedras.items():
            if nome in self.pedra_t:
                self.pedra_t[nome] += 1
            elif chao and ap_fisica.bate_estrito(pe, [r]):
                self.pedra_t[nome] = 0
        for nome, t in self.pedra_t.items():
            r = pedras[nome]
            if t >= TREME and chao and ap_fisica.bate_estrito(pe, [r]):
                return False  # ainda em cima quando ela despenca
        return True
