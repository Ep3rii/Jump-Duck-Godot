"""Torre do fundo ainda mais longe (parallax), 1 quadro 12x45."""
from fundos_partes.torres_longe import TORRES, torre
from torre_rei_partes.mascaras import vazio


def torre_muito_longe():
    """Mesmo desenho de fundos_partes.torres_longe.torre (torre_longe/torre_media), com medidas
    menores: a funcao e reaproveitada com uma entrada nova na tabela (sem mexer nela la)."""
    TORRES["torre_muito_longe"] = (12, 45, 3, 5, 8, 3, 2, 1, 3, 2, (2, 3), (1, 2), False)
    big = torre("torre_muito_longe")      # vem ampliada 2x (grade de 32)
    w, h = big.w // 2, big.h // 2
    qd = vazio(w, h)
    for y in range(h):
        for x in range(w):
            qd[y][x] = big.px[y * 2][x * 2]
    return [qd]
