"""Fase 8 (fase7): VENTO FORTE (ver a docstring do fases_torre.py)."""
import enfeites_torre as et
from fases_torre_partes.comum import pena_escondida, saida
from fases_torre_partes.escadas import no_degrau, pilar, vai_e_volta
from gerar_partes.decor_torre import (ARMADURA, BARRIL, CAIXOTES, CANDELABRO, ESCUDO, ESTANTE,
                                     JANELA_QUEBRADA, PILHA_BARRIS, QUADROS, RETRATO, TAPECARIA, VASO,
                                     VELAS)
from gerar_partes.fase import Fase
from gerar_partes.tiles import meio, px
from gerar_partes.tochas import tochas_auto
from gerar_partes.valores_godot import PSA


def _torres_e_ventos(f, m):
    m.chao(1, 30, 90)
    m.bloco(1, 2, 3, 86)  # parede grossa da esquerda (o corredor de entrada fica embaixo)
    f.abertura(0, 90)

    pilar(f, 4, 2, 90, passagens=(90,))
    pilar(f, 15, 17, 90, passagens=(25, 75, 90))
    pilar(f, 19, 17, 62, passagens=(38, 62))
    # E1: do chao 90 ao patamar 75 (direita)
    vai_e_volta(f, 4, 15, 90, 3, 1, pedras_em=(0,))
    f.add("vento", px(5), px(90), nome="Rajada1", tiles_w=10, tiles_h=15, direcao=1, forca=0.5,
          rajada=True)
    # corrente 1: do ressalto 75 ao patamar 62 da torre D
    m.bloco(16, 75, 18, 75)
    f.add("vento", px(16), px(75), nome="Corrente1", tiles_w=3, tiles_h=15, direcao=2, forca=0.5)
    # D: do patamar 62 (esquerda) ao 38 (esquerda)
    vai_e_volta(f, 19, 31, 62, 4, 1, pedras_em=(1, 2), patamar_base=True)
    f.add("vento", px(20), px(62), nome="Rajada2", tiles_w=11, tiles_h=12, direcao=0, forca=0.5,
          rajada=True, atraso=60)
    f.add("vento", px(20), px(50), nome="Rajada3", tiles_w=11, tiles_h=12, direcao=1, forca=0.5,
          rajada=True, atraso=120)
    # corrente 2: do ressalto 38 ao patamar 25 da torre E
    m.bloco(16, 38, 18, 38)
    f.add("vento", px(16), px(38), nome="Corrente2", tiles_w=3, tiles_h=15, direcao=2, forca=0.5)
    # E2: do patamar 25 (direita) ao 15 (direita, emenda com o salao do topo)
    vai_e_volta(f, 4, 15, 25, 2, -1, patamar_base=True)
    f.add("vento", px(5), px(25), nome="Rajada4", tiles_w=10, tiles_h=10, direcao=0, forca=0.5,
          rajada=True, tempo_ligado=120, tempo_desligado=150)
    # topo: piso ate a placa e o tapete do fim ate a borda (emenda com o poco alto)
    m.bloco(15, 15, 30, 16)
    m.tapete(22, 31, 15, ponta_dir=False)
    # comeco: o tapete do topo da escadaria (fase6 termina com ele ate a borda) entra pela porta
    # e acaba no pe da escada (a primeira subida comeca na coluna 6)
    m.tapete(0, 5, 90, ponta_esq=False)
    f.abertura(31, 15)


def _objetos(f):
    f.add("player", 56, px(90))
    # menos placas (pedido 2026-11-28d): so o aviso da pedra solta (a de historia saiu)
    # bicho-dica no lugar da placa (pedido 2026-12-13)
    f.add("animal", meio(23), px(50), nome="Coruja", bicho="coruja",
          falas=PSA(["UH-UH! PEDRA SOLTA LÁ EM CIMA!", "ESPERE A RAJADA PASSAR|ANTES DE ATRAVESSAR."]))
    f.add("flor", meio(27), px(90))  # salao de baixo da torre D
    f.add("flor", *no_degrau((23, 59), 1, 1))  # 3o degrau do 1o lance da torre D
    f.add("flor", meio(5), px(80))
    f.add("flor", meio(5), px(20))
    f.add("vida", meio(21), px(90))
    f.add("checkpoint", meio(13), px(75))
    f.add("checkpoint", meio(22), px(62))
    f.add("checkpoint", meio(21), px(38))
    f.add("checkpoint", meio(17), px(15))
    # gavioezinhos (voam baixo e devagar): so sobre piso reto, sem lance na faixa da patrulha
    # (nunca entre plataformas na diagonal). O antigo Gaviaozinho2 (no meio dos lances da torre D)
    # saiu: ali nao ha patamar nivelado sem lance; o 4 patrulha a chamine sobre o vao.
    # Faixas com a mascara de +-8 px (conferir_gavioezinhos): G3 no patamar fino 38 (x 320..384,
    # o lance desce na coluna 24) com alcance 24 -> mascara 320..384; G5 no patamar 15 (o lance
    # chega na coluna 10) em meio(14) com alcance 32 -> mascara 192..272.
    # o 1 saiu do pe da escada E (pedido 2026-12-13: atrapalhava a primeira subida) e guarda o
    # salao opcional embaixo da torre D, entre a vida e a flor
    f.add("gaviaozinho", meio(24), px(90) - 20, nome="Gaviaozinho1", alcance=40.0)  # salao de baixo da D
    f.add("aguia", meio(24), px(56) - 80)
    f.add("gaviaozinho", meio(21) + 8, px(38) - 20, nome="Gaviaozinho3", alcance=24.0)  # patamar 38
    f.add("gaviaozinho", meio(17), px(30), nome="Gaviaozinho4", alcance=16.0)
    f.add("aguia", meio(9), px(32))
    f.add("gaviaozinho", meio(14), px(15) - 20, nome="Gaviaozinho5", alcance=32.0)  # patamar 15


def vento_forte():
    """32 x 95 (512 x 1520 px, ~7 telas). Duas torres de escada vai-e-volta: E (colunas 5..14,
    lances de 5, pilares 4 e 15) e D (colunas 20..30, lances de 6, pilar 19), com a chamine das
    correntes de ar entre elas (colunas 16..18). Rajadas sopram nos lances:
      chao 90 (entra pela esquerda, por baixo do pilar 4) -> E, 3 lances com rajada para a
      esquerda ate o patamar 75 (direita) -> corrente 1 na chamine ate o patamar 62 da D ->
      D, 4 lances (rajada para a direita nos dois de baixo, para a esquerda nos de cima) ate o
      patamar 38 (esquerda) -> corrente 2 ate o patamar 25 da E -> E, 2 lances com rajada para
      a direita ate o patamar 15 -> salao do topo e a placa na direita.
    Pedras em 3 patamares, 4 gavioezinhos e 2 aguias. Embaixo da torre D fica um salao opcional com a
    vida e uma flor, ligado ao chao da torre E pela passagem no pe do pilar 15 (linhas 87..89):
    do comeco, BAIXO + PULO no 1o lance (ou caindo de qualquer ponto da D) e andar pelo chao
    para a direita, por baixo do 1o lance. No patamar 44 a Rajada3 sopra contra quem vai ate a
    parede: atravessando as pedras durante a rajada (~47 quadros) elas caem (~160 px, com dano);
    a dica do patamar 50 avisa para esperar a calmaria (as listras avisam 40 quadros antes) ou
    pular direto para o lance de cima (pulo duplo)."""
    f = Fase("fase7", 32, 95, hora=4, andar=3, tema=9, tema_seguinte=10, transicao=400)
    m = f.mapa
    m.moldura()
    _torres_e_ventos(f, m)
    _objetos(f)
    saida(f, 15)
    tochas_auto(f, dist_min=160.0)
    _enfeita_vento(f)
    pena_escondida(f)
    return f


def _enfeita_vento(f):
    """Enfeites da torre no vento forte: armaduras, estantes e barris nos pisos sem rajada (chao
    de baixo, salao embaixo da torre D, patamar 38 e salao do topo), quadros, tapecarias, escudos
    e janelas nas paredes fora das listras do vento (decor_erro nao deixa peca de parede no
    vento), correntes no poco da torre E e no alto da torre D, teias nos cantos."""
    W, H = f.mapa.cols * 16, f.mapa.rows * 16
    f.sem_enfeite.append((px(16), px(17), px(19), px(76)))  # chamine das correntes
    # armaduras e estante nos pisos sem rajada: o salao embaixo da torre D e o salao do topo (os
    # patamares das torres sao estreitos, com tocha e o lance de cima colados)
    for x, y, tipo in [(300, px(90), ARMADURA), (476, px(90), ESTANTE), (300, px(15), ARMADURA),
                       (452, px(15), ARMADURA)]:
        et.tenta(f, x, y, tipo)
    et.pecas_de_chao(f, (0, px(63), W, H), [ARMADURA, VASO, PILHA_BARRIS, VELAS, BARRIL])
    et.pecas_de_chao(f, (0, px(17), W, px(63)), [ARMADURA, BARRIL, VELAS], passo=64, deslocar=0)
    et.pecas_de_chao(f, (0, 0, W, px(17)), [ESTANTE, CANDELABRO, ARMADURA, BARRIL, CAIXOTES], deslocar=1)
    et.pecas_de_parede(f, (0, 0, W, H), [JANELA_QUEBRADA, TAPECARIA, ESCUDO, JANELA_QUEBRADA, QUADROS], dist=96,
                       acima=(28, 36, 44, 56, 72, 96, 128))
    # poco da torre E (entre a rajada 4 e a rajada 1 nao ha lance): quadros pendurados em alturas
    # diferentes, sem piso perto (pecas_de_parede so olha acima dos pisos)
    for x, y, tipo in [(meio(7), px(33), TAPECARIA), (meio(12), px(42), RETRATO),
                       (meio(8), px(52), ESCUDO), (meio(12), px(60), TAPECARIA),
                       (meio(7), px(67), JANELA_QUEBRADA)]:
        et.tenta(f, x, y, tipo)
    et.correntes(f, [(meio(10), px(26)), (meio(13), px(26)), (meio(23), px(17)), (meio(28), px(17)),
                     (meio(6), px(2)), (meio(26), px(2))], maximo=7)
    et.teias(f, (0, 0, W, H), dist=200)

