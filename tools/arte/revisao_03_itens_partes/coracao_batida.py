"""Coracao do HUD na ultima vida: batida dupla. Os tamanhos menores sao o proprio coracao.png com
colunas e linhas retiradas (mesmos lobos, vao, luz e sombra) e o mesmo centro: antes eram outro
desenho, de lobos achatados e 1 px mais baixo, e a batida parecia cortar o coracao."""
from itertools import product

from revisao_03_itens_partes.cores import BRANCO, VERM, VERM_L, VERM_V
from revisao_03_itens_partes.quadros import copia
from torre_rei_partes.mascaras import vazio

LINHA_DA_PONTA = 10  # daqui para baixo o coracao ja e estreito: so se tira margem dos lados
# largura -> (colunas tiradas dos lobos, linhas tiradas)
CORTES = {14: ((3, 12), (11,)), 12: ((3, 5, 10, 12), (5, 11))}
TOPO = {14: 3, 12: 3}
TOPO_DO_CHEIO = 2


def _menor(cheio, largura):
    colunas, linhas = CORTES[largura]
    margem = len(colunas) // 2
    qd = vazio(16, 16)
    y_novo = TOPO[largura]
    for y in range(TOPO_DO_CHEIO, 15):
        if y in linhas:
            continue
        if y >= LINHA_DA_PONTA:
            pixels = cheio[y][margem:16 - margem]
        else:
            pixels = [p for x, p in enumerate(cheio[y]) if x not in colunas]
        qd[y_novo][margem:16 - margem] = pixels
        y_novo += 1
    return qd


def _aceso(qd):
    return [[VERM_V if p == VERM else p for p in linha] for linha in qd]


def _borda_acesa(qd):
    """So a beirada de cima do miolo ainda clara (a batida apagando)."""
    novo = copia(qd)
    for y, x in product(range(1, 16), range(16)):
        if qd[y][x] == VERM and qd[y - 1][x] not in (VERM, VERM_L):
            novo[y][x] = VERM_L
    return novo


def _com_brilho(qd):
    """1 px branco na luz do lobo esquerdo."""
    novo = copia(qd)
    y, x = min((y, x) for y in range(16) for x in range(16) if qd[y][x] == VERM_L)
    novo[y][x] = BRANCO
    return novo


def _reflexo(cheio, k):
    novo = copia(cheio)
    for y, x in product(range(16), range(16)):
        if k <= x + y <= k + 1 and cheio[y][x] == VERM:
            novo[y][x] = VERM_L if x + y == k + 1 else BRANCO
    return novo


def batida(cheio):
    """16 quadros: duas batidas (16 -> 14 -> 12 -> 14 -> 16 px) e a pausa com um reflexo."""
    medio, pequeno = _menor(cheio, 14), _menor(cheio, 12)
    quadros = [copia(cheio), medio, _aceso(pequeno), _aceso(medio), _aceso(cheio),
               _com_brilho(_aceso(medio)), _borda_acesa(medio), _borda_acesa(cheio)]
    return quadros + [_reflexo(cheio, 5 + i * 2) for i in range(8)]
