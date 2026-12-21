"""Objetos da Sala do Trono longa: itens, mecanismos de cada trecho, o Rei de passagem e o duelo."""
from fases_torre_partes.comum import saida
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NP, PSA, PV2, R2, V2
from trono_longo_partes.medidas import (ADEGA_ALTO, ADEGA_BAIXO, ADEGA_MEIO, ARENA, F, PRATELEIRA,
                                        TETO_SALA, Y)
from trono_longo_partes.terreno import BACIA, PEDESTAL

AGUA_FUNDO = px(F + 5)
# (coluna, linha do chao em que ele patrulha)
GAVIOEZINHOS = [(84, F), (205, F), (275, F), (312, F), (334, F - 3)]
# o duelo de sempre, com a arena ARENA[0] - 74 colunas mais a frente e o chao 6 linhas mais baixo
X_DUELO, Y_DUELO = px(ARENA[0] - 74), px(F - 15)


def _banquete(f):
    f.add("player", 72, Y)
    # mesas compridas: plataformas de madeira de 2 blocos (pulo duplo para subir)
    for col, largura in ((20, 12), (51, 8)):
        f.add("passarela", px(col), px(F - 1), nome="Mesa%d" % (1 if col == 20 else 2), tiles_w=largura,
              estaca_tiles=1, estilo="mesa")
    for col in (38, 41, 44, 68, 71, 74):  # lajes soltas sobre os fossos
        f.add("plataforma_cai", px(col), Y, tiles_w=2)
    f.add("checkpoint", meio(48), Y)
    f.add("flor", meio(58), px(F - 5))
    f.add("flor", meio(81), Y)
    f.add("checkpoint", meio(96), Y)


def _adega(f):
    f.add("flor", meio(120), px(ADEGA_BAIXO))
    f.add("flor", meio(147), px(ADEGA_MEIO))
    f.add("vida", meio(166), px(ADEGA_ALTO))
    f.add("lancador_barris", meio(186), px(ADEGA_ALTO), nome="Lancador1", sentido=-1, intervalo=200)
    f.add("lancador_barris", meio(176), px(PRATELEIRA), nome="Lancador2", sentido=-1, intervalo=260,
          atraso_inicial=90)
    f.add("parede_fragil", px(161), px(PRATELEIRA), nome="ParedeFragil", tiles_h=2)
    f.add("pena_dourada", meio(159), px(PRATELEIRA), nome="PenaDourada")
    f.add("checkpoint", meio(194), Y)


def _claustro(f):
    for c0, c1, fundo, linhas in ((BACIA[0], PEDESTAL[0] - 1, AGUA_FUNDO, 4),
                                  (PEDESTAL[0], PEDESTAL[1], AGUA_FUNDO, 2),
                                  (PEDESTAL[1] + 1, BACIA[1], AGUA_FUNDO, 4)):
        f.add("agua", px(c0), fundo, tiles_w=c1 - c0 + 1, tiles_h=linhas, estilo="lago")
    f.add("checkpoint", meio(248), Y)
    f.add("flor", meio(256), px(F - 3))
    f.add("rei_passagem", px(276), -40, nome="ReiPassagem", gatilho=R2((px(250), Y - 16, 128, 32)),
          zona_tensa=R2((0, 0, 0, 0)), entrada=V2((px(276), -40)), parada=V2((px(276), Y - 150)),
          saida=V2((px(276), -64)), ponto_camera=V2((px(268), Y - 110)),
          falas=PSA(["REI GAVIÃO: UM PATO MOLHADO NO MEU CLAUSTRO? HA!",
                     "REI GAVIÃO: SIGA ATÉ A SALA DO TRONO... SE TIVER CORAGEM!"]))


def _sala(f):
    f.add("checkpoint", meio(318), Y)
    f.add("vida", meio(340), px(F - 3))
    f.add("checkpoint", meio(356), Y)


def _duelo(f):
    """A arena e o Rei da fase antiga, so deslocados (as falas e o duelo nao mudam)."""
    arena_x, arena_fim = px(ARENA[0]), px(ARENA[1])
    f.add("flor", meio(ARENA[0] + 4), Y)
    f.add("gaviao_chefe", 1504 + X_DUELO, 200 + Y_DUELO, nome="Gaviao", duelo=True,
          limite_esq=float(arena_x + 16), limite_dir=float(arena_fim), chao=float(Y), altura_voo=122.0 + Y_DUELO,
          falas_inicio=PSA(["REI GAVIÃO: ORA, ORA... O PATINHO DA FAZENDA!",
                            "VEIO BUSCAR A PATA? ANTES TERÁ QUE ME VENCER!"]),
          falas_fim=PSA(["REI GAVIÃO: HUNF! VOCÊ É MAIS FORTE DO QUE PARECE...",
                         "SE QUER SUA AMADA, SUBA ATÉ O TOPO DA TORRE!",
                         "ISSO SE TIVER CORAGEM! HA HA HA!"]))
    f.add("arena_chefe", 0, 0, nome="ArenaChefe", retangulo=R2((arena_x, px(TETO_SALA + 1), 384, 224)),
          tipo_portao="torre", portoes_entrada=PV2([(arena_x, Y)]), portoes_saida=PV2([(arena_fim, Y)]),
          chefe=NP("../../Entidades/Gaviao"), espera_saida=20,
          vence_pela_chave_do_rei=True)  # a saida abre quando o pato pega a chave
    saida(f, F - 3, exige_chave_rei=True)


def monta_objetos(f):
    _banquete(f)
    _adega(f)
    _claustro(f)
    _sala(f)
    _duelo(f)
    for col, linha in GAVIOEZINHOS:
        f.add("gaviaozinho", meio(col), px(linha) - 40)
