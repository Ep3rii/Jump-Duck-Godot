"""Silhueta do jacare parado, coluna a coluna (tabelas de desenho)."""
from revisao_32_jacare_partes.medidas import B, PONTA


def perfil_corpo(x):
    """(topo, base) da coluna x da cauda/corpo no desenho parado (None fora do corpo)."""
    if x < 3:
        return None
    if x <= 29:
        t = (x - 3) / 26.0
        return (B - 4 - int(round(7 * t ** 0.9)), B - 2 + (1 if t > 0.55 else 0))
    if x <= 31:
        return (B - 12, B - 1)
    if x <= 55:
        return (B - 13, B - 1)
    if x <= 59:
        return (B - 12, B - 1)
    return None


def topo_cabeca(x):
    """Topo da cabeca (cranio, bossa do olho, focinho) na coluna x, boca fechada."""
    if x in (56, 57):
        return B - 12
    if x in (58, 59):
        return B - 14
    if x == 60 or x == 66:
        return B - 16
    if 61 <= x <= 65:
        return B - 17
    if 67 <= x <= 69:
        return B - 14
    if 70 <= x <= 84:
        t = B - 13 + (x - 70) * 2 // 14
        return t - 1 if 81 <= x <= 83 else t  # calombo da narina
    if x == PONTA:
        return B - 10
    return None


def base_mandibula(x):
    if x <= 72:
        return B - 1
    if x <= 79:
        return B - 2
    if x <= 84:
        return B - 3
    return B - 4
