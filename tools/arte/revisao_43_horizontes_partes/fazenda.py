"""Horizonte da fazenda (fase 1): lavoura em faixas, moinho, celeiro com silo e serra azulada."""
import math

from pixelkit.canvas import Canvas
from revisao_43_horizontes_partes.formas import camada_vazia, pinta_letras
from revisao_43_horizontes_partes.medidas import ALTURA, COR, LARGURA
from revisao_43_horizontes_partes.plantas import pinta_bosque, pinta_moita
from revisao_43_horizontes_partes.relevo import linha_de_crista, pinta_cordilheira, pinta_encosta

SERRA = [(0, 62), (40, 50), (78, 58), (120, 66), (165, 52), (205, 42), (238, 54), (280, 47),
         (322, 57), (370, 66), (420, 60), (455, 52), (480, 62)]
ESPINHACOS_DA_SERRA = [(40, 0.7), (78, 1.2), (165, 0.6), (205, 0.9), (280, 0.7), (322, 1.3), (455, 0.6)]
COLINA_LAVRADA = [(0, 78), (60, 88), (120, 92), (185, 70), (232, 78), (285, 74), (350, 90),
                  (420, 93), (480, 78)]
COLINA_DA_FRENTE = [(0, 104), (50, 98), (110, 112), (180, 106), (250, 113), (330, 104), (400, 111), (480, 104)]
# talhoes da colina lavrada, em volta da tira (o ultimo passa pela emenda): (x onde comeca na crista, leira, sulco, px por leira, inclinacao)
TALHOES = [(34, "trigo", "palha", 2.6, -0.05),
           (84, "folha", "mata", 3.4, 0.0), (132, "folha", "folha_clara", 3.4, 0.10),
           (172, "trigo", "palha", 2.8, 0.02), (214, "folha", "mata", 3.0, -0.08),
           (252, "folha", "folha_clara", 3.6, 0.05), (312, "trigo", "palha", 2.6, -0.06),
           (356, "folha", "mata", 3.2, 0.02), (420, "folha", "mata", 3.0, 0.03)]
MOINHO_X, CELEIRO_X, SILO_X = 190, 274, 263
CELEIRO = ["....llllllllllllllll....",
           "..llrrllssssssssssssss..",
           ".llrrrrllssssssssssssss.",
           ".lrrkkrrllssssssssssssss",
           "llrrkkrrrllsssssssssssss",
           "lrrrrrrrrrllllllllllllll",
           ".rrrrrrrrreeeeeeeeeeeeee",
           ".rwwwwwwrreewweeewweeeee",
           ".rwrwwrwrreewweeewweeeee",
           ".rwwrrwwrreeeeeeeeeeeeee",
           ".rwrwwrwrreeeeeeeeeeeeee",
           ".rwwwwwwrreeeeeeeeeeeeee",
           ".rwwwwwwrreeeeeeeeeeeeee"]
CORES_DO_CELEIRO = {"l": "gelo", "s": "nevoa", "r": "telha", "e": "telha_escura", "w": "trigo", "k": "raiz"}
CUPULA_DO_SILO = ["..lss..", ".llsss.", "llsssss"]
CORPO_DO_SILO = ["bbbnnnn", "bbgggnn", "bbgggnn", "bbgggnn"]
ALTURA_DO_CORPO_DO_SILO = 19
CORES_DO_SILO = {"l": "nevoa", "s": "ardosia", "b": "branco", "g": "gelo", "n": "nevoa"}
CAPUZ_DO_MOINHO = ["...tte...", "..tttee..", ".ttttteee", "tttttteee"]


def horizonte_da_fazenda(com_marco: bool) -> Canvas:
    tela = camada_vazia()
    serra = linha_de_crista(SERRA, 1.0, 11)
    pinta_cordilheira(tela, serra, ESPINHACOS_DA_SERRA, ("gelo", "nevoa"), ("gelo", "nevoa"), 0)
    lavrada = linha_de_crista(COLINA_LAVRADA)
    pinta_encosta(tela, lavrada, "folha_clara", "folha", "mata")
    _pinta_talhoes(tela, lavrada)
    for faixa in ((8, 30), (222, 246), (446, 476)):
        pinta_bosque(tela, lavrada, faixa, "folha", "mata", 3)
    if com_marco:
        _pinta_moinho(tela, MOINHO_X, lavrada[MOINHO_X] + 2)
        _pinta_silo(tela, SILO_X, lavrada[SILO_X] + 3)
        pinta_letras(tela, CELEIRO_X, lavrada[CELEIRO_X + 12] + 3 - len(CELEIRO), CELEIRO, CORES_DO_CELEIRO)
        pinta_moita(tela, CELEIRO_X + 28, lavrada[CELEIRO_X + 28] + 2, 4, "folha", "mata")
    frente = linha_de_crista(COLINA_DA_FRENTE)
    pinta_encosta(tela, frente, "folha_clara", "folha", "mata")
    for faixa in ((128, 160), (318, 344)):
        pinta_bosque(tela, frente, faixa, "folha", "mata", 12)
    return tela


def _pinta_talhoes(tela: Canvas, crista: list[int]) -> None:
    """Faixas de lavoura que acompanham a colina, separadas por sebes; alargam para baixo."""
    for x in range(LARGURA):
        for y in range(crista[x] + 1, ALTURA):
            tela.set(x, y, COR[_cor_do_talhao(x, y - crista[x])])


def _cor_do_talhao(x: int, fundo: int) -> str:
    abertura = fundo * 0.012 / (1.0 + fundo * 0.012)  # o leque se fecha nas beiradas: a tira emenda
    volta = LARGURA / (2 * math.pi)
    x_na_crista = x - abertura * volta * math.sin((x - LARGURA / 2) / volta) + fundo * 0.35
    x_na_crista = TALHOES[0][0] + (x_na_crista - TALHOES[0][0]) % LARGURA
    inicio, leira, sulco, passo, inclinacao = [t for t in TALHOES if t[0] <= x_na_crista][-1]
    if x_na_crista - inicio < 1.6:
        return "mata"
    faixa = fundo ** 0.9 + (x_na_crista - inicio) * inclinacao * 2
    return sulco if faixa % passo >= passo - 1.0 else leira


def _pinta_moinho(tela: Canvas, x: int, chao: int) -> None:
    """Moinho de torre afunilada com as quatro pas em X (parado: e fundo)."""
    altura = 25
    for linha in range(altura):
        meia = 3 + linha * 3 // altura
        for dx in range(-meia, meia + 1):
            tom = "trigo" if dx < 0 else ("pele" if dx < meia - 1 else "barro")
            tela.set(x + dx, chao - altura + linha, COR[tom])
    pinta_letras(tela, x - 4, chao - altura - 4, CAPUZ_DO_MOINHO, {"t": "telha", "e": "telha_escura"})
    tela.fill(tela.mask_rect(x - 1, chao - 6, 3, 6), COR["madeira_escura"])
    tela.fill(tela.mask_rect(x - 1, chao - 14, 2, 3), COR["madeira_escura"])
    for sx, sy in ((1, -1), (-1, -1), (-1, 1), (1, 1)):
        _pinta_pa(tela, x, chao - altura + 1, sx, sy)


def _pinta_pa(tela: Canvas, cx: int, cy: int, sx: int, sy: int) -> None:
    """Uma pa: haste na diagonal e o pano claro de um lado dela (gira no mesmo sentido)."""
    for passo in range(4, 14):
        for largura in range(1, 5):
            dx, dy = (largura, 0) if sx * sy < 0 else (0, largura)
            tela.set(cx + sx * (passo - dx), cy + sy * (passo - dy),
                     COR["branco" if (passo + largura) % 4 else "gelo"])
    tela.line(cx, cy, cx + sx * 13, cy + sy * 13, COR["madeira_escura"])


def _pinta_silo(tela: Canvas, x: int, chao: int) -> None:
    corpo = [CORPO_DO_SILO[i % len(CORPO_DO_SILO)] for i in range(ALTURA_DO_CORPO_DO_SILO)]
    linhas = CUPULA_DO_SILO + corpo
    pinta_letras(tela, x, chao - len(linhas), linhas, CORES_DO_SILO)
