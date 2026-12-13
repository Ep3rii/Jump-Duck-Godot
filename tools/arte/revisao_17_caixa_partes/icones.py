"""Icones animados de 16 quadros: seta para CIMA (aperte CIMA para ler) e setinha para BAIXO
(avancar a fala), cada um pulando e com um brilho correndo pela seta."""
from revisao_17_caixa_partes.cores import AMAR, AMAR_L, BRANCO, CINZA_L, N, PRETO
from revisao_17_caixa_partes.grade import cheios_da_forma, img, put, vazio

SETA_CIMA = ["...X...",
             "..XXX..",
             ".XXXXX.",
             "XXXXXXX",
             "..XXX..",
             "..XXX.."]
SETA_BAIXO = ["XXXXX",
              ".XXX.",
              "..X.."]
VIZINHOS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _icone(forma, w, h, f, bob, cor, cor_sombra, brilho, caminho):
    q = vazio(w, h)
    fw, fh = len(forma[0]), len(forma)
    ox = (w - fw - 2) // 2 + 1
    oy = 1 + bob
    cheios = cheios_da_forma(forma)
    for x, y in cheios:
        for ddx, ddy in VIZINHOS_4:
            put(q, ox + x + ddx, oy + y + ddy, PRETO)
    for x, y in cheios:
        put(q, ox + x, oy + y, cor_sombra if y == fh - 1 or (forma is SETA_CIMA and x >= 4 and y >= 3)
            else cor)
    for k in caminho[f]:
        x, y = cheios[k]
        put(q, ox + x, oy + y, brilho)
    return q


def icone_ler():
    w, h = 9, 10
    # pulo de 1 px (sobe rapido, desce devagar) e brilho correndo pela seta, de baixo para cima
    bob = [1, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    cheios = cheios_da_forma(SETA_CIMA)
    ordem = sorted(range(len(cheios)), key=lambda k: (-cheios[k][1], cheios[k][0]))
    caminho = []
    for f in range(N):
        if f < 11:
            caminho.append([ordem[f * 2], ordem[min(len(ordem) - 1, f * 2 + 1)]])
        else:
            caminho.append([ordem[(f - 11) * 4 % len(ordem)]])  # rastro solto no fim do laco
    return [img(_icone(SETA_CIMA, w, h, f, bob[f], AMAR_L, AMAR, BRANCO, caminho)) for f in range(N)]


def seta_avancar():
    w, h = 7, 8
    bob = [0, 0, 1, 1, 2, 2, 2, 1, 1, 0, 0, 1, 1, 2, 2, 1]
    n = len(cheios_da_forma(SETA_BAIXO))  # 9
    caminho = [[k] for k in range(n)] + [[k, k + 1] for k in range(0, 7)]
    return [img(_icone(SETA_BAIXO, w, h, f, bob[f], BRANCO, CINZA_L, AMAR_L, caminho)) for f in range(N)]
