"""Giro do corpo inteiro do gaviao chefe em volta de G_PIVO (mergulho, investida, rodopio):
leva pontos do desenho de origem para o quadro e de volta."""
import math

from chefes_partes.gaviao_cores import G_PIVO


class GiroDoCorpo:
    def __init__(self, rot, giro):
        a = math.radians(rot)
        self.c, self.s = math.cos(a), math.sin(a)
        self.cx, self.cy = G_PIVO
        self.giro = giro
        self.girado = rot != 0 or tuple(giro) != (0, 0)

    def ida(self, x, y):
        """Ponto do desenho de origem -> ponto do quadro."""
        rx, ry = x - self.cx, y - self.cy
        c, s = self.c, self.s
        return self.cx + rx * c - ry * s + self.giro[0], self.cy + rx * s + ry * c + self.giro[1]

    def volta(self, x, y):
        """Ponto do quadro -> ponto do desenho de origem."""
        rx, ry = x - self.cx - self.giro[0], y - self.cy - self.giro[1]
        c, s = self.c, self.s
        return self.cx + rx * c + ry * s, self.cy - rx * s + ry * c

    def px_ida(self, x, y):
        """Pixel do desenho de origem -> pixel do quadro."""
        fx, fy = self.ida(x + 0.5, y + 0.5)
        return int(math.floor(fx)), int(math.floor(fy))

    def vetor(self, v):
        """Direcao (sem deslocamento) girada."""
        c, s = self.c, self.s
        return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)
