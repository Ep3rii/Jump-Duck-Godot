"""Trecho 2, os telhados: a chamine alta fecha o caminho por cima, e so o mergulho do Rei fura as telhas
podres que dao no sotao. No segundo sotao ha outra gaiola, e o bando dela faz a ponte la fora."""
from gerar_partes.esconderijo import esconderijo
from gerar_partes.tiles import meio, px
from topo_longo_partes.medidas import F, TELHADOS, alvo, bando, cacada, comodo, guarda

SOTAO = F + 1  # piso dos dois sotaos
BAIXO, ALTO = F - 4, F - 7  # linha das telhas do primeiro e do segundo telhado
JIRAU = F - 3  # meio andar embaixo das telhas podres do segundo: a queda nao machuca
CEU_DA_CACADA = 6
TERCEIRO = (212, 241)  # colunas do telhado de dois andares
TELHAS, SOBRADO, PORAO = F - 6, F - 2, F + 2


def _telhas(f, col0, col1, linha):
    f.add("telhado_torre", px(col0), px(linha), tiles_w=col1 - col0 + 1)


def _podre(f, coluna, linha, nome):
    f.mapa.vazio(coluna, linha, coluna + 2, linha)
    f.add("telhado_fraco", px(coluna), px(linha + 1), nome=nome, tiles_w=3)


def _primeiro_telhado(f):
    m = f.mapa
    m.escada_sobe(100, F, 4)
    m.chao(104, 145, BAIXO)
    comodo(f, 105, BAIXO + 1, 138, SOTAO - 1)
    m.bloco(128, 13, 133, BAIXO)  # a chamine que fecha o telhado
    for coluna in (110, 116):  # beirais: debaixo deles o mergulho nao chega
        m.bloco(coluna, BAIXO - 4, coluna + 2, BAIXO - 4)
    _podre(f, 122, BAIXO, "Podre1")
    m.vazio(134, BAIXO, 138, BAIXO)
    f.fundo.lance(134, SOTAO, SOTAO - BAIXO, 1)
    for a, b in ((104, 121), (125, 127), (139, 145)):
        _telhas(f, a, b, BAIXO)
    f.add("flor", meio(106), px(SOTAO))
    f.add("vida", meio(109), px(SOTAO))
    f.add("gaviaozinho", meio(118), px(SOTAO) - 40, alcance=48.0)
    f.add("checkpoint", meio(131), px(SOTAO))
    cacada(f, "Cacada1", 105, 127, CEU_DA_CACADA, BAIXO)


def _segundo_telhado(f):
    m = f.mapa
    m.chao(146, 176, ALTO)
    comodo(f, 147, ALTO + 1, 175, SOTAO - 1)
    m.bloco(150, JIRAU, 158, JIRAU)
    m.bloco(160, 10, 163, ALTO)
    _podre(f, 153, ALTO, "Podre2")
    m.vazio(164, ALTO, 171, ALTO)
    f.fundo.lance(164, SOTAO, SOTAO - ALTO, 1)
    for a, b in ((146, 152), (156, 159), (172, 176)):
        _telhas(f, a, b, ALTO)
    f.add("checkpoint", meio(141), px(BAIXO))
    f.add("flor", meio(150), px(SOTAO))
    esconderijo(f, range(147, 149), [SOTAO])
    caixa = f.add("caixa", meio(151), px(JIRAU), nome="CaixaDoSotao")
    guarda(f, "GuardaSotao", caixa, (146, ALTO, 176, SOTAO))
    _gaiola_do_sotao(f)
    cacada(f, "Cacada2", 146, 159, CEU_DA_CACADA, ALTO)


def _gaiola_do_sotao(f):
    """O bando sai pela abertura da escada e pousa no vao de fora."""
    f.mapa.bloco(160, SOTAO - 1, 161, SOTAO - 1)
    gaiola = (px(161), px(SOTAO - 1) - 20)
    solto = bando(f, "Bando3", gaiola, (px(183), px(ALTO)), quantas=8,
                  por=[(px(168), px(ALTO)), (px(172), px(ALTO - 4))])
    f.add("gaiola_presa", gaiola[0], px(SOTAO - 1), nome="Gaiola3", alvos=alvo(solto))


def _telhados_soltos(f):
    m = f.mapa
    m.chao(189, 196, ALTO)
    m.bloco(191, ALTO - 4, 193, ALTO - 4)
    m.chao(202, 206, ALTO + 2)
    _telhas(f, 189, 196, ALTO)
    _telhas(f, 202, 206, ALTO + 2)
    f.add("flor", meio(204), px(ALTO + 2))
    f.add("corvo", meio(199), px(ALTO - 4), alcance=48.0)
    f.add("checkpoint", meio(173), px(ALTO))
    cacada(f, "Cacada3", 177, 206, CEU_DA_CACADA, ALTO + 2)


def _telhado_de_dois_andares(f):
    """O segundo mergulho entra pelo buraco do primeiro e fura tambem o piso de cima."""
    m = f.mapa
    m.chao(TERCEIRO[0], TERCEIRO[1], TELHAS)
    comodo(f, TERCEIRO[0] + 1, TELHAS + 1, 229, SOBRADO - 1)
    comodo(f, TERCEIRO[0] + 1, SOBRADO + 1, TERCEIRO[1], PORAO - 1)
    m.bloco(230, 10, 233, TELHAS)
    _podre(f, 221, TELHAS, "Podre3")
    _podre(f, 221, SOBRADO, "Podre4")
    m.vazio(236, TELHAS, TERCEIRO[1], SOBRADO)
    m.escada_sobe(TERCEIRO[1] - 1, PORAO, PORAO - F)
    for a, b in ((TERCEIRO[0], 220), (224, 229), (234, 235)):
        _telhas(f, a, b, TELHAS)
    f.add("checkpoint", meio(215), px(SOBRADO))
    f.add("gaviaozinho", meio(226), px(PORAO) - 40, alcance=64.0)
    cacada(f, "Cacada4", TERCEIRO[0], 229, CEU_DA_CACADA, SOBRADO)
    m.chao(TERCEIRO[1] + 1, TELHADOS[1], F)
    f.add("checkpoint", meio(244), px(F))


def monta_telhados(f):
    _primeiro_telhado(f)
    _segundo_telhado(f)
    _telhados_soltos(f)
    _telhado_de_dois_andares(f)
