"""Os 112 quadros de cada linha (16 por estado) nas 5 linhas de dano."""
from revisao_32_jacare_partes.estados_ataque import mordida, nado, preso, salto
from revisao_32_jacare_partes.estados_queda import dano_q, desmaiado, desmaio
from revisao_32_jacare_partes.medidas import ESTAGIOS, QUADROS, QUADROS_POR_ESTADO

FUNCS = (nado, salto, mordida, preso, dano_q, desmaio, desmaiado)   # na ordem de BLOCOS


def quadro(q, dano):
    b, i = divmod(q, QUADROS_POR_ESTADO)
    return FUNCS[b](i, dano)


def tira():
    return [[quadro(q, d) for q in range(QUADROS)] for d in range(ESTAGIOS)]
