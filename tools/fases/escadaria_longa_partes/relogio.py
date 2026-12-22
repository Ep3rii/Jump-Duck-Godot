"""Trecho 3, a casa do relogio: rodas grandes levam ao andar de cima e rodas pequenas cruzam os
fossos. Depois de uma roda grande a abertura e larga: o andar seguinte comeca mais adiante."""
from escadaria_longa_partes.andar import ALTURA, andar_da_escadaria
from gerar_partes.andar import BLOCO, abre, premio, reserva, reserva_trecho, sobe_escada
from gerar_partes.tiles import px

RAIO_GRANDE, RAIO_PEQUENO = 72, 40
ABERTURA_DA_RODA = (24, 12)  # u, largura: o raio mais meio estrado e meio pato de cada lado
FOSSO = (17, 11)  # u, largura


def _elevador(f, andar, estrados, sentido):
    abre(f, andar, *ABERTURA_DA_RODA, altura=ALTURA)
    x = andar.x(*ABERTURA_DA_RODA)
    y = andar.y(1) - RAIO_GRANDE
    f.add("roda_relogio", x, y, raio=float(RAIO_GRANDE), estrados=estrados, periodo=480, sentido=sentido)
    folga = RAIO_GRANDE + 2 * BLOCO
    reserva(f, x - folga, y - folga, x + folga, y + folga)


def _travessia(f, andar):
    """A roda pequena gira de modo que o estrado de baixo leva para a frente."""
    abre(f, andar, *FOSSO)
    f.add("roda_relogio", andar.x(*FOSSO), andar.y(1) - RAIO_PEQUENO, raio=float(RAIO_PEQUENO), estrados=3,
          periodo=360, sentido=-andar.sentido)
    reserva_trecho(f, andar, FOSSO[0] - 1, FOSSO[1] + 2)


def monta_relogio(f):
    andares = [andar_da_escadaria(i) for i in range(6, 12)]
    f.add("checkpoint", andares[0].x(12), andares[0].y())
    for andar, estrados, sentido in ((andares[0], 4, 1), (andares[2], 3, 1), (andares[4], 2, -1)):
        _elevador(f, andar, estrados, sentido)
    for andar in andares[1::2]:
        _travessia(f, andar)
        sobe_escada(f, andar)
    premio(f, andares[2], "flor")
    for andar in (andares[2], andares[4]):
        f.add("gaviaozinho", andar.x(18), px(andar.piso) - 20, alcance=32.0)
