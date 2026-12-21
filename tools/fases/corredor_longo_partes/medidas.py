"""Medidas do Corredor do Rei (fase 5, scenes/fase4.tscn): o terreo (F), os andares acima e abaixo dele e
as colunas de cada trecho."""
from gerar_partes.tiles import px
from gerar_partes.valores_godot import NPA, R2

COLUNAS, LINHAS = 400, 45
F = 34  # linha da superficie do terreo, por onde o pato entra e sai
Y = px(F)
ANDAR = 8  # linhas de um piso ao seguinte (7 livres)
BLOCO = 16
# Comeco ao ar livre: o fim do brejo (fase3) chega na base da torre (ver mescla_fim LAJES_SEGUINTE)
FACHADA = (19, 22)  # colunas da fachada; o arco de 3 blocos fica embaixo dela
SOLEIRA = FACHADA[0] - 2  # dali para a direita, pedra inteira (sem tijolo salpicado na lama)
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
# Trechos (colunas): portaria, biblioteca, salao dos lustres e antecamara
PORTARIA, BIBLIOTECA, LUSTRES, ANTECAMARA = (23, 99), (100, 200), (201, 289), (290, 399)
# Grades levadicas: quadros abertas depois que a placa solta (decisao do dono: 4 s)
GRADE_SEGURA = 240


def pedra_na_lama(col):
    """Fracao de pedra no chao do lado de fora (mesma regra que o mescla_fim confere na emenda)."""
    return 1.0 if col >= SOLEIRA else 0.0


def retangulo(x0, y0, x1, y1):
    """Rect2 do Godot (x, y, largura, altura) a partir dos cantos."""
    return R2((x0, y0, x1 - x0, y1 - y0))


def alvo(*caminhos):
    """NodePaths dos nos (como f.add os devolve) a partir de um objeto de qualquer grupo."""
    return NPA(["../../" + caminho for caminho in caminhos])


def guarda(f, nome, caixas, area):
    """Devolve ao inicio a caixa que para fora da area onde o pato precisa dela."""
    f.add("guarda_caixas", 0, 0, nome=nome, caixas=alvo(*caixas), alcance=area, lado=area)


def gaviaozinho(f, coluna, piso, alcance=64.0):
    f.add("gaviaozinho", px(coluna) + BLOCO // 2, px(piso) - 40, alcance=alcance)
