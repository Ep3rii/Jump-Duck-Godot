"""Relevo dos horizontes: silhuetas, encostas de colina e cordilheiras de faces (luz a esquerda)."""
import math
from bisect import bisect_right

from pixelkit.canvas import Canvas
from revisao_43_horizontes_partes.medidas import ALTURA, COR, LARGURA, limiar_bayer, ruido_que_emenda, ruido_suave

ALCANCE_DO_DECLIVE = 4  # px para cada lado usados para medir a inclinacao da encosta
PASSO_DOS_DENTES = 92 / LARGURA  # dentes da neve por px: numero inteiro deles na largura da tira
DESCIDA_ATE_O_MEIO = 26.0  # px abaixo da sela em que o vale chega ao meio do vao


def linha_de_crista(pontos: list[tuple[int, int]], aspereza: float = 0.0, semente: int = 0,
                    suave: bool = True) -> list[int]:
    """Y do topo em cada coluna, passando pelos pontos (x, y); aspereza = px de serrilhado."""
    crista = []
    trecho = 0
    for x in range(LARGURA):
        while trecho < len(pontos) - 2 and x > pontos[trecho + 1][0]:
            trecho += 1
        (xa, ya), (xb, yb) = pontos[trecho], pontos[trecho + 1]
        t = min(1.0, max(0.0, (x - xa) / (xb - xa)))
        if suave:
            t = 0.5 - 0.5 * math.cos(math.pi * t)
        serrilha = ruido_que_emenda(x, 6.0, semente) + 0.6 * ruido_que_emenda(x, 2.5, semente + 1)
        crista.append(int(round(ya + (yb - ya) * t + aspereza * serrilha)))
    return crista


def declive(crista: list[int], x: int) -> int:
    """Quanto a crista desce para a direita em volta de x (positivo = face da sombra)."""
    return crista[(x + ALCANCE_DO_DECLIVE) % LARGURA] - crista[(x - ALCANCE_DO_DECLIVE) % LARGURA]


def pinta_encosta(tela: Canvas, crista: list[int], luz: str, base: str, sombra: str) -> None:
    """Colina cheia: fio de luz na crista e a face da direita escurecendo em pontilhado curto."""
    for x in range(LARGURA):
        queda = declive(crista, x)
        for y in range(max(0, crista[x]), ALTURA):
            tela.set(x, y, COR[_tom_da_encosta(x, y, y - crista[x], queda, (luz, base, sombra))])


def _tom_da_encosta(x: int, y: int, fundo: int, queda: int, tons: tuple[str, str, str]) -> str:
    luz, base, sombra = tons
    if queda > 1:
        return sombra if fundo < queda * 3.0 * (0.55 + 0.45 * limiar_bayer(x, y)) else base
    return luz if fundo == 0 else base


def pinta_cordilheira(tela: Canvas, crista: list[int], espinhacos: list[tuple[int, float]],
                      rocha: tuple[str, str], neve: tuple[str, str], linha_da_neve: int,
                      tremor: float = 1.0) -> None:
    """Montanhas de faces: cada espinhaco (x do pico, px para o lado por linha) separa a face da
    luz (esquerda) da face da sombra. rocha e neve = (cor da luz, cor da sombra);
    tremor = quanto as quinas serpenteiam."""
    for y in range(max(0, min(crista)), ALTURA):
        limites = _limites_das_faces(crista, espinhacos, y, tremor)
        for x in [coluna for coluna in range(LARGURA) if y >= crista[coluna]]:
            na_sombra = bisect_right(limites, x) % 2
            tons = neve if y < _fim_da_neve(x, linha_da_neve, na_sombra) else rocha
            tela.set(x, y, COR[tons[na_sombra]])


def _limites_das_faces(crista: list[int], espinhacos: list[tuple[int, float]], y: int,
                       tremor: float) -> list[float]:
    """X onde a face troca nesta linha: espinhaco, vale, espinhaco... (comeca na luz). Cada espinhaco
    entra tambem uma largura para cada lado: a serra continua do outro lado da emenda."""
    ativos = []
    for i, (x0, lado) in enumerate(espinhacos):
        descida = y - crista[x0]
        if descida >= 0:
            serpenteio = tremor * (2.4 * ruido_suave(y / 5.0, 40 + i) + ruido_suave(y / 2.0, 70 + i))
            quina = x0 + lado * descida + serpenteio * min(1.0, descida / 6.0)
            ativos += [(quina + volta, x0 + volta, i) for volta in (-LARGURA, 0, LARGURA)]
    ativos.sort(key=lambda espinhaco: espinhaco[1])
    limites = []
    for i, espinhaco in enumerate(ativos):
        limites.append(espinhaco[0])
        if i + 1 < len(ativos):
            vale = _vale_entre(crista, espinhaco, ativos[i + 1], y) + tremor * 1.5 * ruido_suave(y / 4.0, 90 + espinhaco[2])
            limites.append(min(ativos[i + 1][0], max(espinhaco[0], vale)))
    return sorted(limites)


def _vale_entre(crista: list[int], a: tuple[float, int, int], b: tuple[float, int, int], y: int) -> float:
    """Vale entre dois espinhacos (x nesta linha, x do pico, ordem): nasce na sela mais baixa da crista
    entre os picos e, descendo, vai para o meio do vao."""
    sela = max(range(a[1], b[1] + 1), key=lambda x: crista[x % LARGURA])
    descida = min(1.0, max(0.0, (y - crista[sela % LARGURA]) / DESCIDA_ATE_O_MEIO))
    return sela + (0.45 * a[0] + 0.55 * b[0] - sela) * descida


def _fim_da_neve(x: int, linha: int, na_sombra: int) -> float:
    """Beirada da neve em dentes que escorrem pelas dobras; na sombra ela acaba mais cedo."""
    dente = abs((x * PASSO_DOS_DENTES) % 2.0 - 1.0) * 7.0 + 5.0 * ruido_que_emenda(x, 5.0, 21)
    return linha + dente - 4.0 * na_sombra
