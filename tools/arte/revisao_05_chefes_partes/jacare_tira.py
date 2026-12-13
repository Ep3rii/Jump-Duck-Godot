"""Tira do jacare gigante do lote 5: 96 quadros por linha (6 blocos de 16), uma linha por golpe
levado (JG_ESTAGIOS)."""
from chefes_partes.jacare_cores import JG_ESTAGIOS
from revisao_05_chefes_partes.jacare_nado_salto import jac_dor, jac_mordida, jac_nado, jac_salto
from revisao_05_chefes_partes.jacare_pisao_derrota import jac_derrota, jac_pisao

JAC_BLOCOS = ("nado", "salto", "mordida", "dor", "pisao", "derrota")
JAC_QUADROS = 96
ESTADOS = (jac_nado, jac_salto, jac_mordida, jac_dor, jac_pisao, jac_derrota)  # na ordem de JAC_BLOCOS


def jac_quadro(q, dano):
    bloco, i = divmod(q, 16)
    return ESTADOS[bloco](i, dano)


def tira_jacare():
    return [[jac_quadro(q, dano) for q in range(JAC_QUADROS)] for dano in range(JG_ESTAGIOS)]
