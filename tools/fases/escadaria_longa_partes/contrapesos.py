"""Trecho 2, o poco dos contrapesos: travessias (o prato desce com o pato e ergue o outro) e subidas
em que so o peso da caixa segura o prato no alto."""
from escadaria_longa_partes.andar import ALTURA, andar_da_escadaria
from gerar_partes.andar import BLOCO, abre, bloco, premio, reserva, reserva_trecho, sobe_escada
from gerar_partes.valores_godot import NPA, R2, R2I

FOSSO = (14, 12)  # u, largura: 192 px, nem o pulo duplo passa sem os pratos
CURSO = 48.0


def _par(f, andar, u, distancia, altura, desnivel):
    """Contrapeso com o primeiro prato (3 blocos) em u, 'distancia' blocos adiante o segundo."""
    folga_do_teto = (ALTURA - 1 - altura) * BLOCO - 14
    f.add("contrapeso", andar.x(u, 3), andar.y(altura), distancia=float(distancia * BLOCO * andar.sentido),
          desnivel=float(desnivel), curso=CURSO, altura_roldanas=float(folga_do_teto))


def _travessia(f, andar):
    """Os pratos vao de 2 blocos acima do piso a 1 abaixo: mais baixo, o do andar de cima viraria atalho
    para quem esta na prateleira da caixa."""
    abre(f, andar, *FOSSO)
    _par(f, andar, 15, 6, 2, CURSO)
    reserva_trecho(f, andar, 13, 14)


def _subida(f, andar, caixa_no_chao):
    """Prateleira com a caixa entre os dois pratos: empurrada de volta, a caixa desce o do lado da chegada
    e o da saida sobe ate alcancar o andar de cima (a 3 blocos da prateleira: o teto corta o pulo alto)."""
    abre(f, andar, 28, 6, ALTURA)
    bloco(f, andar, 24, 2, 2, linhas=2)
    bloco(f, andar, 17, 7, 4)
    _par(f, andar, 14, 13, 4, 16)
    lugar = (12, 0) if caixa_no_chao else (20, 4)
    caixa = f.add("caixa", andar.x(lugar[0]), andar.y(lugar[1]), nome="CaixaPeso%d" % andar.indice)
    x, y, largura, altura = andar.retangulo()
    f.add("guarda_caixas", 0, 0, nome="GuardaPeso%d" % andar.indice, caixas=NPA(["../../" + caixa]),
          alcance=R2((x, y, largura, altura)), lado=R2((x, y, largura, altura)))
    reserva_trecho(f, andar, 12, 26)


def _pena(f, andar):
    """Prateleira no canto, 1 bloco acima do prato erguido e 4 acima dele em repouso (o pulo duplo sobe
    3). O piso de cima abre ali para o pato caber; a pena fica atras de uma parede falsa."""
    abre(f, andar, 34, 4, ALTURA)
    bloco(f, andar, 34, 4, 7)
    celulas = (andar.coluna(36), andar.linha(8), 1, 1)
    bloco(f, andar, 36, 2, 8)
    f.add("parede_falsa", 0, 0, nome="ParedeFalsa", celulas=R2I(celulas))
    f.add("pena_dourada", andar.x(36), andar.y(7), nome="PenaDourada")
    # a parede falsa some da colisao no jogo: enfeite em cima dela ficaria flutuando
    x0 = andar.x(34, 4) - 2 * BLOCO
    reserva(f, x0, andar.y(10), x0 + 4 * BLOCO, andar.y(7))


def monta_contrapesos(f):
    andares = [andar_da_escadaria(i) for i in range(6)]
    f.add("checkpoint", andares[0].x(12), andares[0].y())
    _subida(f, andares[0], caixa_no_chao=False)
    _travessia(f, andares[1])
    sobe_escada(f, andares[1])
    _subida(f, andares[2], caixa_no_chao=True)
    _travessia(f, andares[3])
    sobe_escada(f, andares[3])
    premio(f, andares[3], "flor")
    _subida(f, andares[4], caixa_no_chao=False)
    _pena(f, andares[4])
    _travessia(f, andares[5])
    sobe_escada(f, andares[5])
