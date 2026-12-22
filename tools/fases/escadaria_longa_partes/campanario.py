"""Trecho 4, o campanario: um sino por andar. Nos andares de piso inteiro a subida e por duas pedras
soltas; nos outros, pedras soltas cruzam o fosso. A badalada derruba todas e empurra o pato."""
from escadaria_longa_partes.andar import ALTURA, andar_da_escadaria
from fases_torre_partes.comum import saida
from gerar_partes.andar import BLOCO, abre, premio, reserva_trecho, sobe_escada
from gerar_partes.tiles import px
from gerar_partes.valores_godot import R2

FOSSO = (13, 14)  # u, largura
PEDRAS_DO_FOSSO = (14, 17, 20, 23)
INTERVALO = 360


def _pedra(f, andar, u, altura):
    """Pedra de 2 blocos com o topo 'altura' blocos acima do piso."""
    f.add("plataforma_cai", px(andar.coluna(u, 2)), andar.y(altura) + BLOCO,
          nome="PedraSino%d" % f.proximo_numero("PedraSino"), tiles_w=2)


def _sino(f, andar, u):
    f.add("sino", andar.x(u), andar.y(ALTURA - 1), nome="Sino%d" % andar.indice, andar=R2(andar.retangulo()),
          intervalo=INTERVALO)
    reserva_trecho(f, andar, u - 1, 4)


def _travessia(f, andar):
    abre(f, andar, *FOSSO)
    for u in PEDRAS_DO_FOSSO:
        _pedra(f, andar, u, 1)
    _sino(f, andar, 20)
    reserva_trecho(f, andar, *FOSSO)
    sobe_escada(f, andar)


def _subida(f, andar):
    abre(f, andar, 28, 6, ALTURA)
    _pedra(f, andar, 34, 3)
    _pedra(f, andar, 30, 6)
    _sino(f, andar, 23)
    reserva_trecho(f, andar, 28, 10)


def monta_campanario(f):
    andares = [andar_da_escadaria(i) for i in range(12, 19)]
    for andar in andares[0:6:2]:
        _subida(f, andar)
    for andar in andares[1:6:2]:
        _travessia(f, andar)
    for andar in (andares[0], andares[4]):
        f.add("checkpoint", andar.x(12), andar.y())
    premio(f, andares[2], "flor")
    premio(f, andares[3], "flor")
    for andar in (andares[2], andares[4]):
        f.add("corvo", andar.x(17), andar.y(5), alcance=48.0)
    _salao_da_saida(f, andares[6])


def _salao_da_saida(f, andar):
    f.add("vida", andar.x(1), andar.y())
    f.mapa.tapete(andar.coluna(20), f.mapa.cols - 1, andar.piso, ponta_dir=False)  # emenda com o vento forte
    f.abertura(f.mapa.cols - 1, andar.piso)
    saida(f, andar.piso)
