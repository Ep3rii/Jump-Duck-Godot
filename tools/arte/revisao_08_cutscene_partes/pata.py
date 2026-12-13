"""Um quadro 16x16 da Pata montado pelas camadas (pernas, laco, corpo, asa, bico, olho) e as
poses de perna dos ciclos."""
from itertools import product

from revisao_08_cutscene_partes.cores import BOCHECHA, BRANCO, CONT_H, LACO, LACO_E, PE, PE_E
from revisao_08_cutscene_partes.grade import mapa, pinta, tapa_furos, vazio
from revisao_08_cutscene_partes.pata_corpo import (ASA_OY, ASAS, COR_ASA, COR_LACO, FITAS, LACOS,
                                                   bico, cabeca, corpo, perna)
from revisao_08_cutscene_partes.pata_corpo import olho as desenha_olho


def _laco(g, hx, hy, laco, fita):
    lc = mapa(LACOS[laco], COR_LACO, hx - 6, hy)
    nx, ny = hx - 4, hy + 1
    for dx, dy in FITAS[fita]:
        lc[(nx + dx, ny + dy)] = LACO_E if dy == 2 else LACO
    pinta(g, lc, None)  # o laco nao tem contorno proprio (como na Pata original): encosta na cabeca


def _tira_bochecha(g, hx, largura):
    for y, x in product(range(16), range(largura)):
        if g[y][x] == BOCHECHA and x >= hx:
            g[y][x] = BRANCO


def pata(body_dy=0, head_dy=0, head_dx=0, cauda=0, olho="aberto", aberto=False, laco=0, fita=0,
         asa=None, asa_dx=0, pernas=None, peito=0, sem_bochecha=False, pato=False, largura=16):
    """Um quadro 16x16 da Pata (olhando para a direita).
    pernas: lista de (hx, hip_y, dx, foot_y, cor, ponta) ou None (parada).
    largura: grade mais larga a direita (o casal, com a cabeca inclinada alem do quadro de 16)."""
    g = vazio(largura, 16)
    hx, hy = 8 + head_dx, 1 + body_dy + head_dy
    # pernas (atras do corpo; o contorno delas so pinta onde esta vazio)
    if pernas is None:
        pernas = [(5, 12 + body_dy, 0, 14, PE_E, False), (8, 12 + body_dy, 0, 14, PE, False)]
    cel_p = {}
    for (px_, hip, dx, fy, cor, ponta) in pernas:
        perna(cel_p, px_, hip, dx, fy, cor, ponta=ponta)
    if not pato:  # o pato (casal_final) e a mesma ave sem laco e sem cilio
        _laco(g, hx, hy, laco, fita)
    camada = corpo(body_dy, cauda, peito)
    camada.update(cabeca(hx, hy))
    pinta(g, camada, CONT_H)
    pinta(g, cel_p, CONT_H, modo="vazio")
    if asa is not None:
        oy = 7 + body_dy + ASA_OY.get(asa, 0)
        pinta(g, mapa(ASAS[asa], COR_ASA, 1 + asa_dx, oy), CONT_H)
    bico(g, hx, hy, aberto)
    desenha_olho(g, hx, hy, olho)
    if pato and olho == "aberto":
        g[hy + 1][hx + 3] = BRANCO  # sem cilio
    if sem_bochecha:
        _tira_bochecha(g, hx, largura)
    tapa_furos(g)
    return g


def pernas_passo(fase, body_dy=0):
    """Ciclo de andar em 16 passos (gingado curto): cada pe vai e volta 2 px e sobe 1 px na volta.
    Devolve as duas pernas (a de tras primeiro)."""
    out = []
    for i, (hx, cor) in enumerate(((5, PE_E), (8, PE))):
        f = (fase + i * 0.5) % 1.0
        # para a frente devagar no chao (0..0.6), volta rapido no ar (0.6..1)
        if f < 0.6:
            dx = round(-1 + 2.4 * (f / 0.6) - 0.2)
            lift = 0
        else:
            dx = round(1.2 - 2.4 * ((f - 0.6) / 0.4))
            lift = 1 if 0.68 < f < 0.95 else 0
        out.append((hx, 12 + body_dy, dx, 14 - lift, cor, False))
    return out


def pernas_pose(nome, body_dy):
    hip = 12 + body_dy
    if nome == "agacha":
        return [(5, hip, 0, 14, PE_E, False), (8, hip, 0, 14, PE, False)]
    if nome == "agacha2":
        return [(5, hip, -1, 14, PE_E, False), (8, hip, 0, 14, PE, False)]
    if nome == "estica":   # pes esticados para baixo (saindo do chao)
        return [(5, hip, -1, 13, PE_E, True), (8, hip, 0, 13, PE, True)]
    if nome == "estica2":
        return [(5, hip, 0, 13, PE_E, True), (8, hip, 1, 13, PE, True)]
    if nome == "recolhe":  # pes encolhidos embaixo da barriga
        return [(5, hip, 0, 13, PE_E, False), (8, hip, 0, 13, PE, False)]
    if nome == "recolhe2":
        return [(5, hip, -1, 13, PE_E, False), (8, hip, 1, 13, PE, False)]
    if nome == "chao":
        return None
    raise KeyError(nome)
