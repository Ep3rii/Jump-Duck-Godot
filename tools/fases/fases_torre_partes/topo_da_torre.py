"""Fase 10 (fase_final): O TOPO DA TORRE (ver a docstring do fases_torre.py). Desde o pedido de
2026-12-13 e o TERRACO a ceu aberto: sem teto, com ameias (decoracao tipo 37) ao longo do
caminho e da arena, numa TARDE SOMBRIA (parallax hora 6, ceu aberto). O pato comeca na porta da
casinha da escada (sem entrar andando pela borda: atravessaria a parede da casinha). Sem a porta
grande (pedido 2026-12-13: ela agora fecha o fim da fase 9): o corredor leva direto a arena do
Rei, ABERTA como a do jacare (barreira invisivel, sem grades) e mais larga que ela. Nada
pendurado no ar: sem estandartes nem tochas de parede (nao ha parede ao fundo)."""
import enfeites_torre as et
from fases_torre_partes.comum import aberturas, pena_escondida, saida
from gerar_partes.decor_torre import AMEIA
from gerar_partes.fase import Fase
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import NP, PSA, PV2, R2, V2

# ------------------------------------------------------------------- Fase 10
CASINHA_ATE = 4  # ultima coluna da casinha da escada (de onde o pato sai, no comeco)

LINHA_CHAO = 12  # chao (y = 192) numa sala de 14 linhas
# A arena e a mesma da luta final de antes, deslocada (ARENA_OX, ARENA_OY): 320 px de largura entre as
# grades (o resto da tela vira parede escura, arena_chefe.gd), ressaltos e caixas iguais.
# Pedido 2026-11-28d: a arena andou 3 blocos para a direita (ARENA_OX 1280 -> 1328): entre a porta
# grande e a grade da entrada fica uma antessala de 3 blocos com teto (a passagem da porta
# para a arena), e os ressaltos viraram MEIO-BLOCOS finos (patamar fino da linha 10: sobe por
# baixo, BAIXO + PULO desce; o Rei despencando e as caixas pousam neles, o mergulho atravessa).
ARENA_OX, ARENA_OY = 1328, 32
ARENA_ANDOU = 3  # colunas que a arena andou
# Pedido 2026-12-13: arena aberta e maior que a do jacare (512 px): 576 px (36 colunas) entre as
# barreiras invisiveis, da coluna 95 (x 1520) a 131 (x 2096). A fase cresceu 16 colunas.
ARENA_LARGURA = 576
ARENA_COL0 = 92 + ARENA_ANDOU  # primeira coluna da arena (barreira da entrada)
ARENA_COL_FIM = ARENA_COL0 + ARENA_LARGURA // 16  # coluna logo depois da barreira da saida
COLUNAS_FASE = 144
# Pedido 2026-12-13 (camera 0,25 mais longe: a tela das fases mostra 480x270): a sala precisa ter
# pelo menos 270 px de altura; as linhas novas sao chao embaixo (o piso continua na linha 12).
LINHAS_FASE = 17
ALTURA_TELA_FASE = 270  # camera.gd: BASE / ZOOM


def _terreno(f, m):
    m.chao(1, 14, LINHA_CHAO)
    m.vazio(1, 0, m.cols - 2, 1)  # ceu aberto: sem teto
    # casinha da escada: parede cheia ate o chao, com a porta aberta (porta.gd, comeca aberta) na
    # ultima coluna, por onde o pato sai andando
    m.bloco(0, 3, CASINHA_ATE, LINHA_CHAO - 4)
    m.bloco(0, LINHA_CHAO - 3, CASINHA_ATE - 1, LINHA_CHAO - 1)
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
    # ressaltos finos (meio-bloco): perto da entrada, no meio e perto da saida
    for c in (ARENA_COL0 + 3, ARENA_COL0 + 16, ARENA_COL0 + 29):
        m.patamar(c, c + 2, 9)
    aberturas(f, LINHA_CHAO, LINHA_CHAO)
    m.bloco(0, LINHA_CHAO - 3, 0, LINHA_CHAO - 1)  # a fase comeca dentro da casinha: sem vao na borda

    m.tapete(CASINHA_ATE, 14, LINHA_CHAO)  # da soleira da casinha
    for a, b in [(27, 30), (35, 48), (53, 55), (61, ARENA_COL0 - 1), (ARENA_COL_FIM, m.cols - 2)]:
        m.tapete(a, b, LINHA_CHAO)
    m.tapete(18, 23, LINHA_CHAO - 2)


def _ameias(f):
    """O parapeito do terraco: ameias no chao, atras do pato, de 32 em 32 px (pecas_de_chao pula
    as que esbarram em objeto, escada ou estrutura)."""
    W = f.mapa.cols * 16
    et.pecas_de_chao(f, (0, 0, W, f.mapa.rows * 16), [AMEIA], passo=32, deslocar=0)


def _objetos_do_corredor(f, Y):
    f.add("porta", px(CASINHA_ATE), Y, nome="PortaCasinha", abre_com_sinal=False)
    f.add("player", meio(CASINHA_ATE), Y)
    f.add("dica", meio(10), Y, texto="O TOPO DA TORRE!|O REI GAVIÃO ESPERA NA ARENA!")
    f.add("gaviaozinho", meio(21), 88)
    f.add("gaviaozinho", meio(33), 104)
    f.add("checkpoint", meio(38), Y)
    f.add("flor", meio(44), Y)
    f.add("aguia", meio(46), 72)
    f.add("flor", meio(51), px(10))
    f.add("plataforma", px(57), px(12), tiles_w=2, deslocamento=V2((32, 0)), tema=2)  # pedra da torre
    f.add("gaviaozinho", meio(66), 104)
    f.add("vida", meio(70), Y)
    f.add("checkpoint", meio(74), Y)


def _arena(f, Y):
    # caixas: nos ressaltos da ponta (pousam neles: caixa.gd usa hits_pe) e uma de reserva no
    # chao, perto da saida (fora do meio da arena, onde o pato desvia); arremessada no Rei ela o
    # atordoa (gaviao_chefe.gd acerto_de_caixa), quica e fica no chao para pegar de novo (nao
    # quebra; fora do mapa volta ao lugar)
    x0 = px(ARENA_COL0)
    x_fim = px(ARENA_COL_FIM) - 16  # barreira da saida (dentro do retangulo, encostada na borda)
    f.add("caixa", meio(ARENA_COL0 + 4), px(9))
    f.add("caixa", meio(ARENA_COL0 + 30), px(9))
    f.add("caixa", x_fim - 32, Y)
    f.add("flor", meio(ARENA_COL0 + 17), px(9))
    f.add("gaviao_chefe", x0 + ARENA_LARGURA // 2, 66 + ARENA_OY, nome="Gaviao", limite_esq=float(x0 + 16),
          limite_dir=float(x_fim), chao=float(Y), altura_voo=66.0 + ARENA_OY,
          falas_inicio=PSA(["REI GAVIÃO: VOCÊ CHEGOU ATÉ AQUI?!",
                            "A PATA É MINHA! DESTA VEZ EU NÃO VOU FUGIR!"]))
    f.add("arena_chefe", 0, 0, nome="ArenaChefe", retangulo=R2((x0, LINHAS_FASE * 16 - ALTURA_TELA_FASE, ARENA_LARGURA, ALTURA_TELA_FASE)),
          tipo_portao="torre", portoes_invisiveis=True, portoes_entrada=PV2([(x0, Y)]),
          portoes_saida=PV2([(x_fim, Y)]), chefe=NP("../../Entidades/Gaviao"), reabrir_entrada=True)


def topo_da_torre():
    f = Fase("fase_final", COLUNAS_FASE, LINHAS_FASE, hora=6, andar=4, tema=11, cenario=0,
             entrada_andando=False)
    m = f.mapa
    m.moldura()
    Y = px(LINHA_CHAO)
    _terreno(f, m)
    _objetos_do_corredor(f, Y)
    _arena(f, Y)
    saida(f, LINHA_CHAO)
    pena_escondida(f, col_ate=86)  # antes da arena (e antes das ameias)
    _ameias(f)
    return f

