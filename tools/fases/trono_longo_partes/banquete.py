"""Trecho 1, o banquete em tres andares: o salao das mesas por baixo, o mezanino de volta e a galeria ate
a boca da adega. Nunca ha fosso sobre fosso: quem cai do mezanino cai no salao."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import V2
from trono_longo_partes.medidas import ANDAR, BANQUETE, ENTRADA, NOBRE, TETO, gaviaozinho, lajes

MEZANINO = NOBRE + ANDAR
FOSSOS_DO_SALAO = [(36, 46), (66, 76)]  # 176 px: nem o pulo duplo passa sem as lajes
FOSSOS_DO_MEZANINO = [(20, 30), (48, 58)]
FOSSOS_DA_GALERIA = [(33, 45), (70, 82)]  # 208 px, com plataforma movel
MESAS = [(20, 12), (51, 8)]
CADEIRAS = [(19, 1), (32, 0), (50, 1), (59, 0)]  # (coluna, desenho): uma em cada ponta das mesas


def monta_banquete(f):
    m = f.mapa
    m.bloco(1, 2, BANQUETE[1], TETO)
    m.chao(0, 98, ENTRADA)
    m.bloco(11, NOBRE, 98, NOBRE)
    m.bloco(1, MEZANINO, 89, MEZANINO)
    m.chao(99, BANQUETE[1], NOBRE)  # a parede entre o banquete e a adega; em cima dela, a passagem
    for c0, c1 in FOSSOS_DO_SALAO:
        m.vazio(c0, ENTRADA, c1, m.rows - 1)
    for linha, fossos in ((MEZANINO, FOSSOS_DO_MEZANINO), (NOBRE, FOSSOS_DA_GALERIA)):
        for c0, c1 in fossos:
            m.vazio(c0, linha, c1, linha)
    f.fundo.lance(97, ENTRADA, ANDAR, -1)
    f.fundo.lance(3, MEZANINO, ANDAR, 1)
    m.bloco(56, ENTRADA - 5, 60, ENTRADA - 5)  # ressalto da flor, alcancado de cima da segunda mesa
    m.bloco(35, MEZANINO - 3, 37, MEZANINO - 3)  # ressalto da flor do mezanino
    m.tapete(0, 35, ENTRADA, ponta_esq=False)  # emenda com o fim do corredor
    m.tapete(47, 65, ENTRADA)
    m.tapete(77, 98, ENTRADA)


def objetos_do_banquete(f):
    f.add("player", 72, px(ENTRADA))
    for i, (coluna, largura) in enumerate(MESAS):
        f.add("passarela", px(coluna), px(ENTRADA - 1), nome="Mesa%d" % (i + 1), tiles_w=largura, estaca_tiles=1,
              estilo="mesa")
    for c0, _ in FOSSOS_DO_SALAO:
        lajes(f, (c0 + 2, c0 + 5, c0 + 8), ENTRADA)
    for c0, _ in FOSSOS_DO_MEZANINO:
        lajes(f, (c0 + 1, c0 + 4, c0 + 7), MEZANINO)
    for c0, _ in FOSSOS_DA_GALERIA:
        f.add("plataforma", px(c0 + 1), px(NOBRE), tiles_w=3, deslocamento=V2((128, 0)))
    f.add("checkpoint", meio(48), px(ENTRADA))
    f.add("checkpoint", meio(96), px(NOBRE))
    f.add("flor", meio(58), px(ENTRADA - 5))
    f.add("flor", meio(36), px(MEZANINO - 3))
    f.add("vida", meio(60), px(NOBRE))
    gaviaozinho(f, 84, ENTRADA)
    gaviaozinho(f, 41, MEZANINO, alcance=48.0)
    gaviaozinho(f, 60, NOBRE)
