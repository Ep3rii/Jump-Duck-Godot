"""Fase 9 (fase8): O POCO ALTO, redesenhada (pedido 2026-12-13; ver a docstring de poco_alto()).

Andares de 14 linhas (a superficie de cada um) e as correntes de ar que os ligam, alternando os
lados: cada corrente tem 16 linhas e passa 2 linhas acima do piso de cima (o pato boia, anda
para o lado e pisa no andar). Pedras que caem sempre de 3 blocos com vaos de 3: o pulo correndo
da beirada (com a pausa no pico) pousa no meio da pedra, nunca passa dela."""
import enfeites_torre as et
from fases_torre_partes.escadas import pedras
from fases_torre_partes.comum import pena_escondida
from gerar_partes.decor_torre import ARMADURA, BARRIL, ESCUDO, ESTANTE, JANELA_GRADE, RETRATO, TAPECARIA
from gerar_partes.fase import Fase
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NP
from gerar_partes.tochas import tochas_auto

COLS, ROWS = 48, 72
A, B, C, D, ALTO = 68, 54, 40, 26, 12  # superficies dos andares (de baixo para cima)
CORRENTE_H = 16  # linhas: do piso de baixo ate 2 linhas acima do piso de cima
ESQ, DIR = 1, 44  # coluna da esquerda das correntes (3 de largura) junto as paredes
CLARABOIA = (38, 41)  # por ali o Rei Gaviao desce (rei_passagem.gd, valores padrao)
PORTA_COL = 44  # coluna da porta do topo (a passagem do alto, linhas 9..11)


def _laje(m, linha, cols):
    """Piso de 2 linhas de espessura nas colunas dadas (lista de (x0, x1))."""
    for x0, x1 in cols:
        m.bloco(x0, linha, x1, linha + 1)


def _pedras_do_vao(f, linha, cols):
    for x0 in cols:
        pedras(f, x0, linha, w=3)


def _estrutura(f, m):
    m.moldura()
    m.vazio(CLARABOIA[0], 0, CLARABOIA[1], 1)
    m.chao(1, 46, A)
    _laje(m, B, [(1, 14), (36, 43)])  # colunas 44..46: passa a corrente A
    _laje(m, C, [(4, 25), (29, 46)])  # 1..3: corrente B; 26..28: buraco
    _laje(m, D, [(1, 20), (36, 43)])  # 44..46: corrente C
    _laje(m, ALTO, [(4, 13), (35, 47)])  # 1..3: corrente D; 14..34: o vao das pedras
    m.bloco(36, 56, 36, 64)  # parede em cima da Porta1 (ninguem pula por cima)
    m.bloco(12, C - 3, 13, C - 1)  # pilar alto (so o pulo duplo sobe)
    m.bloco(19, C - 2, 21, C - 1)  # pilar baixo
    m.bloco(43, 2, 46, 8)  # parede em cima da porta do topo, ate o teto (ninguem passa por cima)
    f.abertura(0, A)
    f.abertura(COLS - 1, ALTO)
    m.tapete(0, 5, A, ponta_esq=False)  # o tapete do topo do vento forte entra pela porta
    m.tapete(38, 47, ALTO, ponta_dir=False)  # e o do fim passa pela soleira do portao


def _correntes_e_vento(f):
    for nome, col, base in (("CorrenteA", DIR, A), ("CorrenteB", ESQ, B), ("CorrenteC", DIR, C),
                            ("CorrenteD", ESQ, D)):
        f.add("vento", px(col), px(base), nome=nome, tiles_w=3, tiles_h=CORRENTE_H, direcao=2, forca=0.5)
    # rajada contra quem atravessa a ponte de pedras do andar B (para a esquerda)
    f.add("vento", px(15), px(B), nome="Rajada1", tiles_w=21, tiles_h=6, direcao=0, forca=0.5,
          rajada=True, tempo_ligado=120, tempo_desligado=150)
    _pedras_do_vao(f, B, (18, 24, 30))
    _pedras_do_vao(f, D, (24, 30))
    _pedras_do_vao(f, ALTO, (17, 23, 29))


def _andar_a(f):
    """Entrada, gaviaozinho no chao reto, chave e a porta trancada; a corrente A sobe."""
    f.add("player", 56, px(A))
    f.add("dica", 88, px(A), nome="Dica1", texto="LÁ DO ALTO, A PATA|CHAMA POR SOCORRO!")
    f.add("gaviaozinho", meio(13), px(A) - 20, nome="Gaviaozinho1", alcance=40.0)
    f.add("flor", meio(20), px(A))
    f.add("chave", meio(26), px(A), nome="Chave1")
    f.add("porta", px(36), px(A), nome="Porta1", trancada=True)
    f.add("vida", meio(39), px(A))
    f.add("checkpoint", meio(41), px(A))


def _andar_b(f):
    """Ponte de pedras para a esquerda com a rajada contra; a corrente B sobe na esquerda."""
    f.add("checkpoint", meio(40), px(B))
    f.add("flor", meio(25), px(B))  # em cima da pedra do meio


def _andar_c(f):
    """Pilares (alto: pulo duplo, com a flor em cima; baixo), buraco e a aguia; corrente C."""
    f.add("checkpoint", meio(6), px(C))
    f.add("flor", px(13), px(C - 3))
    f.add("aguia", meio(27), px(C) - 72)
    f.add("gaviaozinho", meio(36), px(C) - 20, nome="Gaviaozinho2", alcance=40.0)


def _andar_d(f):
    """Pedras sobre o vao para a esquerda e um gaviaozinho no piso reto; corrente D."""
    f.add("checkpoint", meio(41), px(D))
    f.add("flor", meio(31), px(D))
    f.add("gaviaozinho", meio(12), px(D) - 20, nome="Gaviaozinho3", alcance=48.0)


def _alto(f):
    """Sala do portao: a corrente D pousa na plataforma da esquerda (o Rei passa), a chave 2,
    o vao de pedras e o portao do topo em primeiro plano."""
    f.add("checkpoint", meio(6), px(ALTO))
    f.add("chave", meio(9), px(ALTO), nome="Chave2")
    f.add("flor", meio(24), px(ALTO))
    f.add("flor", meio(30), px(ALTO))
    f.add("aguia", 520, 72)
    # a porta do topo (pedido 2026-12-13): a porta trancada comum, de frente na passagem, como as
    # outras da torre; abre com a chave 2 e logo depois dela a saida leva a fase 10
    f.add("porta", px(PORTA_COL), px(ALTO), nome="PortaTopo", trancada=True,
          aviso_trancada="A PORTA ESTÁ TRANCADA... PRECISA DA CHAVE!")
    f.add("saida", 744, px(ALTO), nome="Saida", direcao=1, invisivel=True)
    f.add("rei_passagem", 640, -40, nome="ReiPassagem", porta_da_saida=NP("../../Mecanicas/PortaTopo"))
    for x in (584, 648):
        f.tocha(x, 152)


def poco_alto():
    """48 x 72 (768 x 1152 px, ~6 telas de altura). O pato entra por baixo, na esquerda, e sobe
    quatro andares ate a sala do portao:
      A (chao 68, para a direita): gaviaozinho, a Chave1 e a Porta1 trancada; a corrente A sobe
        na direita;
      B (54, para a esquerda): ponte de 3 pedras sobre o poco com a Rajada1 contra (cair leva de
        volta ao andar A); corrente B na esquerda;
      C (40, para a direita): pilar alto com a flor (pulo duplo), pilar baixo, buraco de 3 com a
        aguia em cima e um gaviaozinho; corrente C na direita;
      D (26, para a esquerda): 2 pedras sobre o vao e um gaviaozinho; corrente D na esquerda;
      ALTO (12): a corrente D pousa na plataforma da esquerda, onde o Rei Gaviao desce pela
        claraboia e provoca (rei_passagem.gd, valores padrao); a Chave2, o vao com 3 pedras e o
        a PORTA DO TOPO (porta trancada: abre com a chave; logo atras dela, a saida invisivel).
    6 flores, 1 vida, 5 checkpoints."""
    f = Fase("fase8", COLS, ROWS, hora=4, andar=3, tema=10, tema_seguinte=11, transicao=300)
    _estrutura(f, f.mapa)
    _correntes_e_vento(f)
    for andar in (_andar_a, _andar_b, _andar_c, _andar_d, _alto):
        andar(f)
    correntes = [(px(ESQ) - 8, 0, px(ESQ + 3) + 8, px(ROWS)), (px(DIR) - 8, 0, px(DIR + 3) + 8, px(ROWS))]
    f.sem_enfeite.extend(correntes)
    tochas_auto(f, dist_min=160.0, evita=correntes)
    W, H = COLS * 16, ROWS * 16
    et.pecas_de_chao(f, (0, px(ALTO + 2), W, H), [ARMADURA, ESTANTE, BARRIL], passo=96, deslocar=0)
    et.pecas_de_parede(f, (0, px(ALTO + 2), W, H), [TAPECARIA, ESCUDO, RETRATO, JANELA_GRADE], dist=112,
                       acima=(32, 48, 72, 96))
    pena_escondida(f)
    return f
