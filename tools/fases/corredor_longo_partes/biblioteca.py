"""Trecho 2, a biblioteca em ziguezague: tres andares com uma estante sobre trilho em cada um (degrau,
passagem e ponte), o sotao das duas caixas empilhadas e o poco que desce ate o salao dos lustres."""
from corredor_longo_partes.medidas import (ANDAR, BIBLIOTECA, F, gaviaozinho, guarda, retangulo)
from gerar_partes.tiles import meio, px
from gerar_partes.valores_godot import R2I, V2

TERREO, PRIMEIRO, SEGUNDO, SOTAO = F, F - ANDAR, F - 2 * ANDAR, F - 3 * ANDAR
# nome: (piso, coluna do comeco, primeira e ultima colunas da borda esquerda no trilho)
ESTANTES = {"EstanteDegrau": (TERREO, 150, 142, 183), "EstantePassagem": (PRIMEIRO, 150, 107, 150),
            "EstantePonte": (SEGUNDO, 121, 118, 128)}
# A da passagem comeca tapando um vao de 3 blocos sob a parede: quem ja passou por ela so a empurra de
# volta ate sobrar o lugar de pular por cima (senao ela taparia o vao com o pato do outro lado)
VOLTA_DA_PASSAGEM = ESTANTES["EstantePassagem"][1] - 5
FOSSO = (128, 137)  # 160 px: com a estante de ponte sobram 112 (longe do sotao, que cortaria o pulo)
PAREDE_DO_POCO = (190, 191)
SOTAO_COLUNAS = (146, 177)


def monta_biblioteca(f):
    m = f.mapa
    m.bloco(BIBLIOTECA[0], 2, BIBLIOTECA[1], SOTAO - ANDAR)
    m.chao(BIBLIOTECA[0], BIBLIOTECA[1], TERREO)
    m.bloco(BIBLIOTECA[0], SOTAO - ANDAR, BIBLIOTECA[0], F - 5)  # a parede da entrada
    m.bloco(BIBLIOTECA[1], SOTAO - ANDAR, BIBLIOTECA[1], F - 8)  # a do poco, com a saida embaixo
    m.bloco(101, PRIMEIRO, 177, PRIMEIRO)
    m.bloco(186, PRIMEIRO, 189, PRIMEIRO)
    m.bloco(115, SEGUNDO, PAREDE_DO_POCO[1], SEGUNDO)
    m.bloco(101, SEGUNDO, 105, SEGUNDO)
    m.vazio(FOSSO[0], SEGUNDO, FOSSO[1], SEGUNDO)
    m.bloco(PAREDE_DO_POCO[0], SEGUNDO + 1, PAREDE_DO_POCO[1], TERREO - 1)
    m.bloco(150, PRIMEIRO - 7, 152, PRIMEIRO - 4)  # a estante tapa a passagem embaixo desta parede
    # apoios das subidas: 6 blocos acima do piso, so alcancados de cima da estante
    f.fundo.patamar(180, 182, TERREO - 6)
    f.fundo.patamar(110, 112, PRIMEIRO - 6)
    f.fundo.patamar(116, 118, TERREO - 3)
    for coluna, linha in ((192, SEGUNDO + 4), (196, SEGUNDO + 8), (192, SEGUNDO + 12)):
        f.fundo.patamar(coluna, coluna + 3, linha)  # o poco: 4 blocos de cada vez, sem dano
    _sotao(f, m)


def _sotao(f, m):
    m.bloco(181, SEGUNDO - 5, 184, SEGUNDO - 5)  # prateleira alta: duas caixas empilhadas
    m.bloco(SOTAO_COLUNAS[0], SOTAO, SOTAO_COLUNAS[1], SOTAO)
    m.bloco(143, SOTAO - 7, 145, SOTAO)
    m.bloco(188, SOTAO - 7, 189, SOTAO)
    f.add("parede_falsa", 0, 0, nome="ParedeFalsa", celulas=R2I((145, SOTAO - 2, 1, 2)))
    f.add("pena_dourada", meio(145), px(SOTAO), nome="PenaDourada")
    f.sem_enfeite.append((px(142), px(SOTAO - 4), px(149), px(SOTAO)))


def objetos_da_biblioteca(f):
    for nome, (piso, coluna, primeira, ultima) in ESTANTES.items():
        limite = {"direita_ate": float(px(VOLTA_DA_PASSAGEM))} if nome == "EstantePassagem" else {}
        f.add("estante_deslizante", px(coluna), px(piso), nome=nome, trilho=V2((px(primeira), px(ultima))), **limite)
        # nada de enfeite no trecho do trilho: as estantes do fundo se confundiriam com a que desliza
        f.sem_enfeite.append((px(primeira), px(piso - 3), px(ultima + 3), px(piso)))
    caixas = [f.add("caixa", meio(coluna), px(SEGUNDO), nome="CaixaEstante%d" % n) for n, coluna in ((1, 171), (2, 176))]
    guarda(f, "GuardaBiblioteca", caixas, retangulo(px(167), px(SEGUNDO - 7), px(190), px(SEGUNDO) + 1))
    f.add("flor", meio(117), px(TERREO - 3))
    f.add("flor", meio(160), px(SOTAO))
    f.add("vida", meio(152), px(SOTAO))
    f.add("checkpoint", meio(172), px(PRIMEIRO))
    f.add("checkpoint", meio(143), px(SEGUNDO))
    gaviaozinho(f, 128, TERREO)
    gaviaozinho(f, 162, PRIMEIRO)
    gaviaozinho(f, 170, SOTAO, alcance=40.0)
