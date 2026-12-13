"""Mapa de tiles de uma camada, montado com funcoes (chao, degraus, lances finos, tapete)."""
import base64
import itertools
import struct

from gerar_partes.tiles import (CHEIO, FINO_PATAMAR, FINO_SOBE_DIR, FINO_SOBE_ESQ, SOBE_DIR, SOBE_ESQ,
                               TAPETE_DIR, TAPETE_ESQ, TAPETE_LISO, TAPETE_MEIO)


class Mapa:
    def __init__(self, cols, rows):
        self.cols, self.rows = cols, rows
        self.cells = {}

    def bloco(self, x0, y0, x1, y1, t=CHEIO):
        """Retangulo de celulas (inclusive)."""
        for y, x in itertools.product(range(y0, y1 + 1), range(x0, x1 + 1)):
            if 0 <= x < self.cols and 0 <= y < self.rows:
                self.cells[(x, y)] = t

    def vazio(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.cells.pop((x, y), None)

    def chao(self, x0, x1, topo):
        """Chao com a superficie na linha 'topo' (solido de topo ate o fundo)."""
        self.bloco(x0, topo, x1, self.rows - 1)

    def escada_sobe(self, x, base, n):
        """n degraus subindo para a direita a partir do chao 'base' (superficie). Depois da
        escada o chao fica em base - n (coloque o patamar a partir da coluna x + n)."""
        for i in range(n):
            self.cells[(x + i, base - 1 - i)] = SOBE_DIR
            self.bloco(x + i, base - i, x + i, self.rows - 1)

    def escada_desce(self, x, topo, n):
        """n degraus descendo para a direita a partir do patamar 'topo' ate topo + n."""
        for i in range(n):
            self.cells[(x + i, topo + i)] = SOBE_ESQ
            self.bloco(x + i, topo + i + 1, x + i, self.rows - 1)

    def lance(self, x, base, n, sobe):
        """Lance de n degraus FINOS (linha 10) com o pe no chao/patamar de superficie 'base'
        na coluna x: sobe = 1 vai para a direita (celulas (x+k, base-1-k)), sobe = -1 para a
        esquerda ((x-k, base-1-k)). A celula (x, base) tem de ser chao ou patamar (o degrau mais
        baixo fica 4 px acima dela). Termina na linha base - n, coluna x + (n-1)*sobe: o patamar
        de cima vai ao lado (coluna x + n*sobe, linha base - n). Devolve essa celula."""
        t = FINO_SOBE_DIR if sobe > 0 else FINO_SOBE_ESQ
        for k in range(n):
            self.cells[(x + k * sobe, base - 1 - k)] = t
        return (x + n * sobe, base - n)

    def patamar(self, x0, x1, linha):
        """Patamar FINO (laje de 4 px no topo da celula) nas colunas x0..x1 da linha."""
        for x in range(x0, x1 + 1):
            self.cells[(x, linha)] = FINO_PATAMAR

    def tapete(self, x0, x1, linha, ponta_esq=True, ponta_dir=True):
        """Piso com tapete embutido (linha 11 do tileset) na linha de topo do chao, colunas
        x0..x1 (o chao ja tem de estar la; o tapete troca os blocos de topo). As pontas emendam
        com piso comum; sem ponta (tapete saindo da sala, fim de fase) o meio vai ate x1."""
        for x in range(x0, x1 + 1):
            assert (x, linha) in self.cells, "tapete sem chao em (%d, %d)" % (x, linha)
            if x == x0 and ponta_esq:
                t = TAPETE_ESQ
            elif x == x1 and ponta_dir:
                t = TAPETE_DIR
            else:
                t = TAPETE_LISO if x % 5 == 3 else TAPETE_MEIO
            self.cells[(x, linha)] = t

    def moldura(self, teto=2):
        """Teto de 'teto' linhas e paredes nas pontas."""
        self.bloco(0, 0, self.cols - 1, teto - 1)
        self.bloco(0, 0, 0, self.rows - 1)
        self.bloco(self.cols - 1, 0, self.cols - 1, self.rows - 1)

    def dados(self):
        b = bytearray(struct.pack("<H", 0))
        for (x, y), (ax, ay) in sorted(self.cells.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            b += struct.pack("<hhHHHH", x, y, 0, ax, ay, 0)
        return base64.b64encode(bytes(b)).decode()
