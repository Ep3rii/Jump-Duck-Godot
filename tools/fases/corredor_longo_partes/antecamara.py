"""Trecho 4, a antecamara em dois andares: a grade do terreo so fica aberta com um peso na placa, e a
caixa esta no andar de cima. Empurrada ate o vao do fundo, cai bem em cima da placa."""
from corredor_longo_partes.medidas import (ANDAR, ANTECAMARA, F, GRADE_SEGURA, Y, alvo, gaviaozinho, guarda,
                                           retangulo)
from fases_torre_partes.comum import saida
from gerar_partes.tiles import meio, px

ALTO = F - ANDAR - 1
TETO = ALTO - ANDAR
VAO = (298, 302)  # a caixa cai na coluna 302; o pato tem o patamar do outro lado
PLACA_DA_GRADE = 301
ESCADA = 368  # pe da escadaria, que volta por cima do caminho
GRADE, PORTA = 372, 384


def monta_antecamara(f):
    m = f.mapa
    m.bloco(ANTECAMARA[0], 2, ANTECAMARA[1], TETO)
    m.bloco(ANTECAMARA[0], TETO + 1, ANTECAMARA[0], F - 4)
    m.chao(ANTECAMARA[0], ANTECAMARA[1], F)
    m.bloco(291, ALTO, VAO[0] - 1, ALTO)
    m.bloco(VAO[1] + 1, ALTO, 359, ALTO)
    f.fundo.patamar(VAO[0], VAO[0] + 2, ALTO + 5)
    f.fundo.lance(ESCADA, F, ANDAR + 1, -1)
    f.fundo.patamar(334, 336, ALTO - 3)
    for coluna in (GRADE, PORTA):
        m.bloco(coluna, TETO + 1, coluna, F - 4)
    for a, b, linha in [(ANTECAMARA[0], GRADE - 1, F), (GRADE + 1, PORTA - 1, F), (VAO[1] + 1, 359, ALTO)]:
        m.tapete(a, b, linha)
    m.tapete(PORTA + 1, m.cols - 1, F, ponta_dir=False)  # ate a borda: emenda com a sala do trono


def objetos_da_antecamara(f):
    f.add("checkpoint", meio(293), Y)
    caixa = f.add("caixa", meio(330), px(ALTO), nome="CaixaGrade")
    grade = f.add("porta", px(GRADE), Y, nome="Grade2", estilo_grade=True, fecha_depois=GRADE_SEGURA)
    f.add("placa", px(PLACA_DA_GRADE), Y, nome="PlacaGrade2", tiles_w=2, alvos=alvo(grade))
    guarda(f, "GuardaGrade", [caixa], retangulo(px(291), px(TETO), px(GRADE), Y + 1))
    f.add("flor", meio(335), px(ALTO - 3))
    caixa_da_porta = f.add("caixa", meio(376), Y, nome="Caixa1")
    porta = f.add("porta", px(PORTA), Y, nome="PortaPlaca")
    f.add("placa", px(380), Y, alvos=alvo(porta))
    guarda(f, "GuardaPorta", [caixa_da_porta], retangulo(px(GRADE + 1), px(TETO), px(PORTA) + 24, Y + 1))
    f.add("checkpoint", meio(386), Y)
    f.add("vida", meio(389), Y)
    gaviaozinho(f, 328, F)
    gaviaozinho(f, 346, F)
    gaviaozinho(f, 350, ALTO)
    saida(f, F)
