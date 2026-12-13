"""Fase 10 (fase_final): O TOPO DA TORRE (ver a docstring do fases_torre.py). Desde o pedido de
2026-12-13 e o TERRACO a ceu aberto: sem teto, com ameias (decoracao tipo 37) ao longo do
caminho e da arena; o pato sai pela porta de madeira do terraco (portao_topo, arte de
revisao_37_porta_terraco.py). Nada pendurado no ar: sem estandartes nem tochas de parede (nao ha
parede ao fundo), so na casinha da escada e no portal da porta grande."""
import enfeites_torre as et
from fases_torre_partes.comum import aberturas, pena_escondida, saida
from gerar_partes.decor_torre import AMEIA
from gerar_partes.fase import Fase
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NP, PSA, PV2, R2, V2

# ------------------------------------------------------------------- Fase 10
PORTAO_F10 = (1, 3)  # colunas do portao do topo no comeco da fase 10

LINHA_CHAO = 12  # chao (y = 192) numa sala de 14 linhas
# A arena e a mesma da luta final de antes, deslocada (ARENA_OX, ARENA_OY): 320 px de largura entre as
# grades (o resto da tela vira parede escura, arena_chefe.gd), ressaltos e caixas iguais.
# Pedido 2026-11-28d: a arena andou 3 blocos para a direita (ARENA_OX 1280 -> 1328): entre a porta
# grande e a grade da entrada fica uma antessala de 3 blocos com teto (a passagem da porta
# para a arena), e os ressaltos viraram MEIO-BLOCOS finos (patamar fino da linha 10: sobe por
# baixo, BAIXO + PULO desce; o Rei despencando e as caixas pousam neles, o mergulho atravessa).
ARENA_OX, ARENA_OY = 1328, 32
ARENA_ANDOU = 3  # colunas que a arena andou


def _terreno(f, m):
    m.chao(1, 14, LINHA_CHAO)
    # o portao do topo (colunas 1..3, 48x64 em cima do chao) com a parede ate o teto em cima: o
    # pato entra pela abertura da borda e sai de dentro dele (fim da fase 9 = o mesmo portao). O
    # muro da frente (portao_topo.gd, muro_frente padrao) cobre a coluna 0 entre a ombreira e a
    # borda na altura do portao; em cima dele a parede de tiles fecha ate o teto.
    m.vazio(1, 0, m.cols - 2, 1)  # ceu aberto: sem teto
    m.bloco(0, 3, PORTAO_F10[1] + 1, LINHA_CHAO - 5)  # casinha da escada, com a porta do terraco
    m.escada_sobe(15, LINHA_CHAO, 2)
    m.chao(17, 24, LINHA_CHAO - 2)
    m.escada_desce(25, LINHA_CHAO - 2, 2)
    m.chao(27, 30, LINHA_CHAO)
    m.chao(35, 55, LINHA_CHAO)
    # bloco para pular por cima (2 blocos) com um degrau de 1 bloco antes: o pulo simples novo
    # (30 px) nao sobe 32 px de uma vez
    m.bloco(50, 10, 52, 11)
    m.bloco(49, 11, 49, 11)
    m.chao(61, m.cols - 2, LINHA_CHAO)
    # a porta grande (colunas 88..91) e a parede em cima dela, que segue pela antessala ate a grade
    m.bloco(88, 2, 91 + ARENA_ANDOU, 5)
    # arena: grades nas colunas 95 e 114, com lintel; ressaltos finos (meio-bloco)
    m.bloco(92 + ARENA_ANDOU, 2, 92 + ARENA_ANDOU, 8)
    m.bloco(111 + ARENA_ANDOU, 2, 111 + ARENA_ANDOU, 8)
    m.patamar(95 + ARENA_ANDOU, 97 + ARENA_ANDOU, 9)
    m.patamar(106 + ARENA_ANDOU, 108 + ARENA_ANDOU, 9)
    aberturas(f, LINHA_CHAO, LINHA_CHAO)

    # o tapete vem do fim da fase 9 pela soleira do portao (sem ponta na borda esquerda)
    m.tapete(0, 14, LINHA_CHAO, ponta_esq=False)  # da coluna 0: o fim da fase8 tem tapete ate a borda
    for a, b in [(27, 30), (35, 48), (53, 55), (61, 91 + ARENA_ANDOU), (112 + ARENA_ANDOU, m.cols - 2)]:
        m.tapete(a, b, LINHA_CHAO)
    m.tapete(18, 23, LINHA_CHAO - 2)


def _ameias(f):
    """O parapeito do terraco: ameias no chao, atras do pato, de 32 em 32 px (pecas_de_chao pula
    as que esbarram em objeto, escada ou estrutura)."""
    W = f.mapa.cols * 16
    et.pecas_de_chao(f, (0, 0, W, f.mapa.rows * 16), [AMEIA], passo=32, deslocar=0)


def _objetos_do_corredor(f, Y):
    f.add("portao_topo", px(PORTAO_F10[0]) + 24, Y, nome="PortaoTopo", modo=1, direcao=1)
    f.add("player", 104, Y)
    f.add("dica", meio(10), Y, texto="O TOPO DA TORRE!|A PATA ESTÁ ATRÁS DA PORTA GRANDE!")
    f.add("gaviaozinho", meio(21), 88)
    f.add("gaviaozinho", meio(33), 104)
    f.add("checkpoint", meio(38), Y)
    f.add("flor", meio(44), Y)
    f.add("aguia", meio(46), 72)
    f.add("flor", meio(51), px(10))
    f.add("plataforma", px(57), px(12), tiles_w=2, deslocamento=V2((32, 0)))
    f.add("gaviaozinho", meio(66), 104)
    f.add("vida", meio(70), Y)
    f.add("checkpoint", meio(74), Y)
    # entrar_ate: o pato entra sozinho ate 64 px dentro da arena (a antessala tem 3 blocos)
    f.add("porta_trono", px(90), Y, nome="PortaGrande", entrar_ate=144.0)


def _arena(f, Y):
    # caixas: uma em cada ressalto fino (pousam nele: caixa.gd usa hits_pe) e uma de reserva no
    # chao, junto da grade da saida (fora do meio da arena, onde o pato desvia); arremessada no
    # Rei ela o atordoa (gaviao_chefe.gd acerto_de_caixa), quica e fica no chao para pegar de novo
    # (nao quebra; fora do mapa volta ao lugar)
    f.add("caixa", 264 + ARENA_OX, 112 + ARENA_OY)
    f.add("caixa", 440 + ARENA_OX, 112 + ARENA_OY)
    f.add("caixa", 480 + ARENA_OX, 160 + ARENA_OY)
    f.add("flor", 456 + ARENA_OX, 112 + ARENA_OY)
    f.add("gaviao_chefe", 352 + ARENA_OX, 66 + ARENA_OY, nome="Gaviao", limite_esq=208.0 + ARENA_OX,
          limite_dir=496.0 + ARENA_OX, chao=float(Y), altura_voo=66.0 + ARENA_OY,
          falas_inicio=PSA(["REI GAVIÃO: VOCÊ CHEGOU ATÉ AQUI?!",
                            "A PATA É MINHA! DESTA VEZ EU NÃO VOU FUGIR!"]))
    f.add("arena_chefe", 0, 0, nome="ArenaChefe", retangulo=R2((192 + ARENA_OX, -24 + ARENA_OY, 320, 216)),
          tipo_portao="torre", portoes_entrada=PV2([(192 + ARENA_OX, Y)]),
          portoes_saida=PV2([(496 + ARENA_OX, Y)]), chefe=NP("../../Entidades/Gaviao"),
          reabrir_entrada=True)


def topo_da_torre():
    f = Fase("fase_final", 128, 14, hora=4, andar=4, tema=11)
    m = f.mapa
    m.moldura()
    Y = px(LINHA_CHAO)
    _terreno(f, m)
    _objetos_do_corredor(f, Y)
    _arena(f, Y)
    saida(f, LINHA_CHAO)
    pena_escondida(f, col_ate=86)  # antes da porta grande e da arena (e antes das ameias)
    _ameias(f)
    return f

