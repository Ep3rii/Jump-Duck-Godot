"""Um andar das fases verticais em zigue-zague, em colunas 'u' contadas no sentido em que o pato anda
(0 = parede de onde ele vem, ultimo_u = parede para onde vai). Os andares alternam o sentido: a mesma
peca serve para os dois lados."""
from gerar_partes.tiles import px

BLOCO = 16


class Andar:
    def __init__(self, indice, piso, colunas, altura):
        self.indice = indice
        self.piso = piso  # linha da superficie
        self.altura = altura  # linhas ate o piso de cima
        self.para_direita = indice % 2 == 0
        self.ultimo_u = colunas - 3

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
        return 1 + u if self.para_direita else self.ultimo_u + 1 - (u + largura - 1)

    def x(self, u, largura=1):
        """Meio do trecho u .. u + largura - 1, em px."""
        return px(self.coluna(u, largura)) + BLOCO * largura // 2

    def retangulo(self):
        """O andar inteiro em px: (x, y, largura, altura)."""
        return (px(1), px(self.piso - self.altura + 1), px(self.ultimo_u + 1), px(self.altura - 1) + 1)


def bloco(f, andar, u, largura, altura, linhas=1):
    """Pedra de 'linhas' de grossura com a superficie 'altura' blocos acima do piso."""
    coluna = andar.coluna(u, largura)
    f.mapa.bloco(coluna, andar.linha(altura), coluna + largura - 1, andar.linha(altura) + linhas - 1)


def abre(f, andar, u, largura, altura=0, linhas=1):
    """Tira o piso (altura 0) ou o teto (altura do andar) no trecho."""
    coluna = andar.coluna(u, largura)
    f.mapa.vazio(coluna, andar.linha(altura), coluna + largura - 1, andar.linha(altura) + linhas - 1)


def reserva(f, x0, y0, x1, y1):
    """Area de um mecanismo: sem enfeite nem tocha."""
    f.sem_enfeite.append((x0, y0, x1, y1))


def reserva_trecho(f, andar, u, largura):
    x0 = px(andar.coluna(u, largura))
    reserva(f, x0, andar.y(andar.altura) + BLOCO, x0 + BLOCO * largura, andar.y())


def sobe_escada(f, andar, grossura=1):
    """O lance comeca junto da parede do fim e volta por cima do caminho: quem chega em cima ja sai
    andando no sentido do andar seguinte. O canto atras da abertura guarda premios.
    grossura = linhas do piso de cima."""
    fim, altura = andar.ultimo_u, andar.altura
    abre(f, andar, fim - altura, altura - 3, altura, grossura)
    f.fundo.lance(andar.coluna(fim - 1), andar.piso, altura, -andar.sentido)
    reserva_trecho(f, andar, fim - altura, altura + 1)


def premio(f, andar, tipo, u=1, **props):
    """Item no canto atras da abertura (a esquerda de quem chega): pede o pulo de volta."""
    f.add(tipo, andar.x(u), andar.y(), **props)
