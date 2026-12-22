"""Trecho 1, a torre das janelas: a alavanca fecha umas venezianas e abre outras. Dois fossos so se
passam escolhendo por onde o vento sopra (medidos com o pulo duplo, 124 px sem vento):
  FOSSO_A_FAVOR  144 px, so com o vento nas costas;
  FOSSO_CONTRA    96 px, impossivel com o vento na cara."""
from gerar_partes.andar import abre, bloco, premio, reserva_trecho, sobe_escada
from gerar_partes.tiles import px
from gerar_partes.valores_godot import NPA
from vento_longo_partes.medidas import ALTURA_JANELAS, andar_da_janela

FOSSO_A_FAVOR, FOSSO_CONTRA = 9, 6
FORCA_A_FAVOR, FORCA_CONTRA = 0.7, 1.2
ALTO_DO_VENTO = 6  # linhas da area do vento
JANELA_ACIMA = 3  # blocos do piso ao peitoril


def _vento_da_janela(f, andar, nome, trecho, a_favor, aberta):
    """Janela no fim (vento contra) ou no comeco (a favor) do trecho, e a area que ela sopra."""
    u, largura = trecho
    direita = andar.para_direita == a_favor
    vento = f.add("vento", px(andar.coluna(u, largura)), andar.y(), nome="Vento" + nome, tiles_w=largura,
                  tiles_h=ALTO_DO_VENTO, direcao=0 if direita else 1, aceleracao=0.05,
                  forca=FORCA_A_FAVOR if a_favor else FORCA_CONTRA, vendaval=not a_favor)
    janela = f.add("veneziana", andar.x(u if a_favor else u + largura - 2, 2), andar.y(JANELA_ACIMA),
                   nome="Janela" + nome, aberta=aberta, ventos=NPA(["../../" + vento]))
    reserva_trecho(f, andar, u, largura)
    return janela


def _respiro(f, andar, nome, u, alto, aberta):
    """Corrente que sobe por uma grade de 4 blocos no piso."""
    vento = f.add("vento", px(andar.coluna(u, 4)), andar.y(), nome="Vento" + nome, tiles_w=4, tiles_h=alto,
                  direcao=2, forca=0.5)
    reserva_trecho(f, andar, u, 4)
    return f.add("veneziana", andar.x(u, 4), andar.y() + 8, nome="Janela" + nome, aparencia="respiro",
                 aberta=aberta, ventos=NPA(["../../" + vento]))


def _alavanca(f, andar, u, altura, alvos):
    f.add("acionador_toque", andar.x(u), andar.y(altura), nome="Alavanca%d" % f.proximo_numero("Alavanca"),
          aparencia="alavanca", alvos=NPA(["../../" + alvo for alvo in alvos]))
    reserva_trecho(f, andar, u - 1, 3)


def _entrada(f, andar):
    """Primeira rajada, sem perigo: so para sentir o vento na cara."""
    f.mapa.tapete(0, 5, andar.piso, ponta_esq=False)  # emenda com a escadaria
    f.abertura(0, andar.piso)
    f.add("player", 56, andar.y())
    f.add("vento", px(andar.coluna(20, 24)), andar.y(), nome="RajadaEntrada", tiles_w=24, tiles_h=ALTO_DO_VENTO,
          direcao=1, forca=0.5, rajada=True)
    f.add("veneziana", andar.x(44, 2), andar.y(JANELA_ACIMA), nome="JanelaEntrada")
    f.add("flor", andar.x(25), andar.y())
    f.add("gaviaozinho", andar.x(34), andar.y() - 20, alcance=40.0)
    sobe_escada(f, andar)


def _vento_na_cara(f, andar, andar_seguinte):
    """A alavanca fica atras de quem chega: fecha o vento daqui e abre o do andar de cima."""
    abre(f, andar, 26, FOSSO_CONTRA)
    abre(f, andar_seguinte, 24, FOSSO_A_FAVOR)
    contra = _vento_da_janela(f, andar, "Contra", (20, 24), a_favor=False, aberta=True)
    favor = _vento_da_janela(f, andar_seguinte, "Favor", (14, 23), a_favor=True, aberta=False)
    _alavanca(f, andar, 2, 0, [contra, favor])
    f.add("gaviaozinho", andar.x(41), andar.y() - 20, alcance=32.0)
    sobe_escada(f, andar)
    sobe_escada(f, andar_seguinte)


def _respiros(f, andar):
    """Um fosso que pulo nenhum passa e um vento so para dois respiros: o primeiro leva a prateleira que
    cruza o fosso; o segundo, ao andar de cima. Uma alavanca de cada lado, para nunca prender."""
    abre(f, andar, 21, 15)
    bloco(f, andar, 20, 17, 5)
    subida = _respiro(f, andar, "Subida", 16, 7, aberta=False)
    abre(f, andar, 45, 4, ALTURA_JANELAS)
    saida = _respiro(f, andar, "Saida", 45, 11, aberta=True)
    for u in (12, 52):
        bloco(f, andar, u, 2, 1)
        _alavanca(f, andar, u, 1, [subida, saida])
    premio(f, andar, "vida")


def _dois_ventos(f, andar):
    """Os dois fossos no mesmo andar e as duas janelas no mesmo eixo: abre para um, fecha para o outro."""
    abre(f, andar, 22, FOSSO_A_FAVOR)
    abre(f, andar, 40, FOSSO_CONTRA)
    favor = _vento_da_janela(f, andar, "Costas", (18, 15), a_favor=True, aberta=False)
    contra = _vento_da_janela(f, andar, "Frente", (37, 12), a_favor=False, aberta=False)
    for u in (16, 34):
        _alavanca(f, andar, u, 0, [favor, contra])
    premio(f, andar, "flor", u=2)
    sobe_escada(f, andar)


def monta_janelas(f):
    andares = [andar_da_janela(i) for i in range(5)]
    _entrada(f, andares[0])
    _vento_na_cara(f, andares[1], andares[2])
    f.add("checkpoint", andares[2].x(11), andares[2].y())
    f.add("gaviaozinho", andares[2].x(42), andares[2].y() - 20, alcance=32.0)
    premio(f, andares[2], "flor")
    _respiros(f, andares[3])
    _dois_ventos(f, andares[4])
