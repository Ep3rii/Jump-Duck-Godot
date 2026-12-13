"""Jacare gigante (Fase 3): 64 quadros, 16 por estado: 0..15 nadando (cauda ondula, pernas remam);
16..31 saltando (16..23 subindo com o focinho para cima, 24..31 descendo com o focinho para
baixo; boca aberta, patas esticadas e pingos caindo); 32..47 mordida (a boca abre aos poucos; o
jogo escolhe pela abertura; a cabeca sobe ate 3 px junto, para a mandibula e os dentes de baixo
ficarem acima da linha d'agua); 48..63 dor de dente (bochecha inchada com contorno, faixa de
curativo amarrada no alto da cabeca e estrelas girando). Desenhado em JG_W x 32 (pixels do jogo;
72 de largura, bem mais comprido que o jacare comum de 32) usando o quadro inteiro: cauda longa
em 4 degraus e focinho vao ate as bordas, o corpo tem ~20 px de altura (o comum tem 11), cabeca
grande, 8 cristas de 2 px nas costas, dentes de 2 px. A barriga fica na linha B = 28 (PIVO de
jacare_chefe.gd); no salto o desenho inteiro e inclinado em degraus de 1 px (cada coluna
desce/sobe, sem girar nem borrar). dano (0..4) = golpes ja levados; as marcas se somam e ficam
ate o fim da luta (no lugar da barra de vida): 1 curativo em X no lombo; 2 + um dente a menos,
rachadura e crista lascada na cauda; 3 + olho roxo, esparadrapo na cauda e o lombo sem brilho; 4
+ mais dois dentes a menos, cristas quebradas, o corpo todo apagado e gotas de suor na cabeca."""
import math
from itertools import product

from chefes_partes.desenho import amplia2, estrela, inclina, laco
from chefes_partes.jacare_boca import boca_aberta, dentes
from chefes_partes.jacare_corpo import bochecha, cabeca, cauda_e_corpo, contorno_do_corpo, patas
from chefes_partes.jacare_cores import (CONT_ESTRELA, CURATIVO,
                                        CURATIVO_CONT, CURATIVO_ESC, DENTE, ESCAMA, JG_BARRIGA,
                                        JG_CABECA, JG_H, JG_W, OLHO, OLHO_ROXO, OLHO_ROXO_L, PINGO,
                                        PINGO_LUZ, PUPILA, VERDE, VERDE_ESC, VERDE_L)
from chefes_partes.jacare_dano import marcas_dano, suor
from estilo import Desenho

PINGOS = ((3, -2), (14, 0), (28, 1), (40, 1))  # (x, y - B) de onde caem os pingos do salto


def _troca(cv, pontos, de, para):
    for x, y in pontos:
        if cv.px[y][x] == de:
            cv.px[y][x] = para


def tons(cv, H, Bh, k, mordida, dano):
    """Sem faixa de luz no topo da mandibula com a boca aberta (fica dentro da boca; na mordida
    ela fica: e o labio de baixo, a unica linha da mandibula fora d'agua); escamas mais escuras
    no lombo; dano acumulado (1): o brilho some do lombo e da cauda (3+) e do corpo todo (4)."""
    if k and not mordida:
        _troca(cv, product(range(H + 4, JG_W), (Bh - 6, Bh - 5)), VERDE_L, VERDE)
    _troca(cv, product(range(24, H + 1, 3), (JG_BARRIGA - 11, JG_BARRIGA - 12)), VERDE_L, ESCAMA)
    if dano >= 3:
        largura = JG_W if dano >= 4 else H
        _troca(cv, ((x, y) for y in range(JG_H) for x in range(largura)), VERDE_L, VERDE)


def _olho(cv, H, Bh, k, dano):
    """Olho de 2x2: iris amarela atras, pupila escura na frente; sobrancelha brava em cima. Olho
    roxo (dano 3+): anel de 1 px em volta do olho (sem cobrir a sobrancelha)."""
    ox = H + 3
    for y in (Bh - 15 - k, Bh - 14 - k):
        cv.set(ox, y, OLHO)
        cv.set(ox + 1, y, PUPILA)
    cv.set(ox, Bh - 16 - k, VERDE_ESC)
    cv.set(ox + 1, Bh - 16 - k, VERDE_ESC)
    if dano < 3:
        return
    for x, y, c in ((ox - 1, Bh - 15 - k, OLHO_ROXO), (ox - 1, Bh - 14 - k, OLHO_ROXO),
                    (ox + 2, Bh - 15 - k, OLHO_ROXO), (ox + 2, Bh - 14 - k, OLHO_ROXO),
                    (ox - 1, Bh - 13 - k, OLHO_ROXO), (ox + 2, Bh - 13 - k, OLHO_ROXO),
                    (ox, Bh - 13 - k, OLHO_ROXO_L), (ox + 1, Bh - 13 - k, OLHO_ROXO_L)):
        cv.set(x, y, c)


def _boca(cv, H, Bh, k, dor, dano):
    """Fechada: linha da boca e presas de 2 px saindo dela; aberta: bocarra em degraus com
    presas de 1 px separadas (cima na maxila, baixo na mandibula)."""
    B = JG_BARRIGA
    dentes_cima, dentes_baixo = dentes(H, dano)
    if k:
        boca_aberta(cv, H, Bh, k, dentes_cima, dentes_baixo)
        return
    for x in range(H + 7 if dor else H + 4, JG_W - 1):
        cv.px[B - 8][x] = VERDE_ESC
    if dor:
        return
    for x in dentes_cima:
        cv.set(x, B - 7, DENTE)
        cv.set(x, B - 6, DENTE)


def dor_de_dente(cv, H, bx0, by0, fase):
    """Brilho de 1 px no alto da bochecha; faixa de curativo de desenho animado que desce do
    alto do cranio ate a mandibula (por cima da linha da boca, logo a frente da bochecha) e
    amarra num laco no alto da cabeca; 3 estrelas em "+" de forma fixa, com contorno, girando
    acima da cabeca (so a posicao muda)."""
    B = JG_BARRIGA
    cv.set(bx0 + 2, by0 + 2, DENTE)
    for y in range(B - 15, B - 2):
        cv.set(H + 8, y, CURATIVO)
        cv.set(H + 9, y, CURATIVO_ESC)
    laco(cv, H + 6, B - 18, ["cc..cc", "ccxxcc", "..cx.."],
         {"c": CURATIVO, "x": CURATIVO_ESC}, CURATIVO_CONT)
    for e in range(3):
        a = fase + e * 2.094
        estrela(cv, H + 8 + int(round(9 * math.cos(a))), 4 + int(round(2 * math.sin(a))),
                contorno=CONT_ESTRELA)


def _pingos(cv, i):
    """Pingos de agua caindo da cauda e da barriga (2-3 px, ciano com brilho branco)."""
    for j, (px0, dy0) in enumerate(PINGOS):
        y = JG_BARRIGA + dy0 + (i % 8 + j * 3) % 6
        if 0 <= y < JG_H - 1 and cv.px[y][px0] is None and cv.px[y + 1][px0] is None:
            cv.set(px0, y, PINGO_LUZ)
            cv.set(px0, y + 1, PINGO)


def jacare_gigante(q, dano=0):
    """Quadro q (0..63) do jacare gigante com dano (0..4) golpes ja levados (ver o topo)."""
    bloco, i = divmod(q, 16)
    nado, salto, mordida, dor = bloco == 0, bloco == 1, bloco == 2, bloco == 3
    fase = 2 * math.pi * (i % 8 if salto else i) / (8.0 if salto else 16.0)
    d = Desenho(JG_W, JG_H)
    H = JG_W - JG_CABECA  # x onde comeca a cabeca (cabeca de 19 px, como antes)
    cauda_e_corpo(d, int(round(math.sin(fase))) if (nado or salto) else 0, dano)
    patas(d, fase, nado, salto)
    k = int(round(7 * i / 15.0)) if mordida else (4 if salto else 0)
    # na mordida o chefe fica com a barriga 8 px abaixo da linha d'agua: a cabeca inteira sobe
    # junto com a abertura (ate 3 px; a mandibula estica para baixo) para o labio de baixo e os
    # dentes de baixo aparecerem fora d'agua e a boca ler como bocarra, nao como caixa vermelha
    Bh = JG_BARRIGA - (min(3, k) if mordida else 0)
    cabeca(d, Bh, k)
    if dor:
        bx0, by0 = bochecha(d, i)
    contorno_do_corpo(d)
    cv = d.cv
    tons(cv, H, Bh, k, mordida, dano)
    _olho(cv, H, Bh, k, dano)
    _boca(cv, H, Bh, k, dor, dano)
    if dor:
        dor_de_dente(cv, H, bx0, by0, fase)
    marcas_dano(cv, dano, H, Bh, k, i)
    if salto:
        _pingos(cv, i)
        # inclina em degraus de 1 px: subindo o focinho fica alto, descendo fica baixo (inclinacao
        # menor que a do jacare curto: as pontas sobem/descem os mesmos ~4 px)
        cv = inclina(cv, -0.11 if i < 8 else 0.08, JG_W // 2)
    if dano >= 4:  # depois da inclinacao: as gotas medem o espaco no quadro ja pronto
        suor(cv, H, i)
    return amplia2(cv)
