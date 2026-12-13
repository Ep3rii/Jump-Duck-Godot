"""Lote 3: arte da cutscene final em pixel art quadradinha (16x16, Endesga 32).
- pata.png: a Pata, feita dos MESMOS quadros acabados do pato (tools/arte/pato16.py: bico,
  olho, pes e contorno iguais), com laco vermelho atras da cabeca, cilio e bochecha rosada,
  desenhados direto na grade de 16 (nao passam pela reducao, que apagava os detalhes).
  48 quadros de 16x16: 0..15 parada, 16..31 andando (o ciclo de corrida do pato),
  32..47 feliz (corpo e asa batendo da queda do pato, com as pernas da parada no chao).
- ninho.png: ninho de gravetos desenhado em 1:1 (20x8 no jogo).
As pecas sao entregues ampliadas 2x (blocos 2x2 de uma cor so): o save() so amostra de volta,
sem refazer contorno nem trocar cor. Uso: python tools/arte/cutscene_arte.py [--salvar]"""
import os
import sys
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pixelkit.canvas import Canvas  # noqa: E402
from pixelkit.gif import save_gif  # noqa: E402
from pixelkit.paleta import hexc  # noqa: E402
from pato16_partes import cores as pato16_cores  # noqa: E402
from pato16_partes import grade as pato16_grade  # noqa: E402
from pato16_partes import movimento as pato16_movimento  # noqa: E402
from pato16_partes import parado as pato16_parado  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
ARTE = os.path.join(ROOT, "assets", "sprites", "arte")
OUT = os.path.join(HERE, "saida")
os.makedirs(OUT, exist_ok=True)

BRANCO = pato16_cores.BRANCO
LACO, LACO_CLARO, LACO_NO, LACO_ESC = hexc("e43b44"), hexc("f6757a"), hexc("a22633"), hexc("3e2731")
BOCHECHA = hexc("f6757a")
CILIO = pato16_cores.OLHO

# laco tipo gravata-borboleta (5x3: duas abas abertas para fora e o no escuro no meio),
# encostado no contorno da nuca. L = luz (cima/esquerda), A = aba, N = no. Mais largo que alto
# e com o estreitamento do no, para nao ler como crista.
LACO_DESENHO = ["LA.AA",
                ".ANA.",
                "AA.AA"]
LACO_X, LACO_DY = 2, 1  # canto de cima/esquerda, relativo ao topo da cabeca
LACO_COR = {"L": LACO_CLARO, "A": LACO, "N": LACO_NO}

# ninho 20x8: A = contorno/cavidade, C = graveto escuro, B = graveto, L = luz (cima/esquerda)
NINHO = ["...A........A.......",   # dois gravetos soltos, inclinados para o mesmo lado (\),
         "....CC.......C......",   # um de 3 px e outro de 2 px, em posicoes nao simetricas
         ".ALLBBCBLLBCBBLBBBA.",
         "ACAAAAAAAAAAAAAAAACA",
         ".ABBBCLLBBBCBBBLBBA.",   # trama irregular (nenhum xadrez 2x2 nem LBLB)
         ".ACBBBCBBLBBBCCBBCA.",
         "..AACCCBBCBBCCBBAA..",
         "....AAAAAAAAAAAA...."]
NINHO_COR = {"A": hexc("3e2731"), "C": hexc("733e39"), "B": hexc("b86f50"), "L": hexc("e4a672")}


def pata(q):
    """Quadro acabado do pato (16x16) -> a Pata: laco, cilio e bochecha, que acompanham a cabeca."""
    cv = pato16_grade.copia(q)
    t = pato16_grade.topo_cabeca(q)
    dy = LACO_DY  # o laco fica fixo na cabeca (quem cede quando a asa sobe e a asa, em feliz())
    for i, j, ch in _celulas(LACO_DESENHO):
        if ch != "." and 0 <= t + dy + j < 16:
            cv.px[t + dy + j][LACO_X + i] = LACO_COR[ch]
    ex, ey = 10, t + 3  # o olho do pato (o mesmo lugar no quadro que pisca)
    for x, y, c in ((ex + 1, ey - 1, CILIO), (ex, ey + 2, BOCHECHA)):
        if 0 <= y < 16 and cv.px[y][x] == BRANCO:
            cv.px[y][x] = c
    pato16_grade.tapa_furos(cv)  # o vao do laco nao pode virar furo quando encosta no corpo
    return cv


def feliz():
    """Asa batendo (a queda do pato, duas batidas regulares) com as pernas da parada: os pes
    ficam na linha 15, como nos outros quadros (nada de flutuar)."""
    pernas = pato16_parado.base_parado()
    out = []
    for q in pato16_movimento.no_ar(pato16_movimento.FALL16, True):
        f = pato16_grade.copia(q)
        for y, x in product(range(12, 16), range(16)):
            f.px[y][x] = pernas.px[y][x]
        if f.px[3][4] is not None:  # asa alta: desce 1 px para nao fechar o vao do laco
            f = pato16_grade.move(f, 0, 7, 3, 6, 0, 1)
            _contorna_branco_exposto(f)
        _encurta_asa(f)
        out.append(f)
    return out


def _contorna_branco_exposto(f):
    """Depois de descer a asa alta, o branco que ficou exposto (linhas 3-6) ganha contorno."""
    for y, x in product(range(3, 7), range(7)):
        if f.px[y][x] is None and any(
                0 <= x + dx < 16 and f.px[y + dy][x + dx] in (pato16_cores.BRANCO, pato16_cores.SOMBRA) for dx, dy in pato16_cores.VIZ4):
            f.px[y][x] = pato16_cores.CONT


def _celulas(desenho):
    """(coluna, linha, caractere) de um desenho em texto, linha por linha."""
    return [(i, j, ch) for j, linha in enumerate(desenho) for i, ch in enumerate(linha)]


# asa alta da Pata feliz (linhas 4-6, colunas 0-7): a ponta subia ate a linha logo abaixo do
# laco e fechava o vao dele (o laco precisava pular 1 px). Aqui a ponta fica 1 px mais curta e o
# contorno entre asa e nuca deixa de formar um bloco escuro em L.
ASA_ALTA = ["....C..C",
            "...CECCE",
            "CCCCEECE"]
ASA_CURTA = [".......C",
             "...CC.CE",
             "CCCEECEE"]


def _encurta_asa(f):
    cor = {".": None, "C": pato16_cores.CONT, "E": pato16_cores.BRANCO}
    if not all(f.px[4 + j][i] == cor[ch] for j, linha in enumerate(ASA_ALTA) for i, ch in enumerate(linha)):
        return
    for i, j, ch in _celulas(ASA_CURTA):
        f.px[4 + j][i] = cor[ch]


def ninho():
    cv = Canvas(20, 8)
    for x, y, ch in _celulas(NINHO):
        if ch != ".":
            cv.px[y][x] = NINHO_COR[ch]
    return cv


def pecas16():
    # 16 parada + 16 andando + 16 feliz: pelo menos 15 quadros por animacao
    return [pata(q) for q in pato16_parado.parado() + pato16_movimento.correndo() + feliz()]


def x2(cv):
    big = Canvas(cv.w * 2, cv.h * 2)
    big.blit(cv, 0, 0, 2)
    return big


def pecas():
    return {"pata": [x2(q) for q in pecas16()], "ninho": [x2(ninho())]}


def tira(qs):
    w, h = qs[0].w, qs[0].h
    cv = Canvas(w * len(qs), h)
    for i, q in enumerate(qs):
        cv.blit(q, i * w, 0)
    return cv


def main():
    # a arte deste script foi refeita por um revisao_*.py; --salvar sozinho regravaria a versao velha
    if "--salvar" in sys.argv and "--antigo" not in sys.argv:
        print("substituido por revisao_08_cutscene.py; use --antigo para forcar")
        return
    p = pecas()
    for nome, qs in p.items():
        t = tira(qs)
        big = Canvas(t.w * 3, t.h * 3)
        big.blit(t, 0, 0, 3)
        big.save(os.path.join(OUT, "cutscene_%s.png" % nome))
    save_gif(os.path.join(OUT, "pata_andando.gif"), p["pata"][16:32], delay_cs=5, scale=6, bg=(250, 170, 110))
    if "--salvar" in sys.argv:
        for nome, qs in p.items():
            tira(qs).save(os.path.join(ARTE, nome + ".png"))
        print("salvo:", ", ".join(sorted(p)))
    print("ok")


if __name__ == "__main__":
    main()
