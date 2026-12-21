"""Trecho 2, a adega em ziguezague: desce tres andares por um poco, atravessa o fundo e sobe pelo outro.
Os barris viram de lado nas paredes e seguem de andar em andar; patamares finos dao abrigo. Dois muros
frageis fecham o caminho ate um barril bater neles; o terceiro esconde a pena."""
from gerar_partes.tiles import meio, px
from trono_longo_partes.medidas import ADEGA, ANDAR, NOBRE, TETO, gaviaozinho

ALTO, MEIO, BAIXO, FUNDO = NOBRE, NOBRE + ANDAR, NOBRE + 2 * ANDAR, NOBRE + 3 * ANDAR
LIVRE = ANDAR - 1  # altura livre de um andar: o muro fragil fecha ela inteira
DIVISA = (149, 151)
ABRIGOS = [(118, BAIXO), (130, FUNDO), (178, FUNDO), (170, BAIXO)]  # (coluna, piso): 3 blocos acima
# nome: (coluna, piso, sentido, intervalo, atraso, viradas, alcance na horizontal e na vertical). Os que
# derrubam muro so acordam com o pato perto dele: senao o caminho ja estaria aberto na chegada.
LANCADORES = {
    "LancadorPoco": (108, ALTO, 1, 210, 0, 2, 330.0, 64.0),
    "LancadorDescida": (113, MEIO, 1, 220, 30, 0, None, None),
    "LancadorVolta": (136, BAIXO, -1, 230, 60, 0, None, None),
    "LancadorSubida": (178, ALTO, 1, 220, 0, 2, None, 150.0),
    "LancadorMeio": (174, MEIO, -1, 240, 100, 2, None, None),
    "LancadorPena": (172, ALTO, -1, 200, 0, 0, None, 64.0),
}
MUROS = {"MuroPoco": (128, ALTO), "MuroSubida": (184, MEIO), "MuroPena": (157, ALTO)}


def _poco_da_descida(f, m):
    m.bloco(ADEGA[0], ALTO, 140, ALTO)
    m.bloco(109, MEIO, 148, MEIO)
    m.bloco(ADEGA[0], BAIXO, 140, BAIXO)
    # um patamar no meio de cada vao divide a queda (96 px ja machucam). Escada nao serve aqui: quem
    # chega ao pe dela e vira de volta sobe de novo.
    for coluna, piso in ((141, ALTO), (105, MEIO), (141, BAIXO)):
        f.fundo.patamar(coluna, coluna + 3, piso + ANDAR // 2)


def _poco_da_subida(f, m):
    m.bloco(152, BAIXO, 189, BAIXO)
    m.bloco(162, MEIO, 198, MEIO)
    m.bloco(152, ALTO, 190, ALTO)  # avanca sobre a escada: o salto ate a sala da pena fica em 80 px
    m.bloco(196, ALTO, 198, ALTO)
    f.fundo.lance(197, FUNDO, ANDAR, -1)
    f.fundo.lance(154, BAIXO, ANDAR, 1)
    f.fundo.lance(188, MEIO, ANDAR, 1)


def monta_adega(f):
    m = f.mapa
    m.bloco(ADEGA[0], 2, ADEGA[1], TETO)
    m.chao(ADEGA[0], 198, FUNDO)
    m.chao(ADEGA[1], ADEGA[1], ALTO)
    m.bloco(DIVISA[0], TETO + 1, DIVISA[1], FUNDO - ANDAR)  # embaixo dela, a passagem do fundo
    _poco_da_descida(f, m)
    _poco_da_subida(f, m)
    for coluna, piso in ABRIGOS:
        f.fundo.patamar(coluna, coluna + 2, piso - 3)
    f.fundo.patamar(166, 168, MEIO - 3)


def objetos_da_adega(f):
    for nome, (coluna, piso, sentido, intervalo, atraso, viradas, longe, alto) in LANCADORES.items():
        alcances = {chave: valor for chave, valor in (("alcance", longe), ("alcance_vertical", alto)) if valor}
        f.add("lancador_barris", meio(coluna), px(piso), nome=nome, sentido=sentido, intervalo=intervalo,
              atraso_inicial=atraso, viradas=viradas, **alcances)
    for nome, (coluna, piso) in MUROS.items():
        f.add("parede_fragil", px(coluna), px(piso), nome=nome, tiles_h=LIVRE)
    f.add("pena_dourada", meio(154), px(ALTO), nome="PenaDourada")
    f.add("vida", meio(104), px(FUNDO))
    f.add("flor", meio(119), px(BAIXO - 3))
    f.add("flor", meio(167), px(MEIO - 3))
    f.add("checkpoint", meio(150), px(FUNDO))
    f.add("checkpoint", meio(197), px(ALTO))
    gaviaozinho(f, 126, MEIO)
    gaviaozinho(f, 180, BAIXO)
