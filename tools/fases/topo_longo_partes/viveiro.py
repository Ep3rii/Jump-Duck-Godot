"""Trecho 3, o viveiro real: tres alavancas em tres caminhos (varandas a esquerda, gaiolas que balancam no
meio, porao da placa a direita), em qualquer ordem. Com as tres, a grade e o teto abrem."""
from gerar_partes.tiles import meio, px
from topo_longo_partes.medidas import F, VIVEIRO, alvo, comodo, guarda

DENTRO = (VIVEIRO[0] + 2, VIVEIRO[1] - 2)
TETO = 4
VARANDA, ALTO = F - 8, F - 17
PORAO = F + 5
PORTA_DO_PORAO = 300
BURACO = (312, 317)
GRADE = VIVEIRO[1] - 1
# (coluna do meio, linha do topo, ponto do balanco)
GAIOLAS = [(278, F - 3, 0.0), (284, F - 6, 0.5), (290, F - 9, 0.25), (296, F - 12, 0.75), (309, F - 12, 0.0)]


def _casa(f):
    m = f.mapa
    m.chao(VIVEIRO[0], VIVEIRO[1], F)
    for coluna in (VIVEIRO[0], GRADE):
        m.bloco(coluna, TETO, coluna + 1, F - 4)
    f.add("viveiro_ferro", px(DENTRO[0]), px(TETO), nome="Viveiro", tiles_w=DENTRO[1] - DENTRO[0] + 1, tiles_h=F - TETO)
    f.add("porta", px(GRADE), px(F), nome="GradeDoViveiro", estilo_grade=True)
    f.add("checkpoint", meio(277), px(F))


def _alavanca(f, nome, coluna, linha, **props):
    f.add("acionador_toque", meio(coluna), px(linha), nome=nome, aparencia="alavanca", so_liga=True,
          alvos=alvo("Mecanicas/Trancas"), **props)


def _varandas(f):
    m = f.mapa
    m.bloco(DENTRO[0], VARANDA, 266, VARANDA)
    f.fundo.lance(274, F, F - VARANDA, -1)
    m.bloco(258, VARANDA - 3, 259, VARANDA - 3)
    m.bloco(263, VARANDA - 6, 264, VARANDA - 6)
    m.bloco(DENTRO[0], ALTO, 260, ALTO)
    f.add("gaviaozinho", meio(261), px(VARANDA) - 40, alcance=40.0)
    f.add("flor", meio(254), px(ALTO))
    _alavanca(f, "AlavancaA", 256, ALTO)


def _gaiolas_que_balancam(f):
    pendura = px(TETO + 1)
    for coluna, linha, ponto in GAIOLAS:
        f.add("lustre", px(coluna), pendura, aparencia="gaiola", comprimento=float(px(linha) - pendura),
              amplitude=16.0, periodo=170, fase_inicial=ponto)
    f.mapa.bloco(300, F - 14, 304, F - 14)
    _alavanca(f, "AlavancaB", 302, F - 14)
    f.mapa.bloco(314, F - 11, 316, F - 11)
    f.add("flor", meio(315), px(F - 11))


def _porao(f):
    """A caixa do terreo cai no buraco e segura a placa da porta. Trancada la dentro ela volta ao terreo; e
    a alavanca abre a porta de vez, para o pato que entrou com a caixa poder sair."""
    fundo_do_comodo = 292
    comodo(f, fundo_do_comodo, F + 2, BURACO[1], PORAO - 1)
    f.mapa.vazio(BURACO[0], F, BURACO[1], F + 1)
    f.fundo.lance(BURACO[0] + 1, PORAO, PORAO - F, 1)
    f.add("gaviaozinho", meio(292), px(F) - 40, alcance=64.0)
    caixa = f.add("caixa", meio(306), px(F), nome="CaixaDoViveiro")
    guarda(f, "GuardaViveiro", caixa, (DENTRO[0], TETO, DENTRO[1], PORAO),
           menos=(fundo_do_comodo, F + 2, PORTA_DO_PORAO - 1, PORAO))
    porta = f.add("porta", px(PORTA_DO_PORAO), px(PORAO), nome="PortaDoPorao")
    f.add("placa", px(306), px(PORAO), nome="PlacaDoPorao", tiles_w=2, alvos=alvo(porta))
    f.add("flor", meio(297), px(PORAO))
    f.add("vida", meio(295), px(PORAO))
    _alavanca(f, "AlavancaC", 293, PORAO, abre_de_vez=alvo(porta))
    f.tocha(px(303), px(PORAO) - 28)


def monta_viveiro(f, bandos):
    """bandos: caminhos dos nos que a revoada solta."""
    _casa(f)
    f.add("trancas_viveiro", px(GRADE) - 24, px(F - 5), nome="Trancas", quantas=3,
          alvos=alvo("Mecanicas/GradeDoViveiro", "Decoracao/Viveiro", *bandos))
    _varandas(f)
    _gaiolas_que_balancam(f)
    _porao(f)
