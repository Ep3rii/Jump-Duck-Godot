"""Trilha pontilhada que liga os 10 pontos das fases (curva Catmull-Rom pelos centros)."""
import itertools
import math

from pixelkit.canvas import Canvas
from pixelkit.paleta import luminancia
from revisao_38_mapa_aventura_partes.medidas import COR, PONTOS_FASES

PASSO_DA_CURVA = 0.25        # px de curva entre amostras (fino o bastante para o pontilhado)
ESPACO_ENTRE_PONTINHOS = 6   # px de curva de um pontinho ao outro
RAIO_LIVRE_DO_MARCO = 8      # o marco 16x16 cobre o ponto: nao gasta pontinho ali
LADO_PONTINHO = 2
# fundo claro (papel, grama) leva pontinho vermelho de mapa; fundo escuro (pedra, agua), ouro
LUZ_MINIMA_FUNDO_CLARO = 110


def _catmull(p0, p1, p2, p3, t: float) -> tuple[float, float]:
    t2, t3 = t * t, t * t * t
    return tuple(0.5 * (2 * p1[i] + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t2
                        + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t3) for i in range(2))


def curva_da_trilha() -> list[list[tuple[float, float]]]:
    """Um trecho de curva (lista de pontos densos) entre cada par de pontos vizinhos."""
    pts = [PONTOS_FASES[0]] + PONTOS_FASES + [PONTOS_FASES[-1]]
    trechos = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = max(2, int(math.dist(p1, p2) / PASSO_DA_CURVA))
        trechos.append([_catmull(p0, p1, p2, p3, k / n) for k in range(n + 1)])
    return trechos


def posicoes_dos_pontinhos() -> list[tuple[int, int]]:
    """Canto de cima a esquerda de cada pontinho 2x2, em ordem de fase, fora dos marcos."""
    saida = []
    for trecho in curva_da_trilha():
        saida.extend(_pontinhos_do_trecho(trecho))
    return saida


def _pontinhos_do_trecho(trecho) -> list[tuple[int, int]]:
    """Um pontinho a cada ESPACO_ENTRE_PONTINHOS px ao longo do trecho, fora dos marcos."""
    saida = []
    andado = ESPACO_ENTRE_PONTINHOS / 2.0
    for a, b in zip(trecho, trecho[1:]):
        andado += math.dist(a, b)
        if andado < ESPACO_ENTRE_PONTINHOS:
            continue
        andado = 0.0
        if _longe_dos_marcos(b):
            saida.append((int(round(b[0] - 0.5)), int(round(b[1] - 0.5))))
    return saida


def _longe_dos_marcos(p) -> bool:
    return all(max(abs(p[0] - cx), abs(p[1] - cy)) > RAIO_LIVRE_DO_MARCO for cx, cy in PONTOS_FASES)


def pinta_pontinhos(folha: Canvas, pontinhos: list[tuple[int, int]]) -> None:
    """Cada pontinho escolhe a cor pelo fundo, para ler tanto na grama quanto na pedra."""
    for x, y in pontinhos:
        fundo = folha.get(x, y)
        clara = fundo is not None and luminancia(fundo) >= LUZ_MINIMA_FUNDO_CLARO
        cor = COR["vermelho_escuro"] if clara else COR["ouro"]
        for dy, dx in itertools.product(range(LADO_PONTINHO), range(LADO_PONTINHO)):
            folha.set(x + dx, y + dy, cor)
