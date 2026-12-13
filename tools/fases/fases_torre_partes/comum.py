"""Medidas e pecas comuns das fases da torre: chao, estandartes, aberturas e a placa de saida."""
from gerar_partes.esconderijo import esconderijo
from gerar_partes.tiles import meio, px

F = 15  # linha da superficie do chao nas fases de 18 linhas (y = 240)
SAIDA_DA_BORDA = 120  # px da placa ate a borda direita (2-3 s andando ate sair da tela)


def estandartes(f, cols, y=48):
    for c in cols:
        f.add("decoracao", meio(c), y, tipo=14)


def aberturas(f, chao_esq, chao_dir):
    """Aberturas nas paredes: o pato entra andando pela esquerda e sai pela direita."""
    f.abertura(0, chao_esq)
    f.abertura(f.mapa.cols - 1, chao_dir)


def saida(f, chao, **props):
    return f.add("saida", f.mapa.cols * 16 - SAIDA_DA_BORDA, px(chao), nome="Saida", **props)


def pena_escondida(f, col_de=None, col_ate=None, acima_de=None):
    """Esconderijo da pena dourada (pilar falso, gerar_partes/esconderijo.py) entre as colunas
    col_de e col_ate (padrao: a fase toda), procurando do meio da faixa para o fim e de baixo
    para cima, para nao ficar logo na entrada. acima_de: so linhas acima desta (corredores: fora do
    piso principal, por onde o pato passa sempre)."""
    a = 0 if col_de is None else col_de
    b = f.mapa.cols if col_ate is None else col_ate
    meio_da_faixa = (a + b) // 2
    colunas = list(range(meio_da_faixa, b)) + list(range(a, meio_da_faixa))
    ultima = f.mapa.rows - 1 if acima_de is None else acima_de - 1
    return esconderijo(f, colunas, range(ultima, 1, -1))
