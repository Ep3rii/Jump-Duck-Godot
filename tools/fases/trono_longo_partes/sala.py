"""Trecho 4, a antessala em dois andares (a porta trancada embaixo, a chave no fundo da galeria de
retratos) e a arena do duelo de sempre, com a subida ate a placa."""
from fases_torre_partes.comum import saida
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NP, PSA, PV2, R2
from trono_longo_partes.medidas import (ANTESSALA, ARENA, NOBRE, SUBIDA, TETO_SALA, Y, gaviaozinho, lajes)

GALERIA = NOBRE - 7
FOSSO_DA_GALERIA = (311, 321)
PORTA = 352
# o duelo da fase antiga (arena na coluna 74, chao na linha 15), so deslocado
X_DUELO, Y_DUELO = px(ARENA[0] - 74), px(NOBRE - 15)


def monta_sala(f):
    m = f.mapa
    m.bloco(ANTESSALA[0], 2, m.cols - 1, TETO_SALA)
    m.chao(ANTESSALA[0], SUBIDA - 1, NOBRE)
    m.bloco(ANTESSALA[0], TETO_SALA + 1, ANTESSALA[0], GALERIA)
    m.bloco(ANTESSALA[0], GALERIA, 342, GALERIA)
    m.vazio(FOSSO_DA_GALERIA[0], GALERIA, FOSSO_DA_GALERIA[1], GALERIA)
    f.fundo.lance(349, NOBRE, 7, -1)
    m.bloco(PORTA, TETO_SALA + 1, PORTA, NOBRE - 4)
    for col in ARENA:  # portoes com lintel em cima
        m.bloco(col, TETO_SALA + 1, col, NOBRE - 4)
    m.escada_sobe(SUBIDA, NOBRE, 3)
    m.chao(SUBIDA + 3, m.cols - 2, NOBRE - 3)
    for a, b in [(ANTESSALA[0], PORTA - 1), (PORTA + 1, ARENA[0] - 1), (ARENA[0] + 1, ARENA[1] - 1),
                 (ARENA[1] + 1, SUBIDA - 1)]:
        m.tapete(a, b, NOBRE)
    m.tapete(SUBIDA + 3, m.cols - 1, NOBRE - 3, ponta_dir=False)  # ate a borda: emenda com a escadaria


def objetos_da_sala(f):
    f.add("checkpoint", meio(304), Y)
    f.add("vida", meio(327), px(GALERIA))
    f.add("chave", meio(303), px(GALERIA))
    f.add("porta", px(PORTA), Y, nome="PortaAntessala", trancada=True)
    f.add("checkpoint", meio(356), Y)
    lajes(f, (312, 315, 318), GALERIA)
    gaviaozinho(f, 318, NOBRE)
    gaviaozinho(f, 335, GALERIA)
    _duelo(f)


def _duelo(f):
    """A arena e o Rei da fase antiga (as falas e o duelo nao mudam)."""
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
    saida(f, NOBRE - 3, exige_chave_rei=True)
