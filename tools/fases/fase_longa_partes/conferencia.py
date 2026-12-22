"""Conferencias de uma fase longa do brejo antes de gravar: apoio dos objetos, saida da agua, folego de
cada mergulho, ar nos bolsoes e guarda da caixa. 'relevo' e 'objetos' sao os modulos de tabelas da fase."""
T = 16
SOBE_DUPLO = 3
SEM_APOIO = (22, 23, 45)  # decoracao.gd: vitoria-regia, nevoa e vaga-lumes
# mergulho: nado_pato.gd (DIVE_SPEED, FLOAT_DEPTH) e corpo_pato.gd (AIR_MAX)
VEL_MERGULHO, BOIA, FOLEGO = 1.2, 6, 300
FOLGA_DO_TRONCO = 3  # colunas livres entre ele e o mangue ou paredao
PATO = 16  # altura e largura, com folga
PRIMEIRO, MAXIMO = 1 / 3, 2 / 3  # fracao do folego descendo rente a parede
# quem joga desce longe da parede e fundo demais: com esta sobra o mergulho ainda cabe em MAXIMO_COM_SOBRA
SOBRA_NA_DESCIDA, SOBRA_NA_TRAVESSIA, MAXIMO_COM_SOBRA = 1, 3, 3 / 4


def _em_pe(objetos):
    """(nome, coluna, altura ou None) de tudo que precisa de chao."""
    for lista in (objetos.FLORES, objetos.VIDAS):
        yield from lista
    for lista in (objetos.CAIXAS, objetos.CHECKPOINTS):
        yield from ((nome, coluna, altura[0] if altura else None) for nome, coluna, *altura in lista)
    yield from ((nome, coluna, altura) for nome, cena, coluna, altura in objetos.INIMIGOS if cena != "jacare")
    yield from (("decoracao tipo %d" % tipo, coluna, altura) for tipo, coluna, altura, _ in objetos.DECORACAO
                if tipo not in SEM_APOIO)


def _confere_apoio(celulas, relevo, objetos, erros):
    tabuas = {(c0 + i, altura) for _, c0, largura, altura, _ in relevo.PASSARELAS for i in range(largura)}
    for nome, coluna, altura in _em_pe(objetos):
        altura = relevo.altura_em(coluna) if altura is None else altura
        topo = relevo.linha(altura)
        apoiado = (coluna, topo) in celulas or (coluna, altura) in tabuas
        if not apoiado or (coluna, topo - 1) in celulas:
            erros.append("%s fora do chao (coluna %d, altura %d)" % (nome, coluna, altura))


def _confere_beiras(relevo, erros):
    beiras = [(nome, beira) for nome, c0, c1 in relevo.LAGOS for beira in (c0 - 1, c1 + 1)]
    for nome, beira in beiras:
        if relevo.altura_em(beira) > SOBE_DUPLO and beira not in relevo.SAIDA_COM_AJUDA:
            erros.append("%s: beira de %d blocos na coluna %d" % (nome, relevo.altura_em(beira), beira))


def quadros_do_mergulho(afundados, colunas, verticais=2):
    """Quadros sem respirar: descer ate o vao, atravessar e subir (verticais: quantas das duas)."""
    descida = (afundados * T + PATO - BOIA) / VEL_MERGULHO
    return verticais * descida + (colunas * T + PATO) / VEL_MERGULHO


def _entre_bolhas(passagem, relevo):
    """As colunas de bolhas (relevo.BOLHAS) devolvem o folego: a passagem conta por partes, e so a primeira
    desce e so a ultima sobe. Devolve (nome, coluna, afundados, largura, verticais)."""
    nome, coluna, afundados, largura = passagem
    fim = coluna + largura
    paradas = sorted(c for _, c, _, _ in getattr(relevo, "BOLHAS", ()) if coluna <= c < fim)
    if not paradas:
        return [passagem + (2,)]
    pontos = [coluna] + paradas + [fim]
    return [("%s-%d" % (nome, i + 1), a, afundados, b - a, int(a == coluna) + int(b == fim))
            for i, (a, b) in enumerate(zip(pontos, pontos[1:]))]


def _passagens(relevo):
    passagens = [(nome, coluna, afundados, 2) for nome, coluna, afundados, _ in relevo.MANGUES]
    passagens += [("paredao %d" % c0, c0, afundados, c1 - c0 + 1) for c0, c1, afundados in relevo.PAREDOES]
    passagens += [("morro %d" % c0, c0, afundados, c1 - c0 + 1) for c0, c1, _, afundados in getattr(relevo, "MORROS", ())]
    return [trecho for passagem in passagens for trecho in _entre_bolhas(passagem, relevo)]


def mergulhos(relevo):
    """(nome, fracao do folego, fracao com a sobra de quem joga) de cada passagem por baixo, na ordem."""
    return [(nome, quadros_do_mergulho(afundados, colunas, verticais) / FOLEGO,
             quadros_do_mergulho(afundados + SOBRA_NA_DESCIDA, colunas + SOBRA_NA_TRAVESSIA, verticais) / FOLEGO)
            for nome, _, afundados, colunas, verticais in sorted(_passagens(relevo), key=lambda p: p[1])]


def _confere_folego(relevo, erros):
    todos = mergulhos(relevo)
    if relevo.ENSINA_A_MERGULHAR and todos[0][1] > PRIMEIRO:
        erros.append("primeiro mergulho gasta %.0f%% do folego" % (100 * todos[0][1]))
    erros += ["%s gasta %.0f%% do folego" % (nome, 100 * parte) for nome, parte, com_sobra in todos
              if parte > MAXIMO or com_sobra > MAXIMO_COM_SOBRA]


def _confere_bolsoes(relevo, erros):
    """Ilhota (laje na altura 0) e tronco boiando perto de parede: sobra lugar para subir e respirar."""
    paredes = {coluna + i for _, coluna, _, _ in relevo.MANGUES for i in (0, 1)}
    paredes |= {coluna for c0, c1, _ in relevo.PAREDOES for coluna in range(c0, c1 + 1)}
    for c0, c1, altura in relevo.LAJES:
        tapadas = paredes & {c0 - 2, c0 - 1, c1 + 1, c1 + 2}
        if altura == 0 and tapadas:
            erros.append("ilhota da coluna %d tapa o ar (colunas %s)" % (c0, sorted(tapadas)))
    for nome, coluna, largura, *_ in relevo.TRONCOS:
        if paredes & set(range(coluna - FOLGA_DO_TRONCO, coluna + largura + FOLGA_DO_TRONCO)):
            erros.append("%s tapa o ar perto de uma parede" % nome)


def _confere_guardas(objetos, erros):
    if sorted(caixa for _, caixas, _, _ in objetos.GUARDAS for caixa in caixas) != sorted(c[0] for c in objetos.CAIXAS):
        erros.append("caixa sem guarda")


def confere(celulas, relevo, objetos):
    erros = []
    _confere_apoio(celulas, relevo, objetos, erros)
    _confere_beiras(relevo, erros)
    _confere_folego(relevo, erros)
    _confere_bolsoes(relevo, erros)
    _confere_guardas(objetos, erros)
    return erros
