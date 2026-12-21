"""Fase 6 (fase5): A SALA DO TRONO (ver a docstring do fases_torre.py)."""
import enfeites_torre as et
from fases_torre_partes.comum import F, aberturas, estandartes, pena_escondida, saida
from gerar_partes.decor_torre import ARMADURA, CANDELABRO, ESCUDO, QUADROS, RETRATO, TAPECARIA, VASO
from gerar_partes.fase import Fase
from gerar_partes.tiles import meio, px
from gerar_partes.tochas import tochas_auto
from gerar_partes.valores_godot import NP, PSA, PV2, R2

# depois do duelo: uma pequena subida (escada de 3 degraus) ate o patamar da placa de saida
SUBIDA = 100


def _terreno_e_tapetes(f, m, Y):
    m.chao(1, 15, F)
    m.escada_sobe(16, F, 2)
    m.chao(18, 27, F - 2)
    m.escada_desce(28, F - 2, 2)
    m.chao(30, 35, F)
    # buraco com plataformas que caem
    m.chao(42, 116, F)
    m.bloco(48, 12, 52, 12)  # ressalto alto (flor): 48 px, pulo duplo (64 px ja nao alcanca)
    # arena do trono: colunas 74..97 (384 px), portoes com lintel em cima
    m.bloco(74, 2, 74, 11)
    m.bloco(97, 2, 97, 11)
    m.escada_sobe(SUBIDA, F, 3)
    m.chao(SUBIDA + 3, m.cols - 2, F - 3)
    aberturas(f, F, F - 3)

    # o tapete do comeco vem da borda (sem ponta): emenda com o fim do corredor (fase4)
    m.tapete(0, 15, F, ponta_esq=False)
    for a, b in [(30, 35), (42, 73), (75, 96)]:
        m.tapete(a, b, F)
    m.tapete(19, 26, F - 2)
    m.tapete(98, SUBIDA - 1, F)
    m.tapete(SUBIDA + 3, m.cols - 1, F - 3, ponta_dir=False)  # ate a borda: emenda com a escadaria
    estandartes(f, [6, 22, 32, 46, 60, 70, 80, 86, 91, 104, 110])
    f.add("decoracao", meio(93), Y, tipo=13)  # o trono


def _objetos(f, Y):
    f.add("player", 72, Y)
    f.add("dica", meio(8), Y, texto="A SALA DO TRONO DO REI GAVIÃO.|SILÊNCIO... ELE ESTÁ POR PERTO!")
    f.add("gaviaozinho", meio(23), 128)
    f.add("flor", meio(25), px(F - 2))
    # pedra que cai 1 bloco acima do chao (a 32 px pediria o pulo duplo com o pulo novo)
    f.add("plataforma_cai", px(38), px(15), tiles_w=2)
    f.add("checkpoint", meio(45), Y)
    f.add("flor", meio(50), px(12))
    f.add("gaviaozinho", meio(58), 152)
    f.add("vida", meio(62), Y)
    f.add("checkpoint", meio(68), Y)
    f.add("flor", meio(78), Y)
    arena_x = px(74)
    f.add("gaviao_chefe", 1504, 200, nome="Gaviao", duelo=True, limite_esq=float(arena_x + 16),
          limite_dir=float(px(97)), chao=float(Y), altura_voo=122.0,
          falas_inicio=PSA(["REI GAVIÃO: ORA, ORA... O PATINHO DA FAZENDA!",
                            "VEIO BUSCAR A PATA? ANTES TERÁ QUE ME VENCER!"]),
          falas_fim=PSA(["REI GAVIÃO: HUNF! VOCÊ É MAIS FORTE DO QUE PARECE...",
                         "SE QUER SUA AMADA, SUBA ATÉ O TOPO DA TORRE!",
                         "ISSO SE TIVER CORAGEM! HA HA HA!"]))
    f.add("arena_chefe", 0, 0, nome="ArenaChefe", retangulo=R2((arena_x, 32, 384, 224)),
          tipo_portao="torre", portoes_entrada=PV2([(arena_x, Y)]),
          portoes_saida=PV2([(px(97), Y)]), chefe=NP("../../Entidades/Gaviao"),
          espera_saida=20, vence_pela_chave_do_rei=True)  # a saida abre quando o pato pega a chave


def _enfeita_sala(f):
    """Salao nobre (pedido 2026-12-21): armaduras, candelabros e vasos, retratos do Rei e
    tapecarias. A arena do duelo (colunas 74..97) fica livre."""
    H = f.mapa.rows * 16
    for regiao in ((0, 0, px(73), H), (px(99), 0, f.mapa.cols * 16, H)):
        et.pecas_de_chao(f, regiao, [ARMADURA, VASO, CANDELABRO, VASO], passo=136, largura_min=5)
        et.pecas_de_parede(f, regiao, [RETRATO, TAPECARIA, QUADROS, ESCUDO], dist=128)


def sala_do_trono():
    f = Fase("fase5", 118, 18, hora=3, andar=1, tema=7, tema_seguinte=8)
    m = f.mapa
    m.moldura()
    Y = px(F)
    _terreno_e_tapetes(f, m, Y)
    _objetos(f, Y)
    # fim estendido: a placa da escadaria no alto da subida (so com a chave dourada na mao)
    saida(f, F - 3, exige_chave_rei=True)
    # nada de tocha dentro da arena (as grades e o trono ja enchem a tela)
    tochas_auto(f, evita=[(px(74), 0, px(98), px(F))])
    pena_escondida(f, col_ate=70, acima_de=15)  # fora da arena do duelo e do piso do corredor
    _enfeita_sala(f)
    return f
