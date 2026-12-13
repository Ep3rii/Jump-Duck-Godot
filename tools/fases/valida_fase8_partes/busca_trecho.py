"""Busca dos apertos de pulo que levam o pato de um ponto a outro andando num sentido so."""
import copy
import itertools

from valida_fase8_partes.pato_vento import PatoVento


def trecho(sol, pedras, ventos, x0, y0, x1, sentido, spd, y_alvo, max_pulos=2):
    """Procura um jeito de ir de (x0, y0) ate passar x1 em pe no y_alvo, andando sempre no
    `sentido`. Devolve (ok, lista de vaos (x_beirada, pulos, janela_simples), pior_queda)."""
    busca = BuscaTrecho(pedras, y0, x1, sentido, y_alvo, max_pulos)
    p0 = PatoVento(x0, y0, sol, spd, ventos)
    p0.xscale = sentido
    ok, pf = busca.resolve(p0)
    return ok, busca.vaos, pf.pior_queda


class BuscaTrecho:
    def __init__(self, pedras, y0, x1, sentido, y_alvo, max_pulos):
        self.pedras = pedras
        self.y0 = y0
        self.x1 = x1
        self.sentido = sentido
        self.y_alvo = y_alvo
        self.max_pulos = max_pulos
        self.vaos = []

    def beirada(self, p):
        """No chao e o proximo passo sai do chao (beirada a frente em ate 40 px)?"""
        if not p.no_chao():
            return None
        for d in range(0, 40, 2):
            if not p.meet(p.x + self.sentido * d, p.y + 1.0):
                return d
        return None

    def anda(self, p, limite=1500):
        """Anda ate chegar (True), cair longe (False) ou parar perto de uma beirada (p)."""
        for _ in range(limite):
            if (p.x - self.x1) * self.sentido >= 0 and p.no_chao() and abs(p.y - self.y_alvo) < 0.5:
                return True
            d = self.beirada(p)
            if d is not None and d <= 30:
                return p
            if not p.passo_v(self.sentido, False, self.pedras):
                return False
            if p.y > self.y0 + 260:
                return False
        return False

    def tenta_pulo(self, base, j, k):
        """Da base, anda j quadros e pula; k = quadros ate o 2o pulo (None = so o simples).
        Devolve o pato pousado alem da beirada, ou None."""
        p = copy.deepcopy(base)
        bx = p.x
        for q in range(j):
            if not p.passo_v(self.sentido, False, self.pedras):
                return None
        if not p.no_chao():
            return None
        if not p.passo_v(self.sentido, True, self.pedras):
            return None
        if not self._voa_ate_pousar(p, k):
            return None
        if (p.x - bx) * self.sentido < 24:
            return None  # pousou antes da beirada (nao atravessou)
        return p

    def _voa_ate_pousar(self, p, k):
        """Segue no ar (2o pulo no quadro k) ate pousar; False se falha, cai longe ou demora."""
        q = 0
        while True:
            q += 1
            if not p.passo_v(self.sentido, k is not None and q == k, self.pedras):
                return False
            if p.no_chao():
                return True
            if p.y > self.y0 + 260 or q > 300:
                return False

    def resolve(self, p, prof=0):
        r = self.anda(p)
        if r is True:
            return True, p
        if r is False or prof > 12:
            return False, p
        p = r
        janela = [j for j in range(0, 16) if self._serve(self.tenta_pulo(p, j, None), prof)]
        if janela:
            self.vaos.append((round(p.x), 1, len(janela)))
            t = self.tenta_pulo(p, janela[len(janela) // 2], None)
            return self.resolve(t, prof + 1)
        if self.max_pulos >= 2:
            boas = [(j, k) for j, k in itertools.product(range(0, 16), range(2, 40))
                    if self._serve(self.tenta_pulo(p, j, k), prof)]
            if boas:
                self.vaos.append((round(p.x), 2, len(boas)))
                j, k = boas[len(boas) // 2]
                return self.resolve(self.tenta_pulo(p, j, k), prof + 1)
        self.vaos.append((round(p.x), 0, 0))
        return False, p

    def _serve(self, t, prof):
        return t is not None and self._segue(t, prof)

    def _segue(self, t, prof):
        """O pouso leva adiante (nao volta para a mesma beirada nem fica preso)?"""
        return abs(t.y - self.y_alvo) < 200 and t.y <= self.y0 + 16 * 3
