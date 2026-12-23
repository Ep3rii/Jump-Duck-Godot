"""Trecho 1, o fundo seco: a chave da casa do registro esta na galeria da direita, e so se chega la pela
da esquerda. As caixas ficam no chao do poco: quando a agua subir, sobem na coluna em que estiverem."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NPA
from poco_longo_partes.medidas import AGUA, BASE, cava, laje, pedra_solta, reserva

GALERIA_BAIXA, GALERIA_ALTA = 169, 162
LAJES = ((175, 38, 39), (172, 34, 35), (169, 28, 30), (169, 22, 23), (170, 40, 41), (GALERIA_ALTA, 39, 41))
PEDRAS = (21, 26, 31)
CAIXA_LIVRE, CAIXA_PRESA = 33, 29  # so a primeira tem o ceu livre ate a agua de cima
PARAPEITO = 166  # janela por onde se sai da galeria da direita: alta demais para entrar


def _entrada(f):
    cava(f, 1, BASE, 17, 6)
    f.abertura(0, BASE)
    f.mapa.tapete(0, 5, BASE, ponta_esq=False)  # emenda com o vento forte
    f.add("player", 56, px(BASE))
    f.add("dica", 88, px(BASE), nome="Dica1", texto="LÁ DO ALTO, A PATA|CHAMA POR SOCORRO!")
    f.add("gaviaozinho", meio(28), px(BASE) - 20, alcance=56.0)
    for i, coluna in enumerate((CAIXA_LIVRE, CAIXA_PRESA)):
        f.add("caixa", meio(coluna), px(BASE), nome="CaixaDoPoco%d" % (i + 1))


def _galeria_da_esquerda(f):
    """Entra embaixo, sobe a escada do fundo e sai em cima. Atras da grade, o tunel do mergulho."""
    m = f.mapa
    cava(f, 1, GALERIA_BAIXA, 17, 6)
    cava(f, 1, GALERIA_ALTA, 17, 6)
    m.vazio(5, GALERIA_ALTA, 8, GALERIA_ALTA)
    f.fundo.lance(2, GALERIA_BAIXA, 7, 1)
    m.bloco(4, GALERIA_ALTA - 6, 4, GALERIA_ALTA - 4)
    f.add("porta", px(4), px(GALERIA_ALTA), nome="GradeDoTunel", estilo_grade=True)
    f.add("flor", meio(13), px(GALERIA_BAIXA))
    f.add("checkpoint", meio(14), px(GALERIA_ALTA))
    reserva(f, 1, GALERIA_ALTA - 6, 9, GALERIA_BAIXA)


def _galeria_da_direita(f):
    m = f.mapa
    cava(f, 42, GALERIA_ALTA, 57, 6)
    cava(f, 42, GALERIA_BAIXA, 57, 6)
    m.vazio(50, GALERIA_ALTA, 53, GALERIA_ALTA)
    f.fundo.lance(47, GALERIA_BAIXA, 7, 1)
    m.bloco(42, PARAPEITO, 43, GALERIA_BAIXA - 1)
    f.add("gaviaozinho", meio(45), px(GALERIA_ALTA) - 20, alcance=32.0)
    f.add("chave", meio(56), px(GALERIA_ALTA), nome="Chave1")
    f.add("flor", meio(45), px(GALERIA_BAIXA))
    reserva(f, 46, GALERIA_ALTA - 6, 57, GALERIA_BAIXA)


def _casa_do_registro(f):
    # teto na altura da porta: quando a agua sobe, o pato sai boiando encostado nele, sem ter de achar a saida
    cava(f, 42, BASE, 57, 3)
    f.add("porta", px(43), px(BASE), nome="Porta1", trancada=True)
    # o registro pega o checkpoint por quem pulou por cima dele: a agua so leva junto um ponto de volta pego
    volta = f.add("checkpoint", meio(47), px(BASE))
    f.add("acionador_toque", meio(54), px(BASE), nome="Registro1", so_liga=True, alvos=NPA(["../../" + volta, AGUA]))
    reserva(f, 52, BASE - 3, 56, BASE)


def monta_fundo_seco(f):
    _entrada(f)
    for linha, c0, c1 in LAJES:
        laje(f, linha, c0, c1)
    for coluna in PEDRAS:
        pedra_solta(f, GALERIA_ALTA, coluna)
    _galeria_da_esquerda(f)
    _galeria_da_direita(f)
    _casa_do_registro(f)
