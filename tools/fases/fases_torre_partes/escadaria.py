"""Fase 7 (fase6): A ESCADARIA (ver a docstring do fases_torre.py)."""
import enfeites_torre as et
from fases_torre_partes.comum import pena_escondida, saida
from fases_torre_partes.escadas import no_degrau, passarela, pilar, vai_e_volta
from gerar_partes.decor_torre import (ARMADURA, BARRIL, CAIXOTES, CANDELABRO, ESCUDO, ESTANTE, JANELA_GRADE,
                                     MESA_MAPA, PILHA_BARRIS, QUADROS, RETRATO, TAPECARIA, VASO, VELAS)
from gerar_partes.fase import Fase
from gerar_partes.tiles import meio, px
from gerar_partes.tochas import tochas_auto
from gerar_partes.valores_godot import PSA


def _torres_e_passarelas(f, m):
    m.chao(1, 38, 76)
    f.abertura(0, 76)

    # pilares: o da torre E desce so ate a passarela 56 (embaixo e o salao de entrada); o da
    # torre D vai ate o chao, com a passagem de baixo aberta (linhas 73..75)
    pilar(f, 11, 18, 56, passagens=(26, 46, 56))
    pilar(f, 28, 18, 72, passagens=(26, 46, 56))
    # D1: do chao 76 ao patamar 56 (esquerda)
    vai_e_volta(f, 28, 39, 76, 4, 1, pedras_em=(2,))
    passarela(f, 12, 27, 56, vao=[(16, 2), (20, 2)])
    # E1: do patamar 56 (direita) ao 46 (direita)
    vai_e_volta(f, 0, 11, 56, 2, -1, pedras_em=(0,), patamar_base=True)
    passarela(f, 12, 27, 46, vao=[(15, 2), (19, 2)])
    # D2: do patamar 46 (esquerda) ao 26 (esquerda)
    vai_e_volta(f, 28, 39, 46, 4, 1, pedras_em=(1,), patamar_base=True)
    passarela(f, 12, 27, 26, vao=[(17, 2), (21, 2)])
    # E2: do patamar 26 (direita) ao 16 (direita, emenda com o salao do topo)
    vai_e_volta(f, 0, 11, 26, 2, -1, pedras_em=(0,), patamar_base=True)
    # ressaltos fora do caminho: vida no meio, flor na torre E (pulo duplo, 48 px)
    m.patamar(18, 20, 43)
    m.patamar(5, 7, 43)
    # topo: piso ate a placa e o tapete do fim ate a borda (emenda com o vento forte)
    m.bloco(11, 16, 38, 17)
    m.tapete(28, 39, 16, ponta_dir=False)
    # comeco: o tapete da sala do trono (fase5 termina com ele ate a borda) entra pela porta e
    # acaba no salao de entrada, antes da escada
    m.tapete(0, 14, 76, ponta_esq=False)
    f.abertura(39, 16)


def _objetos(f):
    f.add("player", 56, px(76))
    # menos placas (pedido 2026-11-28d): so a da mecanica nova (os degraus finos aparecem aqui
    # pela primeira vez); a de historia do comeco saiu
    # bicho-dica no lugar da placa (pedido 2026-12-13): a coruja ensina a descer pelos finos
    f.add("animal", meio(38), px(71), nome="Coruja", bicho="coruja",
          falas=PSA(["UH-UH! BAIXO + PULO DESCE|PELOS DEGRAUS FINOS.", "AS AVES DO REI VIGIAM|A ESCADARIA. CUIDADO!"]))
    # flores: no chao do salao, num degrau, no ressalto de fora e num patamar do alto
    f.add("flor", meio(20), px(76))
    f.add("flor", *no_degrau((4, 48), 1, 1))  # 3o degrau do 2o lance da torre E
    f.add("flor", meio(6), px(43))
    f.add("flor", meio(38), px(31))
    f.add("vida", meio(19), px(43))
    f.add("checkpoint", meio(26), px(56))
    f.add("checkpoint", meio(13), px(46))
    f.add("checkpoint", meio(26), px(26))
    # gavioezinhos (voam baixo e devagar, 20 px acima do piso): so sobre piso reto, sem lance na
    # faixa da patrulha, mascara de +-8 px incluida (nunca entre plataformas na diagonal; o
    # gerador confere em conferir_gavioezinhos); o 2 patrulha o vao sobre as pedras.
    # Patamares 46 e 16 da torre E: o lance chega na coluna 6, o piso reto vai de x 112 em
    # diante; G3/G5 em meio(10) com alcance 32 -> corpo em 128..208 (mascara 120..216)
    f.add("gaviaozinho", meio(26), px(76) - 20, alcance=40.0)  # salao de baixo
    # o corvo (ave cacadora do Rei, ideias extras de 2026-12-13) no lugar de um gaviaozinho: a
    # escadaria era o maior salto de dificuldade; ele cruza o vao da passarela 56 no alto
    f.add("corvo", meio(20), px(56) - 60, alcance=48.0)
    f.add("gaviaozinho", meio(10), px(46) - 20, alcance=32.0)  # patamar 46 da torre E
    f.add("aguia", meio(20), px(46) - 96)
    f.add("gaviaozinho", meio(26), px(46) - 20, alcance=40.0)  # passarela 46
    f.add("gaviaozinho", meio(10), px(16) - 20, alcance=32.0)  # patamar 16 (topo da torre E)


def escadaria():
    """40 x 81 (640 x 1296 px, ~6 telas). Duas torres de escada vai-e-volta lado a lado (E nas
    colunas 1..10, parede/pilar na 11; D nas colunas 29..38, pilar na 28; lances de 5 degraus)
    ligadas por passarelas com pedras que caem no vao do meio (colunas 12..27):
      chao 76 (o pato entra pela esquerda e atravessa o salao de baixo) -> D, 4 lances ate o
      patamar 56 (esquerda) -> passarela 56 para a esquerda -> E, 2 lances ate o patamar 46
      (direita) -> passarela 46 para a direita -> D, 4 lances ate o patamar 26 -> passarela 26
      para a esquerda -> E, 2 lances ate o patamar 16 -> salao do topo (16) e a placa na direita.
    Os pilares tem passagens nas linhas das passarelas. Pedras em 4 patamares; vida e uma flor
    em ressaltos finos (linha 43) fora do caminho, alcancados com pulo duplo."""
    f = Fase("fase6", 40, 81, hora=4, andar=2, tema=8, tema_seguinte=9, transicao=400)
    m = f.mapa
    m.moldura()
    _torres_e_passarelas(f, m)
    _objetos(f)
    saida(f, 16)
    tochas_auto(f, dist_min=160.0)
    _enfeita_escadaria(f)
    pena_escondida(f)
    return f


def _enfeita_escadaria(f):
    """Enfeites da torre na escadaria: salao de baixo e do topo cheios (estantes, armaduras,
    barris, velas, candelabro), quadros/tapecarias/escudos/janelas nas paredes das torres e do
    vao, correntes penduradas das passarelas no vao do meio e teias nos cantos."""
    W, H = f.mapa.cols * 16, f.mapa.rows * 16
    # chao: saloes e passarelas (as grandes), patamares junto da parede (as pequenas)
    et.pecas_de_chao(f, (0, px(57), W, H), [ESTANTE, ARMADURA, PILHA_BARRIS, VELAS, MESA_MAPA, VASO, BARRIL])
    et.pecas_de_chao(f, (0, 0, W, px(18)), [ARMADURA, CANDELABRO, ESTANTE, BARRIL, PILHA_BARRIS], deslocar=1)
    et.pecas_de_chao(f, (px(12), px(18), px(28), px(57)), [ARMADURA, BARRIL, CAIXOTES, ESTANTE], passo=72)
    et.pecas_de_chao(f, (0, px(18), W, px(57)), [BARRIL, VELAS], passo=200)
    # paredes
    et.pecas_de_parede(f, (0, 0, W, H), [TAPECARIA, QUADROS, ESCUDO, JANELA_GRADE, RETRATO])
    # correntes no vao do meio (debaixo das passarelas) e teias nos cantos
    et.correntes(f, [(meio(13), px(57)), (meio(25), px(57)), (meio(13), px(47)), (meio(26), px(47)),
                     (meio(14), px(27)), (meio(24), px(27)), (meio(20), px(2)), (meio(6), px(2))])
    et.gaiolas(f, (0, 0, W, H), dist=260, maximo=4)
    et.teias(f, (0, 0, W, H), dist=200)


