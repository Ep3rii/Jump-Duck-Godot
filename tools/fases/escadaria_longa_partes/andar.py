"""Um andar da parte alta da Escadaria, em colunas 'u' contadas no sentido em que o pato anda (0 =
parede de onde ele vem, 37 = parede para onde vai). Os andares alternam o sentido: a mesma peca
serve para os dois lados."""
from gerar_partes.tiles import px

COLUNAS, LINHAS = 40, 237
ANTIGA = 156  # a base da fase (a escadaria antiga) desceu estas linhas
ALTURA = 9  # linhas de um piso ao seguinte
ANDARES = 19  # o ultimo e o salao da saida
BLOCO = 16
ULTIMO_U = 37


class Andar:
    def __init__(self, indice):
        self.indice = indice
        self.piso = 16 + ANTIGA - ALTURA * indice  # linha da superficie
        self.para_direita = indice % 2 == 0

    @property
    def sentido(self):
        return 1 if self.para_direita else -1

    def linha(self, altura):
        """Linha cuja borda de cima fica 'altura' blocos acima do piso."""
        return self.piso - altura

    def y(self, altura=0):
        return px(self.linha(altura))

    def coluna(self, u, largura=1):
        """Coluna mais a esquerda do trecho u .. u + largura - 1."""
        return 1 + u if self.para_direita else 38 - (u + largura - 1)

    def x(self, u, largura=1):
        """Meio do trecho u .. u + largura - 1, em px."""
        return px(self.coluna(u, largura)) + BLOCO * largura // 2

    def retangulo(self):
        """O andar inteiro em px: (x, y, largura, altura)."""
        return (px(1), px(self.piso - ALTURA + 1), px(38), px(ALTURA - 1) + 1)


def bloco(f, andar, u, largura, altura, linhas=1):
    """Pedra de 'linhas' de grossura com a superficie 'altura' blocos acima do piso."""
    coluna = andar.coluna(u, largura)
    f.mapa.bloco(coluna, andar.linha(altura), coluna + largura - 1, andar.linha(altura) + linhas - 1)


def abre(f, andar, u, largura, altura=0):
    """Tira o piso (altura 0) ou o teto (altura ALTURA) no trecho."""
    coluna = andar.coluna(u, largura)
    f.mapa.vazio(coluna, andar.linha(altura), coluna + largura - 1, andar.linha(altura))


def reserva(f, x0, y0, x1, y1):
    """Area de um mecanismo: sem enfeite nem tocha."""
    f.sem_enfeite.append((x0, y0, x1, y1))


def reserva_trecho(f, andar, u, largura):
    x0 = px(andar.coluna(u, largura))
    reserva(f, x0, andar.y(ALTURA) + BLOCO, x0 + BLOCO * largura, andar.y())


def pisos(f):
    """Um piso inteiro por andar; cada trecho abre so o que precisa."""
    for indice in range(1, ANDARES):
        andar = Andar(indice)
        f.mapa.bloco(1, andar.piso, 38, andar.piso)


def sobe_escada(f, andar):
    """O lance comeca junto da parede do fim e volta por cima do caminho: quem chega em cima ja sai
    andando no sentido do andar seguinte. O canto atras da abertura guarda premios."""
    abre(f, andar, 28, 6, ALTURA)
    f.fundo.lance(andar.coluna(36), andar.piso, ALTURA, -andar.sentido)
    reserva_trecho(f, andar, 28, 10)


def premio(f, andar, tipo, **props):
    """Item no canto atras da abertura (a esquerda de quem chega): pede o pulo de volta."""
    f.add(tipo, andar.x(1), andar.y(), **props)
