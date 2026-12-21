"""Medidas da Sala do Trono (fase 6, scenes/fase5.tscn): o andar nobre (NOBRE) e onde ficam a galeria do
banquete, a boca da adega, o claustro e a sala; os outros andares descem de ANDAR em ANDAR linhas."""
from gerar_partes.tiles import px
from gerar_partes.valores_godot import R2

COLUNAS, LINHAS = 400, 43
NOBRE = 16
ANDAR = 8  # linhas de um piso ao seguinte (7 livres)
ENTRADA = NOBRE + 2 * ANDAR  # o pato chega por baixo e sobe o banquete em ziguezague
Y = px(NOBRE)
BANQUETE, ADEGA, CLAUSTRO, ANTESSALA = (0, 100), (101, 199), (200, 299), (300, 359)
# a arena do duelo de sempre (24 colunas, 208 px de altura) e a subida ate a placa
ARENA = (360, 383)
SUBIDA = 386
TETO = NOBRE - ANDAR  # ultima linha do bloco do teto do banquete e da adega
TETO_SALA = NOBRE - 14
BLOCO = 16


def area(col0, linha0, col1, linha1):
    """Rect2 em px das colunas col0..col1 e linhas linha0..linha1."""
    return R2((px(col0), px(linha0), px(col1 - col0 + 1), px(linha1 - linha0 + 1)))


def lajes(f, colunas, piso):
    """Pedras que caem (2 blocos), com o topo 1 bloco acima do piso."""
    for coluna in colunas:
        f.add("plataforma_cai", px(coluna), px(piso), tiles_w=2)


def gaviaozinho(f, coluna, piso, alcance=64.0):
    f.add("gaviaozinho", px(coluna) + BLOCO // 2, px(piso) - 40, alcance=alcance)
