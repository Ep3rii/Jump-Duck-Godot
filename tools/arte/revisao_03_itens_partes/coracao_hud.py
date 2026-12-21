"""Coracao do HUD: ganhar (enche de baixo para cima) e pulsar (ultima vida, laco). Comeca e
termina nos desenhos do coracao.png (cheio = quadro 0, vazio = 1)."""
from revisao_03_itens_partes.coracao_batida import batida
from revisao_03_itens_partes.cores import AMAR, BRANCO, CONT, VERM_L
from revisao_03_itens_partes.quadros import copia, cruz, png_quadros
from torre_rei_partes.mascaras import V4, vazio

# celula da tira coracao_hud.png (HudCoracoesUi.CELULA): o coracao de 16x16 com folga
CELULA_W, CELULA_H, FOLGA_X = 20, 24, 2


def coracao_base(arte):
    """O coracao do HUD (coracao.png: 0 cheio, 1 vazio), o estado parado."""
    cheio, oco = png_quadros(arte, "coracao")[:2]
    miolo = {(x, y) for y in range(16) for x in range(16) if cheio[y][x] not in (None, CONT)}
    return cheio, oco, miolo


def coracao_ganhar(arte):
    cheio, oco, miolo = coracao_base(arte)
    ys = sorted({y for (_, y) in miolo})
    y0, y1 = ys[0], ys[-1]
    qs = [copia(oco)]
    for i in range(1, 12):                     # 11 niveis, de baixo para cima
        nivel = y1 + 1 - round(i * (y1 - y0 + 1) / 11.0)
        qs.append(_enchendo(cheio, oco, miolo, nivel, i))
    qd = copia(cheio)                          # flash
    for (x, y) in miolo:
        qd[y][x] = BRANCO if (x + y) % 5 else VERM_L
    qs.append(qd)
    qd = copia(cheio)                          # flash apagando de fora para dentro
    for (x, y) in miolo:
        if all((x + dx, y + dy) in miolo for dx, dy in V4):
            qd[y][x] = VERM_L
    qs.append(qd)
    qd = copia(cheio)                          # faisca no vao de cima
    cruz(qd, 7, 1, 1, BRANCO, AMAR, so_vazio=True)
    cruz(qd, 2, 1, 0, BRANCO, so_vazio=True)
    qs.append(qd)
    qs.append(copia(cheio))
    return na_celula(qs)


def _enchendo(cheio, oco, miolo, nivel, i):
    qd = copia(oco)
    for (x, y) in miolo:
        if y >= nivel:
            qd[y][x] = cheio[y][x]
    for (x, y) in miolo:                       # superficie com onda andando
        if y == nivel:
            qd[y][x] = VERM_L if (x + i) % 4 else BRANCO
    return qd


def coracao_pulsar(arte):
    """Ultima vida: batida dupla e pausa, em laco (coracao_batida.py)."""
    return na_celula(batida(coracao_base(arte)[0]))


def na_celula(quadros):
    """Quadros de 16x16 na celula da tira, com a folga em que as metades caem inteiras."""
    return [encaixa(qd) for qd in quadros]


def encaixa(qd):
    celula = vazio(CELULA_W, CELULA_H)
    for y, linha in enumerate(qd):
        celula[y][FOLGA_X:FOLGA_X + 16] = linha
    return celula
