"""Conferencias da fase 1 longa: lago, objetos no chao, placas/animais afastados, cipos e degraus."""
from itertools import combinations

from fase1_longa_partes.dados import (ANIMAIS, CAIXAS, CHECKPOINTS, COLS, COPIA_ATE, DECORACAO,
                                      DICAS, FLORES, INIMIGOS, LAGO, MECANICAS, PLAYER, PULO_APICE,
                                      QUEDA_DANO, SAIDA, SOBE_DUPLO, VIDAS, T)
from fase1_longa_partes.terreno import topo_em


def solido(cells, x, y):
    return (int(x // T), int(y // T)) in cells


def celulas_do_lago():
    """Celulas com agua (linhas acima do fundo do lago)."""
    agua = set()
    lx, ly, lw, lh = LAGO
    for i in range(lw):
        for j in range(lh):
            agua.add((lx // T + i, ly // T - 1 - j))
    return agua


def _no_chao(cells, erros, nome, x, y, larg=1):
    # pe em cima de bloco solido e corpo fora dele (larg em px a partir de x)
    for px in range(int(x), int(x + larg)):
        if not solido(cells, px, y) or solido(cells, px, y - 1):
            erros.append("%s fora do chao (x=%d, y=%d)" % (nome, px, y))
            return


def _confere_lago(cells, agua, erros):
    lx, ly, lw, lh = LAGO
    for q in agua:
        if q in cells:
            erros.append("agua dentro do chao em %s" % (q,))
    for i in range(lw):
        if (lx // T + i, ly // T) not in cells:
            erros.append("lago sem fundo na coluna %d" % (lx // T + i))


def _confere_decoracao(cells, erros):
    for nome, x, y, extra in DECORACAO:
        tipo = extra.get("tipo", 0)
        w = extra.get("tiles_w", 3)
        if tipo == 2:
            _no_chao(cells, erros, nome, x, y, w * T)
        elif tipo in (9, 10, 11):
            _no_chao(cells, erros, nome, x - 16, y, w * 32)
        else:
            _no_chao(cells, erros, nome, x - 4, y, 8)


def _confere_objetos(cells, erros):
    # flores, checkpoints e vidas: a mesma regra no chao e no fundo do lago
    for nome, x, y in FLORES + CHECKPOINTS + VIDAS:
        _no_chao(cells, erros, nome, x - 4, y, 8)
    for nome, x, y, _ in CAIXAS:
        _no_chao(cells, erros, nome, x - 8, y, 16)
    for nome, x, y, _ in DICAS:
        _no_chao(cells, erros, nome, x - 3, y, 6)
    for nome, _, x, y, _, _ in ANIMAIS:
        _no_chao(cells, erros, nome, x - 4, y, 8)
    _no_chao(cells, erros, "Saida", SAIDA[0] - 4, SAIDA[1], 8)
    _no_chao(cells, erros, "Player", PLAYER[0] - 6, PLAYER[1], 12)
    for nome, cena, x, y in INIMIGOS:
        if cena == "raposa":
            _no_chao(cells, erros, nome, x - 6, y, 12)


def _confere_falas(erros):
    # placas e animais (CIMA conversa / le) longe uns dos outros
    falam = [(n, x, y) for n, x, y, _ in DICAS] + [(n, x, y) for n, _, x, y, _, _ in ANIMAIS]
    for (a, ax, ay), (b, bx, by) in combinations(falam, 2):
        if abs(ax - bx) < 64 and abs(ay - by) < 48:
            erros.append("%s e %s perto demais (%d px)" % (a, b, abs(ax - bx)))


def _confere_cipos(cells, erros):
    # cipos: pe no chao, topo na altura da beirada
    for nome, x, y, extra in MECANICAS:
        topo = y - extra["tiles_h"] * T
        lado = int(x // T) + (-1 if extra["encosto_x"] < 0 else 1)
        if not solido(cells, x + 8, y) or topo_em(cells, lado) * T != topo:
            erros.append("%s: pe ou topo fora do lugar" % nome)


def _confere_degraus(cells, erros):
    # degraus: subir mais de 3 blocos (o pulo duplo sobe 60 px) so com caixa ou cipo
    subida_ajuda = {168: "caixa", 226: "duas caixas", 128: "cipo", 92: "sai do lago"}
    # descidas: o player.gd marca o inicio da queda no APICE do pulo, entao quem pula
    # da borda cai a altura do degrau + PULO_APICE; precisa ficar abaixo de QUEDA_DANO
    queda_ajuda = {84: "lago"}
    max_descida = int((QUEDA_DANO - PULO_APICE - 1) // T)  # = 4 blocos (64 + 30 < 96)
    for x in range(COPIA_ATE, COLS - 1):
        a, b = topo_em(cells, x), topo_em(cells, x + 1)
        if a - b > SOBE_DUPLO and (x + 1) not in subida_ajuda:
            erros.append("degrau de %d blocos na coluna %d sem ajuda" % (a - b, x + 1))
        if b - a > max_descida and (x + 1) not in queda_ajuda:
            erros.append("queda de %d blocos na coluna %d (pulando: %d px >= %d)"
                         % (b - a, x + 1, (b - a) * T + PULO_APICE, QUEDA_DANO))


def confere(cells):
    erros = []
    _confere_lago(cells, celulas_do_lago(), erros)
    _confere_decoracao(cells, erros)
    _confere_objetos(cells, erros)
    _confere_falas(erros)
    _confere_cipos(cells, erros)
    _confere_degraus(cells, erros)
    return erros
