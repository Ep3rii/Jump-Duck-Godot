"""Coracao do HUD: ganhar (enche de baixo para cima) e pulsar (ultima vida, laco). Comeca e
termina nos desenhos do coracao.png (cheio = quadro 0, vazio = 1)."""
from revisao_03_itens_partes.coracao_forma import coracao_pinta
from revisao_03_itens_partes.cores import AMAR, BRANCO, CONT, VERM, VERM_L, VERM_S, VERM_V
from revisao_03_itens_partes.quadros import copia, cruz, png_quadros
from torre_rei_partes.mascaras import V4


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
    return qs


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
    """Ultima vida: batida dupla (encolhe 1 px por quadro ate 12 px e volta) com o miolo
    acendendo, e a pausa com um reflexo descendo. Comeca e termina no coracao cheio."""
    cheio, oco, miolo = coracao_base(arte)
    qs = [copia(cheio)]
    acende = (VERM_L, VERM_V, VERM)
    for (W, H, var, cores) in ((14, 12, 0, None), (12, 11, 2, acende), (14, 13, 1, acende)):
        qs.append(coracao_pinta(W, H, (16 - W) // 2, 15 - H - (1 if W < 14 else 0) + 1,
                                variante=var, cores=cores or (VERM_L, VERM, VERM_S)))
    qd = copia(cheio)                          # volta cheio, ainda aceso
    for (x, y) in miolo:
        if qd[y][x] == VERM:
            qd[y][x] = VERM_V
    qs.append(qd)
    for (W, H, var, cores) in ((14, 12, 3, acende), (13, 11, 1, acende)):
        qs.append(coracao_pinta(W, H, (16 - W) // 2, 15 - H, variante=var, cores=cores))
    qd = copia(cheio)                          # assentando: so a borda de cima ainda acesa
    for (x, y) in miolo:
        if qd[y][x] == VERM and (x, y - 1) not in miolo:
            qd[y][x] = VERM_L
    qs.append(qd)
    for i in range(8):                         # pausa: reflexo atravessando
        qs.append(_reflexo_cheio(cheio, miolo, 5 + i * 2))
    return qs


def _reflexo_cheio(cheio, miolo, k):
    qd = copia(cheio)
    for (x, y) in miolo:
        if k <= x + y <= k + 1 and qd[y][x] == VERM:
            qd[y][x] = VERM_L if x + y == k + 1 else BRANCO
    return qd
