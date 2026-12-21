"""Fase 5 (fase4): O CORREDOR DO REI (ver a docstring do fases_torre.py)."""
import itertools

import enfeites_torre as et
from fases_torre_partes.comum import F, estandartes, pena_escondida, saida
from gerar_partes.decor_torre import (ARMADURA, BARRIL, CAIXOTES, ESCUDO, ESTANTE, QUADROS, RETRATO,
                                      TAPECARIA, VASO)
from gerar_partes.fase import Fase
from gerar_partes.tiles import meio, px
from gerar_partes.tochas import tochas_auto
from gerar_partes.valores_godot import NPA, R2, V2

# ------------------------------------------------------------------- Fase 5
# Comeco da fase4 ao ar livre: o fim do brejo (fase3) chega na base da torre. O pato entra
# andando pela borda esquerda na lama do brejo (camada TerrenoBrejo, brejo_solida.tres), com
# soleira de pedra inteira junto da fachada, juncos, taboas, arvore morta e
# nevoa baixa; a fachada da torre (colunas FACHADA, 4 blocos de grossura, do teto ate o arco) tem
# o arco de 3 blocos de altura por onde ele passa para dentro. O Parallax mostra o tema anterior
# (Base da torre: brejo com a parede da torre crescendo) a esquerda da face de fora da fachada
# (anterior_ate) e o Corredor a direita dela (parallax.gd tema_anterior).
DX4 = 22  # colunas do comeco ao ar livre (o corredor antigo comecava na coluna 0)
FACHADA = (19, 22)  # colunas da fachada (a ultima e a parede antiga da entrada)
# Pedido 2026-12-13 (transicao da entrada da torre): sem tijolos salpicados na lama. So lama ate
# SOLEIRA (2 blocos antes da fachada) e dali pedra inteira, com borda limpa.
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
SOLEIRA = FACHADA[0] - 2


def _pedra_na_lama(col):
    return 1.0 if col >= SOLEIRA else 0.0


def col_corredor(n):
    return n + DX4  # coluna do corredor antigo -> coluna nova


def _lado_de_fora(f, m):
    """Lado de fora: sem teto nem parede ate a fachada; chao de lama com lajes de pedra."""
    m.vazio(0, 0, FACHADA[0] - 1, m.rows - 1)
    brejo = f.camada("TerrenoBrejo", "brejo_solida")
    for col, lin in itertools.product(range(0, FACHADA[0]), range(F, m.rows)):
        if BAYER4[lin % 4][col % 4] / 16.0 < _pedra_na_lama(col):
            m.bloco(col, lin, col, lin)
        else:
            brejo.bloco(col, lin, col, lin)


def _terreno(f, m):
    # fachada da torre com o arco (linhas F-3..F-1 abertas) e o chao de pedra embaixo dela
    m.bloco(FACHADA[0], 0, FACHADA[1], F - 4)
    m.chao(FACHADA[0], FACHADA[1], F)
    # ---- o corredor (o desenho antigo, deslocado DX4 colunas)
    m.chao(col_corredor(1), col_corredor(13), F)
    m.escada_sobe(col_corredor(14), F, 3)
    m.chao(col_corredor(17), col_corredor(29), F - 3)
    m.escada_desce(col_corredor(30), F - 3, 3)
    m.chao(col_corredor(33), col_corredor(50), F)
    m.bloco(col_corredor(37), 12, col_corredor(40), 12)  # ressalto da chave (pulo duplo: 48 px)
    m.bloco(col_corredor(45), 2, col_corredor(45), 11)  # parede em cima da porta trancada
    # buraco com gaviaozinho
    m.chao(col_corredor(54), col_corredor(79), F)
    m.bloco(col_corredor(76), 2, col_corredor(76), 11)  # parede em cima da porta da placa
    # escadaria grande ate o salao de cima
    m.escada_sobe(col_corredor(80), F, 5)
    m.chao(col_corredor(85), col_corredor(99), F - 5)
    m.escada_desce(col_corredor(100), F - 5, 5)
    m.chao(col_corredor(105), col_corredor(108), F)
    # buraco largo com plataforma movel
    m.chao(col_corredor(118), col_corredor(123), F)
    m.escada_sobe(col_corredor(124), F, 2)
    m.chao(col_corredor(126), col_corredor(129), F - 2)
    m.escada_desce(col_corredor(130), F - 2, 2)
    m.chao(col_corredor(132), col_corredor(168), F)
    f.abertura(m.cols - 1, F)


def _tapetes(f, m):
    # piso com tapete do corredor real (comeca na soleira do arco, por dentro); o ultimo vai ate a
    # borda (emenda com a sala do trono)
    m.tapete(FACHADA[0] + 1, col_corredor(13), F)
    for a, b in [(33, 44), (46, 50), (54, 62), (105, 108), (118, 123)]:
        m.tapete(col_corredor(a), col_corredor(b), F)
    m.tapete(col_corredor(18), col_corredor(28), F - 3)
    m.tapete(col_corredor(86), col_corredor(98), F - 5)
    m.tapete(col_corredor(132), m.cols - 1, F, ponta_dir=False)
    estandartes(f, [col_corredor(k) for k in [6, 22, 40, 58, 72, 92, 112, 138, 150, 158, 166]])


def _brejo_e_arco(f, Y):
    # ---- brejo do lado de fora (decoracao.gd: 6 junco, 17 arvore morta, 19 taboa, 20 cogumelos,
    # 21 toco, 23 nevoa); a nevoa baixa vai ate perto da fachada
    for x, tipo in [(24, 19), (104, 6), (150, 17), (126, 20), (200, 19), (236, 6), (268, 21)]:
        f.add("decoracao", x, Y, tipo=tipo)
    f.add("decoracao", 0, Y - 10, tipo=23, tiles_w=11)
    f.add("decoracao", 112, Y - 22, tipo=23, tiles_w=10)
    # luz no arco (a tocha fica dentro da passagem, perto do chao)
    f.tocha(px(FACHADA[0] + 2), Y - 28)


def _objetos(f, Y):
    f.add("player", 72, Y)
    f.add("dica", meio(col_corredor(8)), Y, texto="O CORREDOR DO REI LEVA À SALA DO TRONO.|A PATA ESTÁ PRESA LÁ NO ALTO DA TORRE!")
    # chave no ressalto e a porta trancada
    f.add("chave", meio(col_corredor(39)), px(12))
    f.add("porta", px(col_corredor(45)), Y, trancada=True)
    f.add("checkpoint", meio(col_corredor(48)), Y)
    f.add("gaviaozinho", meio(col_corredor(24)), 136)
    f.add("gaviaozinho", meio(col_corredor(52)), 152)
    f.add("flor", meio(col_corredor(57)), Y)
    # caixa na placa segura a porta aberta
    caixa = f.add("caixa", meio(col_corredor(64)), Y)
    porta = f.add("porta", px(col_corredor(76)), Y, nome="PortaPlaca")
    # passou da porta (empurrada ou arremessada) e o pato voltou ao checkpoint: a porta fecha com a
    # caixa do outro lado; a guarda a devolve. No vao (ate 24 px depois) ela ainda segura a porta.
    x_porta = px(col_corredor(76))
    f.add("guarda_caixas", 0, 0, nome="GuardaCaixa1", caixas=NPA(["../../" + caixa]),
          alcance=R2((0, 0, x_porta + 24, Y + 48)), lado=R2((0, 0, x_porta, Y + 48)))
    f.add("placa", px(col_corredor(70)), Y, alvos=NPA(["../../" + porta]))
    # salao de cima
    f.add("vida", meio(col_corredor(88)), px(F - 5))
    f.add("gaviaozinho", meio(col_corredor(92)), 104)
    f.add("flor", meio(col_corredor(96)), px(F - 5))
    # plataforma movel: 1 bloco acima do chao (o pulo simples de 30 px sobe 16; antes ficava a
    # 32 px, que agora pediria o pulo duplo) e para 1 bloco antes do chao do outro lado
    f.add("checkpoint", meio(col_corredor(106)), Y)
    f.add("plataforma", px(col_corredor(110)), px(15), tiles_w=3, deslocamento=V2((80, 0)))
    f.add("flor", meio(col_corredor(128)), px(F - 2))
    f.add("gaviaozinho", meio(col_corredor(140)), 152)
    # fim estendido: a placa da sala do trono
    saida(f, F)


def _enfeita_corredor(f):
    """Corredor de gala (pedido 2026-12-21): armaduras, estantes e vasos no chao, quadros, escudos
    e tapecarias nas paredes; so por dentro da fachada."""
    dentro = (px(FACHADA[1] + 2), 0, f.mapa.cols * 16, f.mapa.rows * 16)
    et.pecas_de_chao(f, dentro, [ARMADURA, VASO, ESTANTE, CAIXOTES, VASO, BARRIL], passo=152, largura_min=6)
    et.pecas_de_parede(f, dentro, [QUADROS, TAPECARIA, ESCUDO, QUADROS, RETRATO], dist=136)
    et.teias(f, dentro, dist=320)


def corredor_do_rei():
    f = Fase("fase4", 170 + DX4, 18, hora=3, andar=0, tema=6, tema_seguinte=7,
             tema_anterior=5, anterior_ate=px(FACHADA[0]))
    m = f.mapa
    m.moldura()
    Y = px(F)
    _lado_de_fora(f, m)
    _terreno(f, m)
    _tapetes(f, m)
    _brejo_e_arco(f, Y)
    _objetos(f, Y)
    # tochas so por dentro (do lado de fora nao ha parede atras delas)
    tochas_auto(f, evita=[(0, 0, px(FACHADA[1] + 1), px(F))])
    # (15 = piso do corredor; da coluna 100 em diante: a segunda colina, perto do fim, longe da
    # escada que o pato sobe no comeco)
    pena_escondida(f, col_de=100, acima_de=15)
    _enfeita_corredor(f)
    return f

