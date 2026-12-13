"""Medidas e pecas comuns das fases da torre: chao, estandartes, aberturas e a placa de saida."""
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
