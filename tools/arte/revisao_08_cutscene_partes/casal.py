"""Casal final (36x16): o pato do jogador e a Pata de bico encostado, com o coracaozinho.

O pato do jogador (esquerda, olhando para a direita) e a Pata (direita, espelhada) de bico
encostado; um coracaozinho nasce entre os bicos, sobe e estoura. Laco suave de 16 quadros.
O pato NAO e redesenhado: cada quadro sai do quadro de mesmo numero de pato_parado.png (lote 1),
com a cabeca 1 px inclinada para a frente e o olho trocado. Os pes ficam a 18 px um do outro
(pato em x = 8, Pata em x = 26), a mesma distancia de DUCK_STOP_X e PATA_STOP_X no jogo, e o
contorno be4a2f na ponta dos dois bicos e um so (x = 16)."""
import os
from itertools import product

from PIL import Image

from revisao_08_cutscene_partes.cores import BRANCO, CONT_H, OLHO, SOMBRA, VERM, VERM_E, VERM_L
from revisao_08_cutscene_partes.grade import copia, espelha, mapa, pinta, vazio
from revisao_08_cutscene_partes.pata import pata

CASAL_W = 36
PATA_W = 18   # a Pata vem numa grade de 18 px (a cabeca inclinada passa do quadro de 16)
PATA_OX = 16  # e entra espelhada em x = 16: a coluna c dela cai em 33 - c (pes, coluna 7, em 26)
CORACAO_MINI = {  # coracaozinho sem contorno (cabe entre as duas cabecas)
    "ponto": ["l"],
    "mini": ["l.r", ".e."],
    "peq": ["lr.rr", "rrrrr", ".rre.", "..e.."],
    "estoura": ["l...r", "..e..", "r...l"],
    "fim": [".l.", "...", "r.."],
}
COR_CORACAO = {"l": VERM_L, "r": VERM, "e": VERM_E}
CASAL_SEQ = [  # (coracao, x, y, olho pato, olho pata, cauda, fita)
    (None, 0, 0, "fechado", "fechado", 1, 0),
    ("ponto", 16, 5, "fechado", "fechado", 2, 1),
    ("mini", 15, 4, "feliz", "fechado", 1, 2),
    ("mini", 15, 3, "feliz", "feliz", 0, 2),
    ("peq", 14, 3, "feliz", "feliz", 0, 1),
    ("peq", 14, 2, "feliz", "feliz", -1, 0),
    ("peq", 15, 1, "fechado", "feliz", -1, 0),
    ("peq", 15, 0, "fechado", "fechado", 0, 4),
    ("estoura", 14, 0, "fechado", "fechado", 1, 3),
    ("fim", 15, 0, "fechado", "fechado", 2, 4),
    (None, 0, 0, "fechado", "meio", 1, 0),
    (None, 0, 0, "meio", "aberto", 0, 1),
    (None, 0, 0, "aberto", "aberto", 0, 1),
    (None, 0, 0, "aberto", "meio", -1, 2),
    (None, 0, 0, "meio", "fechado", -1, 1),
    (None, 0, 0, "fechado", "fechado", 0, 0),
]


def le_tira(arte, nome, fw=16):
    """PNG de assets/sprites/arte (pasta 'arte') -> lista de grades fw x h (None = transparente)."""
    im = Image.open(os.path.join(arte, nome + ".png")).convert("RGBA")
    px = im.load()
    w, h = im.size
    return [[[px[i * fw + x, y] if px[i * fw + x, y][3] else None for x in range(fw)]
             for y in range(h)] for i in range(w // fw)]


def pato_inclinado(g, olho):
    """Quadro do pato parado com a cabeca 1 px para a frente (o pescoco estica) e o olho trocado.
    A cabeca do pato tem o contorno de cima em x 8..11 (linha r0), o miolo nas linhas r0+1..r0+5
    e o contorno de baixo do bico na linha r0+6, que e tambem a do contorno de cima do corpo."""
    r0 = min(y for y in range(16) if any(g[y][x] is not None for x in range(8, 12)))
    out = copia(g)
    for y in range(r0, r0 + 6):  # cabeca e bico inteiros
        for x in range(15, 6, -1):
            out[y][x] = g[y][x - 1] if x - 1 >= 7 else None
        out[y][7] = None
    y = r0 + 6  # so a ponta do bico; o pescoco alarga 1 px em x = 11
    for x in range(15, 11, -1):
        out[y][x] = g[y][x - 1]
    out[y][11] = BRANCO
    olhos = [(x, yy) for yy in range(r0, r0 + 6) for x in range(16) if out[yy][x] == OLHO]
    if olhos:
        ex, ey = olhos[0]
    else:  # quadro da piscada do pato parado: o olho volta a ficar no lugar de sempre
        ex, ey = 11, r0 + 3
        for x in range(9, 13):
            out[ey][x] = BRANCO
        out[ey][ex] = OLHO
    if olho == "meio":      # piscando: palpebra c0cbdc em cima do olho
        out[ey - 1][ex] = SOMBRA
    elif olho == "fechado":  # tracinho
        out[ey][ex - 1] = CONT_H
        out[ey][ex] = CONT_H
    elif olho == "feliz":    # ^
        out[ey][ex] = BRANCO
        out[ey][ex - 1] = CONT_H
        out[ey - 1][ex] = CONT_H
        out[ey][ex + 1] = CONT_H
    return out, r0


def _cola(g, src, ox, largura):
    for y, x in product(range(16), range(largura)):
        if src[y][x] is not None:
            g[y][ox + x] = src[y][x]


def casal(patos):
    """patos: os quadros de pato_parado.png (le_tira)."""
    qs = []
    for i, (cor, cx, cy, olho_o, olho_a, cauda, fita) in enumerate(CASAL_SEQ):
        g = vazio(CASAL_W, 16)
        o, r0 = pato_inclinado(patos[i % len(patos)], olho_o)
        # a cabeca da Pata acompanha a do pato (os bicos ficam na mesma altura) e se inclina
        # 2 px para a frente: a ponta do bico dela cai sobre o contorno do bico dele
        a = espelha(pata(head_dy=r0, head_dx=2, olho=olho_a, cauda=cauda, fita=fita,
                         laco=1 if fita in (3, 4) else 0, largura=PATA_W))
        _cola(g, a, PATA_OX, PATA_W)
        _cola(g, o, 0, 16)
        if cor:
            pinta(g, mapa(CORACAO_MINI[cor], COR_CORACAO, cx, cy))
        qs.append(g)
    return qs
