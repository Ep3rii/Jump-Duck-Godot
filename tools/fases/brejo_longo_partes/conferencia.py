"""Conferencias do Brejo antes de gravar: apoio dos objetos, saida da agua, folego de cada mergulho e
guarda da caixa."""
from brejo_longo_partes.objetos import (CAIXAS, CHECKPOINTS, DECORACAO, FLORES, GUARDAS, INIMIGOS, SAPO,
                                        VAGALUMES, VIDAS, VITORIA)
from brejo_longo_partes.relevo import (LAGOS, LAJES, MANGUES, PAREDOES, PASSARELAS, T, altura_em, linha)

SOBE_DUPLO = 3
# beiras altas demais de proposito: o que passa por elas
SAIDA_COM_AJUDA = {236: "passarelas da aldeia", 259: "caixa boiando"}
# mergulho: nado_pato.gd (DIVE_SPEED, FLOAT_DEPTH) e corpo_pato.gd (AIR_MAX)
VEL_MERGULHO, BOIA, FOLEGO = 1.2, 6, 300
PATO = 16  # altura e largura, com folga
PRIMEIRO, MAXIMO = 1 / 3, 2 / 3  # fracao do folego descendo rente a parede
# quem joga desce longe da parede e fundo demais: com esta sobra o mergulho ainda cabe em MAXIMO_COM_SOBRA
SOBRA_NA_DESCIDA, SOBRA_NA_TRAVESSIA, MAXIMO_COM_SOBRA = 1, 3, 3 / 4


def _em_pe():
    """(nome, coluna, altura ou None) de tudo que precisa de chao."""
    for lista in (FLORES, VIDAS):
        yield from lista
    for lista in (CAIXAS, CHECKPOINTS):
        yield from ((nome, coluna, None) for nome, coluna in lista)
    yield from ((nome, coluna, altura) for nome, cena, coluna, altura in INIMIGOS if cena != "jacare")
    yield (SAPO[0], SAPO[1], None)
    yield from (("decoracao tipo %d" % tipo, coluna, altura) for tipo, coluna, altura, _ in DECORACAO
                if tipo not in (VITORIA, VAGALUMES))


def _confere_apoio(celulas, erros):
    tabuas = {(c0 + i, altura) for _, c0, largura, altura, _ in PASSARELAS for i in range(largura)}
    for nome, coluna, altura in _em_pe():
        altura = altura_em(coluna) if altura is None else altura
        topo = linha(altura)
        apoiado = (coluna, topo) in celulas or (coluna, altura) in tabuas
        if not apoiado or (coluna, topo - 1) in celulas:
            erros.append("%s fora do chao (coluna %d, altura %d)" % (nome, coluna, altura))


def _confere_beiras(erros):
    beiras = [(nome, beira) for nome, c0, c1 in LAGOS for beira in (c0 - 1, c1 + 1)]
    for nome, beira in beiras:
        if altura_em(beira) > SOBE_DUPLO and beira not in SAIDA_COM_AJUDA:
            erros.append("%s: beira de %d blocos na coluna %d" % (nome, altura_em(beira), beira))


def quadros_do_mergulho(afundados, colunas):
    """Quadros sem respirar: descer ate o vao, atravessar e subir."""
    descida = (afundados * T + PATO - BOIA) / VEL_MERGULHO
    return 2 * descida + (colunas * T + PATO) / VEL_MERGULHO


def mergulhos():
    """(nome, fracao do folego, fracao com a sobra de quem joga) de cada passagem por baixo, na ordem da fase."""
    passagens = [(nome, coluna, afundados, 2) for nome, coluna, afundados, _ in MANGUES]
    passagens += [("paredao %d" % c0, c0, afundados, c1 - c0 + 1) for c0, c1, afundados in PAREDOES]
    return [(nome, quadros_do_mergulho(afundados, colunas) / FOLEGO,
             quadros_do_mergulho(afundados + SOBRA_NA_DESCIDA, colunas + SOBRA_NA_TRAVESSIA) / FOLEGO)
            for nome, _, afundados, colunas in sorted(passagens, key=lambda p: p[1])]


def _confere_folego(erros):
    todos = mergulhos()
    if todos[0][1] > PRIMEIRO:
        erros.append("primeiro mergulho gasta %.0f%% do folego" % (100 * todos[0][1]))
    erros += ["%s gasta %.0f%% do folego" % (nome, 100 * parte) for nome, parte, com_sobra in todos
              if parte > MAXIMO or com_sobra > MAXIMO_COM_SOBRA]


def _confere_bolsoes(erros):
    """Ilhota boiando (laje na altura 0): dos dois lados sobra lugar para o pato subir e respirar."""
    paredes = {coluna + i for _, coluna, _, _ in MANGUES for i in (0, 1)}
    paredes |= {coluna for c0, c1, _ in PAREDOES for coluna in range(c0, c1 + 1)}
    for c0, c1, altura in LAJES:
        tapadas = paredes & {c0 - 2, c0 - 1, c1 + 1, c1 + 2}
        if altura == 0 and tapadas:
            erros.append("ilhota da coluna %d tapa o ar (colunas %s)" % (c0, sorted(tapadas)))


def _confere_guardas(erros):
    colunas = dict(CAIXAS)
    if sorted(caixa for _, caixas, _, _ in GUARDAS for caixa in caixas) != sorted(colunas):
        erros.append("caixa sem guarda")


def confere(celulas):
    erros = []
    _confere_apoio(celulas, erros)
    _confere_beiras(erros)
    _confere_folego(erros)
    _confere_bolsoes(erros)
    _confere_guardas(erros)
    return erros
