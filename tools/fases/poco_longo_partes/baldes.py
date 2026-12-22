"""Trecho 3, os baldes e a roda: acima da agua, a bica enche um balde, que desce e ergue o outro com o
pato. No meio, a roda d'agua so gira depois de aberto o registro dela; no fim, o registro da cheia."""
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NPA
from poco_longo_partes.medidas import AGUA, cava, laje, reserva

CHEGADA, SEGUNDO, TERCEIRO, QUARTO, REGISTRO_DA_CHEIA = 129, 119, 103, 94, 86
RAIO_DA_RODA = 72
CENTRO_DA_RODA = 584  # px: a roda ocupa ate a parede da direita


def _par(f, x_da_bica, linha_do_alto, distancia, linha_do_pato, curso):
    """O balde da bica comeca no alto; o do pato, embaixo, a 'distancia' px de lado."""
    f.add("baldes_bica", x_da_bica, px(linha_do_alto), nome="Baldes%d" % f.proximo_numero("Baldes"),
          distancia=float(distancia), desnivel=float(px(linha_do_pato - linha_do_alto)), curso=float(curso),
          altura_roldanas=48.0)
    esquerda = min(x_da_bica, x_da_bica + distancia) // 16 - 1
    direita = max(x_da_bica, x_da_bica + distancia) // 16
    reserva(f, esquerda, linha_do_alto - 5, direita, linha_do_pato + 2)


def _chegada(f):
    laje(f, CHEGADA, 18, 23)
    cava(f, 12, CHEGADA, 17, 5)
    f.add("checkpoint", meio(14), px(CHEGADA))
    _par(f, 480, SEGUNDO, -64, CHEGADA, 160)


def _segundo_andar(f):
    laje(f, SEGUNDO, 32, 41)
    cava(f, 42, SEGUNDO, 55, 6)
    f.add("checkpoint", meio(44), px(SEGUNDO))
    f.add("gaviaozinho", meio(49), px(SEGUNDO) - 20, alcance=40.0)
    f.add("flor", meio(54), px(SEGUNDO))
    laje(f, SEGUNDO - 3, 39, 41)
    laje(f, SEGUNDO - 6, 33, 36)
    _par(f, 432, TERCEIRO, 64, SEGUNDO - 6, 160)


def _terceiro_andar(f):
    """O registro fica na galeria; a volta para a roda passa por cima do balde da bica."""
    laje(f, TERCEIRO, 18, 24)
    laje(f, TERCEIRO, 33, 41)
    cava(f, 4, TERCEIRO, 17, 6)
    f.add("checkpoint", meio(15), px(TERCEIRO))
    f.add("gaviaozinho", meio(12), px(TERCEIRO) - 20, alcance=32.0)
    f.add("vida", meio(5), px(TERCEIRO))
    centro = px(TERCEIRO - 1) - RAIO_DA_RODA
    roda = f.add("roda_dagua", CENTRO_DA_RODA, centro, nome="RodaDagua", raio=float(RAIO_DA_RODA), estrados=3,
                 periodo=480, sentido=-1)
    f.add("acionador_toque", meio(8), px(TERCEIRO), nome="RegistroDaRoda", so_liga=True, alvos=NPA(["../../" + roda]))
    reserva(f, 31, QUARTO - 5, 41, TERCEIRO)


def _quarto_andar(f):
    laje(f, QUARTO, 22, 30)
    f.add("flor", meio(28), px(QUARTO))
    f.add("corvo", meio(30), px(QUARTO - 6), alcance=64.0)
    _par(f, 400, QUARTO - 10, -80, QUARTO, 128)


def _sala_da_cheia(f):
    piso = REGISTRO_DA_CHEIA
    cava(f, 4, piso, 17, 7)
    f.add("checkpoint", meio(14), px(piso))
    f.add("flor", meio(4), px(piso))  # atras do registro: quem quer a flor ja solta a cheia
    f.add("acionador_toque", meio(6), px(piso), nome="Registro3", so_liga=True, alvos=NPA([AGUA]))


def monta_baldes(f):
    _chegada(f)
    _segundo_andar(f)
    _terceiro_andar(f)
    _quarto_andar(f)
    _sala_da_cheia(f)
