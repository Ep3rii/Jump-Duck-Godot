"""Pecas desenhadas a mao: asas e caudas do pato.

Asas: linhas relativas a (bx, T), T = linha do contorno de cima do corpo (6 no pato parado).
'B' pena (entra na silhueta e ganha contorno), 'G' dobra/sombra da pena, 'A' contorno forcado,
'_' apaga (volta a ser vazio antes do contorno). Algumas animacoes acrescentam asas proprias em
tempo de execucao (empurrando, oferece_flor, entrega): o dicionario e um so, compartilhado."""
ASAS = {
    None: {},
    # dobrada sobre o corpo (so a dobra das penas aparece, como no pato aprovado)
    "f0": {2: (5, "GGG"), 3: (3, "GG")},
    "f1": {2: (5, "GGG"), 3: (2, "GGG")},
    "f2": {2: (4, "GGGG"), 3: (2, "GG")},
    "f3": {1: (6, "GG"), 2: (4, "GG"), 3: (2, "GG")},
    "f4": {2: (5, "GG"), 3: (3, "GGG")},
    # meio erguida (ponta 1-2 px acima das costas)
    "meia": {-1: (4, "BB"), 0: (3, "BBBG"), 1: (2, "GGGGG")},
    "meia2": {-2: (3, "B"), -1: (3, "BBB"), 0: (3, "BBBG"), 1: (2, "GGGGG")},
    # erguida (ponta 3 px acima das costas), como no quadro de queda aprovado
    "alta": {-2: (4, "B"), -1: (4, "BB"), 0: (4, "BBG"), 1: (3, "GGGGG")},
    "alta2": {-3: (4, "B"), -2: (4, "B"), -1: (4, "BB"), 0: (4, "BBG"), 1: (3, "GGGG"), 2: (7, "G")},
    "alta3": {-4: (3, "B"), -3: (3, "BB"), -2: (4, "BB"), -1: (4, "BG"), 0: (4, "BBG"),
              1: (3, "GGGG"), 2: (7, "G")},
    # para tras, quase na horizontal, por cima da cauda
    "tras": {-1: (1, "BBBB"), 0: (1, "BBBBBB"), 1: (2, "GGGGG")},
    "tras2": {-2: (1, "BB"), -1: (1, "BBBB"), 0: (1, "BBBBBB"), 1: (3, "GGGG")},
    # para baixo (fim da batida): a ponta passa da barriga
    "baixa": {2: (3, "GGGGG"), 6: (3, "BBB"), 7: (4, "B")},
    "baixa2": {2: (4, "GGGG"), 3: (3, "G"), 6: (2, "BBBB"), 7: (2, "BB")},
    # para a frente (empurrar, oferecer, entregar)
    "frente": {2: (6, "GGGGGBB"), 3: (8, "GGGBB"), 4: (11, "B")},
    "frente2": {2: (6, "GGGGGBBB"), 3: (8, "GGGBBB")},
    "frente_baixa": {3: (6, "GGGGG"), 4: (8, "GGGBB"), 5: (10, "BBB")},
    # erguida na vertical atras da cabeca, ponta na linha 0 (segurando a caixa)
    "cima": {-6: (5, "B"), -5: (5, "BB"), -4: (5, "BB"), -3: (5, "BB"), -2: (5, "BB"), -1: (5, "BB"),
             0: (4, "BBB"), 1: (7, "G"), 2: (7, "G")},
    "cima2": {-6: (6, "B"), -5: (5, "BB"), -4: (5, "BB"), -3: (5, "BB"), -2: (5, "BB"),
              -1: (5, "BB"), 0: (4, "BBB"), 1: (7, "G"), 2: (6, "G")},
    # estufada para o alto e para tras (coragem, comemora)
    "viva": {-4: (2, "B"), -3: (2, "BB"), -2: (3, "BB"), -1: (3, "BBG"), 0: (3, "BBBG"),
             1: (2, "GGGGG")},
}

# fim da batida com o corpo encolhido: a asa desce colada ao corpo, sem passar da barriga
# (a base do corpo continua fechada por um contorno reto)
ASAS["baixa_c"] = {2: (3, "GGGGG"), 3: (4, "GGGG"), 4: (5, "GGG")}
ASAS["baixa_c2"] = {2: (4, "GGGG"), 3: (3, "GGGGG"), 4: (3, "GG")}

# a asa erguida tremendo: a beirada de tras alarga 1 px (a asa fica encostada na cabeca,
# sem abrir um vao de contorno duplo entre as duas)
ASAS["cima_e"] = {-6: (4, "BB"), -5: (4, "BBB"), -4: (4, "BBB"), -3: (4, "BBB"), -2: (4, "BBB"),
                  -1: (4, "BBB"), 0: (3, "BBBB"), 1: (7, "G"), 2: (7, "G")}
ASAS["cima_e2"] = {-6: (4, "B"), -5: (4, "BBB"), -4: (4, "BBB"), -3: (4, "BBB"), -2: (4, "BBB"),
                   -1: (4, "BBB"), 0: (3, "BBBB"), 1: (6, "G"), 2: (6, "G")}


# Caudas: relativas a (bx, T)
CAUDAS = {
    "b": {},                                     # recolhida (canto redondo)
    "n": {"A": [(0, 0)]},                        # normal (ponta do canto, como no aprovado)
    "c": {"B": [(1, 0)], "A": [(0, 0)]},         # erguida 1 px
    "cc": {"B": [(1, 0), (1, -1), (2, 0)], "A": [(0, -1)]},  # bem erguida (ponta 2 px)
}
