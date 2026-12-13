"""Leva os pontos do boneco de ave (unidades do desenho, meio do corpo em 0,0) para o quadro:
escala k, giro do boneco inteiro e a origem."""
import math

from revisao_02_inimigos_partes.geometria import gira_ponto


class MoldeAve:
    def __init__(self, k, giro, ox, oy):
        self.k, self.giro = k, giro
        self.ox, self.oy = ox, oy

    def ponto(self, p):
        q = gira_ponto((p[0] * self.k, p[1] * self.k), self.giro)
        return (q[0] + self.ox, q[1] + self.oy)

    def pontos(self, pts):
        return [self.ponto(p) for p in pts]

    def pinta(self, cv, x, y, cor, parte=None):
        """Pinta o pixel onde cai o ponto (x, y) do boneco."""
        q = self.ponto((x, y))
        cv.set(int(math.floor(q[0])), int(math.floor(q[1])), cor, parte)
