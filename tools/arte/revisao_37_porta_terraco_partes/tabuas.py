"""Tabuas verticais das duas folhas e as FRESTAS entre elas, por onde vaza a luz do ceu do
terraco (o poente atras da porta). Cada folha tem 3 tabuas de 6 px; a fresta do meio (entre as
folhas) e a mais aberta; as outras abrem em trechos, com a madeira em volta tingida pela luz."""
from itertools import product

from revisao_30_portao_partes.cores import LINHA_MAD, MAD, MAD_LUZ, MAD_SOMBRA
from revisao_30_portao_partes.medidas import CHAO, SEAM, VAO, VAO_X0, VAO_X1
from revisao_37_porta_terraco_partes.cores import FRESTA, FRESTA_FORTE, HALO

JUNTAS = (5, 11)                       # u (0 = dobradica) das juntas entre as tabuas
FRESTA_DO_MEIO = SEAM                  # 1a coluna da folha direita: a fresta entre as folhas
COLUNAS_DAS_FRESTAS = (VAO_X0 + 5, VAO_X0 + 11, FRESTA_DO_MEIO, VAO_X1 - 11, VAO_X1 - 5)
FAIXA_DE_LUZ = 5                       # linhas da faixa clara que desce pelas frestas (quadros 0-3)
MADEIRA = (MAD, MAD_LUZ, MAD_SOMBRA)


def u_da_coluna(x):
    """(u, esquerda): u = colunas a partir da dobradica da folha da coluna x."""
    esq = x < SEAM
    return (x - VAO_X0 if esq else VAO_X1 - x), esq


def fresta_aberta(x, y):
    """A fresta da coluna x deixa passar luz na linha y? (trechos abertos e fechados)."""
    if x not in COLUNAS_DAS_FRESTAS or y >= CHAO - 2:
        return False
    if x == FRESTA_DO_MEIO:
        return y % 9 != 4
    k = COLUNAS_DAS_FRESTAS.index(x)
    return (y + 11 * k) % 9 < 6


def _cor_da_tabua(x, y):
    u, esq = u_da_coluna(x)
    if u in JUNTAS:
        return LINHA_MAD
    if u == 17:
        return MAD_SOMBRA if esq else LINHA_MAD
    if u in (0, 6, 12):
        return MAD_LUZ                          # beira clara da tabua (luz da esquerda)
    if u in (4, 10, 16):
        return MAD_SOMBRA
    # veios: pontinhos escuros que nao se repetem em linha
    return MAD_SOMBRA if (x * 7 + y * 13) % 23 == 0 else MAD


def tabuas():
    """As tabuas sem luz: {(x, y): cor} para cada pixel do vao (a ultima linha e o pe da porta)."""
    px = {(x, y): _cor_da_tabua(x, y) for (x, y) in VAO}
    for (x, y) in VAO:
        if y == CHAO - 2:
            px[(x, y)] = LINHA_MAD              # pe da porta, logo acima da luz de baixo
    return px


def _luz(y, brilho):
    """Cor da fresta na linha y: brilho None = normal, 'tudo' = toda forte, int = fase da faixa."""
    if brilho == "tudo":
        return FRESTA_FORTE
    if brilho is None:
        return FRESTA
    centro = 8 + brilho * 14
    return FRESTA_FORTE if 0 <= y - centro < FAIXA_DE_LUZ else FRESTA


def acende_frestas(px, brilho=None):
    """Pinta a luz nas frestas abertas (antes das ferragens, que tampam a luz onde passam)."""
    for (x, y) in list(px):
        if fresta_aberta(x, y) and px[(x, y)] == LINHA_MAD:
            px[(x, y)] = FRESTA_FORTE if x == FRESTA_DO_MEIO else _luz(y, brilho)


def tinge_halo(px):
    """A madeira encostada numa fresta acesa fica tingida pela luz."""
    acesas = [q for q, cor in px.items() if cor in (FRESTA, FRESTA_FORTE)]
    for (x, y), dx in product(acesas, (-1, 1)):
        vizinho = (x + dx, y)
        if px.get(vizinho) in MADEIRA:
            px[vizinho] = HALO
