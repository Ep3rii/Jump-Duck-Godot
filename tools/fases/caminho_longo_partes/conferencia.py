"""Conferencias do Caminho antes de gravar: objetos em cima de chao, degraus que o pulo duplo sobe e
quedas que nao machucam."""
from alcance_pulo_partes.medidas import altura_simples
from caminho_longo_partes.objetos import (ANIMAIS, CAIXAS, CHECKPOINTS, DECORACAO, FLORES, GUARDAS,
                                          INIMIGOS, VIDAS)
from caminho_longo_partes.relevo import COLS, LAGOS, LAJES, T, altura_em, linha

QUEDA_DANO = 96   # player/andar_pular_pato.gd FALL_DAMAGE_HEIGHT
SOBE_DUPLO = 3
MAX_DESCIDA = int((QUEDA_DANO - altura_simples() - 1) // T)
# coluna do muro -> o que ajuda a subir mais de 3 blocos
SUBIDA_COM_AJUDA = {142: "carroca", 205: "lajes sobre o laguinho", 300: "prateleiras da arvore oca", 312: "caixa",
                    500: "duas caixas"}


def _em_pe():
    """(nome, coluna, altura ou None) de tudo que fica no chao."""
    for lista in (FLORES, VIDAS):
        yield from lista
    for lista in (CAIXAS, CHECKPOINTS):
        yield from ((nome, coluna, None) for nome, coluna in lista)
    yield from ((nome, coluna, altura) for nome, _, coluna, altura in INIMIGOS)
    yield from ((a[0], a[2], None) for a in ANIMAIS)
    yield from (("decoracao tipo %d" % tipo, coluna, None) for tipo, coluna, _ in DECORACAO)


def _confere_apoio(celulas, erros):
    for nome, coluna, altura in _em_pe():
        altura = altura_em(coluna) if altura is None else altura
        if altura is None:
            erros.append("%s em cima de um buraco (coluna %d)" % (nome, coluna))
            continue
        topo = linha(altura)
        if (coluna, topo) not in celulas or (coluna, topo - 1) in celulas:
            erros.append("%s fora do chao (coluna %d, linha %d)" % (nome, coluna, topo))


def _laje_recebe(coluna, altura):
    """Quem passa para esta coluna pisa numa laje quase da mesma altura (a boca da toca)?"""
    return any(c0 <= coluna <= c1 and 0 <= altura - topo <= MAX_DESCIDA for c0, c1, topo in LAJES)


def _confere_degraus(erros):
    lagos = {c for _, c0, c1, _, _ in LAGOS for c in range(c0 - 1, c1 + 2)}
    for coluna in range(COLS - 1):
        a, b = altura_em(coluna), altura_em(coluna + 1)
        if a is None or b is None:
            continue
        if b - a > SOBE_DUPLO and coluna + 1 not in SUBIDA_COM_AJUDA:
            erros.append("degrau de %d blocos na coluna %d sem ajuda" % (b - a, coluna + 1))
        if a - b > MAX_DESCIDA and coluna not in lagos and not _laje_recebe(coluna + 1, a):
            erros.append("queda de %d blocos na coluna %d" % (a - b, coluna + 1))


def _confere_guardas(erros):
    colunas = dict(CAIXAS)
    guardadas = [caixa for _, caixas, _, _ in GUARDAS for caixa in caixas]
    if sorted(guardadas) != sorted(colunas):
        erros.append("caixa sem guarda: %s" % sorted(set(colunas) - set(guardadas)))
    pares = [(nome, caixa, alcance) for nome, caixas, alcance, _ in GUARDAS for caixa in caixas]
    for nome, caixa, (x0, _, largura, _) in pares:
        if not x0 <= colunas[caixa] * T + T // 2 < x0 + largura:
            erros.append("%s comeca fora do alcance da %s" % (caixa, nome))


def confere(celulas):
    erros = []
    _confere_apoio(celulas, erros)
    _confere_degraus(erros)
    _confere_guardas(erros)
    return erros
