"""Trecho 2, as galerias alagadas: a agua cobriu o fundo e abriu os tetos. Mergulho pela direita ate a
alavanca, mergulho pela esquerda ate o segundo registro; em cada tunel, um bolsao de ar logo na entrada
(o folego da para uns 20 blocos)."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NPA, R2I
from poco_longo_partes.fundo_seco import GALERIA_ALTA
from poco_longo_partes.medidas import AGUA, cava, laje, reserva

TETO = GALERIA_ALTA - 6
SALA_ESQUERDA, SALA_DIREITA, ALAVANCA = 150, 148, 150
TRAVES = ((141, 18, 30), (136, 29, 41))  # na segunda subida: contorna-se uma por um lado, outra pelo outro


def _bolsao(f, coluna):
    f.mapa.vazio(coluna, TETO - 1, coluna + 2, TETO - 1)
    f.add("bolsao_de_ar", px(coluna), px(TETO - 1), nome="Bolsao%d" % f.proximo_numero("Bolsao"), tiles_w=3)
    reserva(f, coluna, TETO - 1, coluna + 2, TETO + 1)


def _tunel_da_alavanca(f):
    m = f.mapa
    _bolsao(f, 43)
    m.vazio(54, ALAVANCA - 4, 57, TETO - 1)
    m.bloco(56, ALAVANCA, 57, TETO - 1)
    f.add("acionador_toque", meio(57), px(ALAVANCA), nome="AlavancaDoTunel", aparencia="alavanca", so_liga=True,
          alvos=NPA(["../GradeDoTunel"]))
    reserva(f, 54, ALAVANCA - 4, 57, TETO)


def _tunel_do_registro(f):
    m = f.mapa
    _bolsao(f, 14)
    cava(f, 1, SALA_ESQUERDA, 16, 6)
    m.vazio(1, SALA_ESQUERDA, 3, TETO - 1)
    m.bloco(15, SALA_ESQUERDA - 3, 16, SALA_ESQUERDA - 1)
    m.vazio(17, SALA_ESQUERDA - 6, 17, SALA_ESQUERDA - 4)
    f.add("porta", px(17), px(SALA_ESQUERDA - 3), nome="GradeDaSala", estilo_grade=True)
    f.add("flor", meio(8), px(SALA_ESQUERDA))
    f.add("checkpoint", meio(5), px(SALA_ESQUERDA))
    f.add("acionador_toque", meio(12), px(SALA_ESQUERDA), nome="Registro2", so_liga=True,
          alvos=NPA([AGUA, "../GradeDaSala"]))
    reserva(f, 1, SALA_ESQUERDA - 1, 4, TETO)


def _premios_das_caixas(f):
    """Quatro blocos acima da agua: so de cima de uma caixa. (Quem perder a caixa volta a nado depois.)"""
    laje(f, SALA_DIREITA, 18, 19)
    f.add("flor", meio(18), px(SALA_DIREITA))
    cava(f, 42, SALA_DIREITA, 51, 5)
    f.add("vida", meio(48), px(SALA_DIREITA))
    f.add("parede_falsa", 0, 0, nome="ParedeFalsa", celulas=R2I((52, SALA_DIREITA - 2, 1, 2)))
    f.add("pena_dourada", meio(52), px(SALA_DIREITA), nome="PenaDourada")


def monta_galerias_alagadas(f):
    _tunel_da_alavanca(f)
    _tunel_do_registro(f)
    _premios_das_caixas(f)
    for linha, c0, c1 in TRAVES:
        laje(f, linha, c0, c1)
