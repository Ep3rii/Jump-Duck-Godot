"""Bichinhos do ambiente: borboleta (vista de cima) e libelula (de lado)."""
from revisao_12_ambiente_partes.cores import AZUL, AZUL_E, BRANCO, CIANO, CINZA, CINZA_L, CONT, OLHO
from revisao_12_ambiente_partes.grade import N, contorno, get, put, vazio

# ================================================================== borboleta
# Vista de cima: corpo na coluna 4, asas dos dois lados (2 px de asa + 1 px de contorno). A asa
# "abre" (largura 2), "fica de lado" (1) ou "fecha" (0, so a beirada de baixo aparece). Na descida
# a ponta da asa da frente vai para a frente (acima); na subida ela fica para tras. Antenas em 3
# posicoes e o corpo baixa 1 px na subida. Cada quadro e uma combinacao unica (largura, fase,
# antena), entao nenhum desenho se repete nem e so um deslocamento de outro.
#   quadro: (largura, fase 'd'escida/'s'ubida, antena 0-2, corpo desce 0/1)
BORB_QUADROS = [(0, "s", 0, 1), (0, "d", 0, 0), (1, "d", 0, 0), (1, "d", 1, 0),
                (2, "d", 1, 0), (2, "d", 2, 0), (2, "d", 0, 0), (1, "d", 2, 1),
                (1, "s", 2, 1), (2, "s", 2, 1), (2, "s", 1, 1), (2, "s", 0, 1),
                (1, "s", 0, 1), (1, "s", 1, 0), (0, "s", 1, 0), (0, "d", 1, 0)]
# asa direita (colunas 5 e 6), linhas relativas a cabeca: A asa, P ponta, S avesso (asa de lado)
BORB_FRENTE = {(2, "d"): [(-1, ".P"), (0, "AP"), (1, "AA")],
               (2, "s"): [(0, "PP"), (1, "AA")],
               (1, "d"): [(0, "P."), (1, "A."), (2, "A.")],
               (1, "s"): [(0, "S."), (1, "A."), (2, "P.")],
               # asa "fechada" (de perfil): continua aparecendo uma faixa de 2-3 px colorida
               # de cada lado do corpo, como nos quadros de asa de lado, para a borboleta se ler
               (0, "d"): [(0, "A."), (1, "S.")],
               (0, "s"): [(0, "S."), (1, "A.")]}
BORB_TRAS = {(2, "d"): [(2, "AA"), (3, "A.")],
             (2, "s"): [(2, "AA"), (3, "A.")],
             (1, "d"): [(2, "A."), (3, "S.")],
             (1, "s"): [(2, "S."), (3, "A.")],
             (0, "d"): [(2, "A.")],
             (0, "s"): [(2, "S.")]}
BORB_ANTENA = [((3, -1), (3, -2), (5, -1), (5, -2)),    # para cima
               ((3, -1), (2, -2), (5, -1), (6, -2)),    # abertas
               ((3, -1), (2, -1), (5, -1), (6, -1))]    # deitadas para os lados


def _pinta_linha_de_asa(asas, y, linha, cores):
    """Uma linha da asa direita e o seu espelho na asa esquerda."""
    for i, ch in enumerate(linha):
        if ch != ".":
            put(asas, 5 + i, y, cores[ch])
            put(asas, 3 - i, y, cores[ch])


def borboleta(f, cor_asa, cor_ponta, cor_avesso):
    larg, fase, ant, bob = BORB_QUADROS[f]
    cab = 2 + bob
    asas = vazio()
    cores = {"A": cor_asa, "P": cor_ponta, "S": cor_avesso}
    for dy, linha in BORB_FRENTE[(larg, fase)] + BORB_TRAS[(larg, fase)]:
        _pinta_linha_de_asa(asas, cab + dy, linha, cores)
    # luz de cima/esquerda: o pixel mais alto da asa esquerda fica branco quando a asa abre
    if larg == 2:
        y0 = min(y for y in range(8) if asas[y][3] is not None or asas[y][2] is not None)
        x0 = 2 if asas[y0][2] is not None else 3
        put(asas, x0, y0, BRANCO)
    contorno(asas, CONT)
    g = asas
    for y in range(cab, cab + 4):          # cabeca, torax e abdome (3e2731)
        put(g, 4, y, CONT)
    for (x, dy) in BORB_ANTENA[ant]:
        put(g, x, cab + dy, CONT)
    return g


# ================================================================== libelula
# Vista de lado, olhando para a DIREITA. As asas entram na silhueta e levam o mesmo contorno 3e2731
# do corpo (nenhum pixel da borda fica em c0cbdc ou ffffff, que sao as faixas de baixo do ceu de
# dia): miolo c0cbdc com a nervura 8b9bb4 na raiz. Cabeca de 2 px mais alta na ponta direita com o
# olho 262b44 em cima e o rabo afinando para a esquerda, para a direcao se ler no espelhamento.
# A asa de tras bate atrasada 3 quadros em relacao a da frente e o rabo curva.
LIB_ASA = [  # posicoes da asa: pixels a partir da raiz (do mais perto ao mais longe)
    [(0, 0), (0, -1), (1, -2)],          # 0 erguida para a frente
    [(0, 0), (0, -1), (0, -2)],          # 1 erguida
    [(0, 0), (-1, -1), (-1, -2)],        # 2 para tras e para cima
    [(0, 0), (-1, -1), (-2, -1)],        # 3 aberta para tras
    [(0, 0), (-1, 0), (-2, -1)],         # 4 quase deitada
    [(0, 0), (-1, 0), (-2, 0)],          # 5 deitada (descida maxima)
]
LIB_FASE = [0, 1, 2, 3, 4, 5, 5, 4, 3, 2, 2, 1, 1, 0, 0, 0]   # posicao da asa por quadro
LIB_RABO = [0, 0, 1, 1, 1, 1, 0, 0, 0, -1, -1, -1, -1, 0, 0, 1]


def libelula(f):
    g = vazio()
    rabo = LIB_RABO[f]
    # silhueta: corpo (linha 5), torax e cabeca mais altos, asas acima
    put(g, 1, 5 + rabo, AZUL_E)                 # ponta do rabo (curva 1 px)
    for x in (2, 3, 4):
        put(g, x, 5, AZUL)
    put(g, 5, 5, AZUL)
    put(g, 5, 4, AZUL)                          # torax
    put(g, 6, 5, AZUL)                          # cabeca (2 px de altura)
    put(g, 6, 4, OLHO)                          # olho
    pos_frente = LIB_FASE[f]
    pos_tras = LIB_FASE[(f - 3) % N]
    asas = [(raiz[0] + dx, raiz[1] + dy, CINZA if i == 0 else CINZA_L)
            for raiz, pos in (((4, 4), pos_tras), ((5, 3), pos_frente))
            for i, (dx, dy) in enumerate(LIB_ASA[pos])]
    for (x, y, cor) in asas:
        if get(g, x, y) is None:
            put(g, x, y, cor)
    contorno(g, CONT)
    put(g, 3, 5, CIANO)                         # anel claro no abdome (luz)
    return g
