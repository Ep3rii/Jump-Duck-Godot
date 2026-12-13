"""Corpo do jacare gigante desenhado por partes (cauda, corpo, cristas, patas, cabeca e a
bochecha da dor de dente), antes do contorno."""
import math

from chefes_partes.jacare_cores import (BARRIGA, BOCA_ESC, BOCHECHA, BOCHECHA_ESC, JG_BARRIGA,
                                        JG_CABECA, JG_W, VERDE, VERDE_ESC, VERDE_L)

CRISTAS = (6, 12, 18, 24, 30, 36, 42, 48)
CRISTA_ALTURA = {6: -10, 12: -12, 18: -14}  # linha do topo (- B); as outras ficam em B - 15


def cauda_e_corpo(d, o, dano):
    """Cauda grossa e longa que afina em 4 degraus (so a ponta ondula o px); corpo alto e
    comprido; cristas de 3x2 com o bico de 1 px (o miolo verde fica a mostra)."""
    B = JG_BARRIGA
    H = JG_W - JG_CABECA
    d.rect(0, B - 6 + o, 7, 3, VERDE, "corpo")
    d.rect(5, B - 8, 8, 6, VERDE, "corpo")
    d.rect(11, B - 10, 8, 9, VERDE, "corpo")
    d.rect(17, B - 12, 8, 11, VERDE, "corpo")
    d.rect(22, B - 13, H + 3 - 22, 13, VERDE, "corpo")
    d.apaga([(22, B - 13), (22, B - 1)])
    quebradas = (24, 36) if dano >= 4 else ()
    for cx in CRISTAS:
        y0 = B + CRISTA_ALTURA.get(cx, -15)
        if cx == 12 and dano >= 2:  # crista lascada: so o toco de 1 px
            d.rect(cx, y0 + 1, 2, 1, VERDE, "corpo")
            continue
        d.rect(cx, y0, 3, 2, VERDE, "corpo")
        if cx not in quebradas:
            d.rect(cx + 1, y0 - 1, 1, 1, VERDE, "corpo")


def patas(d, fase, nado, salto):
    """Patas (miolo verde): nadando remam; no salto esticadas (frente para a frente, tras para
    tras); na mordida e na dor paradas."""
    B = JG_BARRIGA
    H = JG_W - JG_CABECA
    passo = int(round(math.cos(fase)))
    if salto:
        d.rect(16, B - 3, 7, 3, VERDE, "pata")     # pata de tras esticada para tras
        d.rect(H - 1, B - 2, 7, 3, VERDE, "pata")  # pata da frente esticada para a frente
        return
    p = passo if nado else 0
    d.rect(24 - p, B - 2, 6, 4, VERDE, "pata")
    d.rect(H - 7 + p, B - 2, 6, 4, VERDE, "pata")


def cabeca(d, Bh, k):
    """Cranio alto com a bossa do olho, focinho comprido ate a borda; a maxila sobe k px quando
    a boca abre, a mandibula fica parada e a nuca liga as duas. O vao da boca aberta fica vazio
    aqui (o contorno vira labio dos dois lados) e e preenchido depois por boca_aberta. Depois a
    barriga creme e a luz de cima."""
    B = JG_BARRIGA
    H = JG_W - JG_CABECA
    d.rect(H, Bh - 15 - k, 10, 8, VERDE, "cabeca")                # cranio
    d.rect(H + 2, Bh - 17 - k, 6, 3, VERDE, "cabeca")             # bossa do olho
    d.rect(H + 9, Bh - 12 - k, JG_W - H - 9, 4, VERDE, "cabeca")  # focinho
    d.rect(JG_W - 5, Bh - 13 - k, 3, 1, VERDE, "cabeca")          # narina
    d.rect(H, Bh - 8 - k, 4, k + 2, VERDE, "cabeca")              # nuca / dobradica
    d.rect(H, Bh - 7, JG_W - H, 6 + B - Bh, VERDE, "cabeca")      # mandibula (Bh-7 .. B-2)
    d.rect(23, B - 4, H + 1 - 23, 3, BARRIGA, None, so=["corpo"])
    d.rect(H + 1, B - 4, JG_W - H - 2, 2, BARRIGA, None, so=["cabeca"])
    d.luz("corpo", VERDE_L, dx=0, dy=2)
    d.luz("cabeca", VERDE_L, dx=0, dy=2)


def bochecha(d, i):
    """Bochecha inchada da dor de dente: bolota de cantos cortados com contorno proprio; pulsa
    1 px (desenhada depois da luz, para a cabeca nao ganhar faixa clara embaixo dela). Devolve
    o canto de cima (para o brilho)."""
    B = JG_BARRIGA
    H = JG_W - JG_CABECA
    grande = i % 8 < 4
    bx0, by0, bl = (H, B - 10, 7) if grande else (H + 1, B - 9, 6)
    d.rect(bx0, by0, bl, bl, BOCHECHA, "bochecha")
    for cx, cy in ((bx0, by0), (bx0 + bl - 1, by0), (bx0, by0 + bl - 1), (bx0 + bl - 1, by0 + bl - 1)):
        d.rect(cx, cy, 1, 1, VERDE, "cabeca")
    return bx0, by0


def contorno_do_corpo(d):
    d.contorno({"corpo": VERDE_ESC, "cabeca": VERDE_ESC, "pata": VERDE_ESC, "boca": BOCA_ESC,
                "bochecha": BOCHECHA_ESC},
               juntas=[("cabeca", "boca"), ("bochecha", "cabeca"), ("bochecha", "corpo")])
