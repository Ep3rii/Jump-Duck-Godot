"""Regras de mescla do mescla_fim.py: em que celula/coluna o chao da proxima fase entra."""
from mescla_fim_partes.config import BAYER, BAYER4, PILAR_ATE


def entra_celula(col, lin, c0, c1):
    if col >= c1:
        return True
    if col < c0:
        return False
    avanco = (col - c0 + 1) / float(c1 - c0 + 1)
    return BAYER4[lin % 4][col % 4] / 16.0 < avanco


def _ruido(ix, iy):
    """Valor fixo em [0, 1) por ponto da grade (hash inteiro, sem random)."""
    h = (ix * 374761393 + iy * 668265263) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65536.0


def _ruido_suave(x, y, passo):
    """Ruido de valor interpolado (manchas de ~'passo' celulas)."""
    fx, fy = x / float(passo), y / float(passo)
    ix, iy = int(fx // 1), int(fy // 1)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a = _ruido(ix, iy) + (_ruido(ix + 1, iy) - _ruido(ix, iy)) * tx
    b = _ruido(ix, iy + 1) + (_ruido(ix + 1, iy + 1) - _ruido(ix, iy + 1)) * tx
    return a + (b - a) * ty


def entra_mancha(col, lin, c0, c1):
    """Como entra_celula(), mas a lama entra em MANCHAS irregulares (ruido de valor de ~3
    celulas), nao num xadrez de 16 px: o quadriculado celula a celula com
    a terra escura do brejo ao lado da clara da grama parecia defeito."""
    if col >= c1:
        return True
    if col < c0:
        return False
    avanco = (col - c0 + 1) / float(c1 - c0 + 1)
    limiar = _ruido_suave(col + 0.5, lin + 0.5, 3)
    # o ruido fica quase todo entre 0,1 e 0,9: estica o avanco para cobrir essa faixa
    return limiar < 0.12 + avanco * 0.8


def fracao_lajes(col, c0, c1):
    """Tipo "lajes": fracao de pedra na coluna (0 ate c0, sobe em linha reta ate c1)."""
    return min(1.0, max(0.0, (col - c0) / float(c1 - c0)))


def entra_laje(col, lin, c0, c1):
    """Mesma regra da fase4 (corredor_longo_partes.medidas): BAYER4[lin % 4][col % 4] / 16 abaixo
    da fracao. Com a largura da sala multipla de 4 as fases ficam em fase no Bayer."""
    return BAYER4[lin % 4][col % 4] / 16.0 < fracao_lajes(col, c0, c1)


def entra(col, c0, c1):
    if col >= c1:
        return True
    if col < c0:
        return False
    avanco = (col - c0 + 1) / float(c1 - c0 + 1)
    return BAYER[(col - c0) % 16] / 16.0 < avanco


def colunas_dos_pilares(cells):
    """{coluna: coluna do meio do pilar}: ilhas de ate PILAR_ATE colunas que descem ate o fundo da sala."""
    fundo = max(y for _, y in cells)
    colunas = sorted(x for x, y in cells if y == fundo)
    ilhas = []
    for x in colunas:
        if ilhas and ilhas[-1][-1] == x - 1:
            ilhas[-1].append(x)
        else:
            ilhas.append([x])
    return {x: ilha[len(ilha) // 2] for ilha in ilhas if len(ilha) <= PILAR_ATE for x in ilha}


def pilar_umido(meio, c0, c1):
    """O pilar inteiro tem um chao so (decisao do dono): seco na primeira metade da mescla, umido na outra."""
    return meio >= (c0 + c1) / 2


def entra_par(col, c0, c1):
    """Como entra(), mas em blocos de 2 colunas (manchas de 32 px)."""
    if col >= c1:
        return True
    if col < c0:
        return False
    g = (col - c0) // 2
    avanco = (g + 1) / float((c1 - c0 + 1) // 2)
    return BAYER[g % 16] / 16.0 < avanco
