"""Medidas do Poco Alto (fase 9): o poco vai do fundo a sala do portao, com salas cavadas dos dois lados.
As linhas sao superficies (de piso ou de agua), de baixo para cima."""
from gerar_partes.tiles import px

COLUNAS, LINHAS = 60, 184
BASE = 178
POCO = (18, 41)  # primeira e ultima coluna do poco
NIVEL_GALERIAS, NIVEL_BALDES, NIVEL_DA_BOCA = 152, 131, 14
SALA_DO_PORTAO = 12
AGUA = "../../Agua/AguaDoPoco"


def cava(f, c0, piso, c1, altura):
    """Sala com o piso na linha 'piso' e 'altura' linhas de vao."""
    f.mapa.vazio(c0, piso - altura, c1, piso - 1)


def laje(f, linha, c0, c1):
    f.mapa.bloco(c0, linha, c1, linha)


def pedra_solta(f, linha, coluna, largura=2):
    f.add("plataforma_cai", px(coluna), px(linha + 1), nome="Pedra%d" % f.proximo_numero("Pedra"), tiles_w=largura)


def reserva(f, c0, linha_de_cima, c1, linha_de_baixo):
    """Area de um mecanismo: sem enfeite nem tocha."""
    f.sem_enfeite.append((px(c0), px(linha_de_cima), px(c1 + 1), px(linha_de_baixo)))
