"""Cores dos inimigos comuns, ja na Endesga 32 (a conversao nao escolhe nada sozinha).

Simples como o pato (poucas cores chapadas, olho de ponto, contorno de 1 px, quase sem sombra)
e um pouco MAIORES que ele. Revisados depois da avaliacao de 20 agentes (25/11/2026): pernas de
verdade e sempre as quatro visiveis na raposa; jacare de outro verde, com quatro pernas, cauda
ondulando e dentes de verdade; aves em pose de voo (pernas recolhidas), duas asas de area
constante, cauda em leque, cabeca achatada com sobrancelha e bico em gancho."""
from pixelkit.paleta import hexc, na_paleta

OLHO = hexc("3a2a20")
OLHO_16 = na_paleta(OLHO)

E_PRETO, E_ESC, E_MARROM, E_COBRE = hexc("181425"), hexc("3e2731"), hexc("733e39"), hexc("b86f50")
E_PELE, E_CREME, E_BRANCO, E_CINZA = hexc("e4a672"), hexc("ead4aa"), hexc("ffffff"), hexc("8b9bb4")
E_LARANJA, E_LARANJA_S, E_VERMELHO = hexc("f77622"), hexc("be4a2f"), hexc("e43b44")
E_AMARELO, E_OURO, E_VINHO = hexc("fee761"), hexc("feae34"), hexc("a22633")

# Aves de rapina: contorno #3e2731 (nunca o quase-preto), bico e pata amarelos com contorno
# laranja (nada de vermelho de ferida).
ESC_AVE = hexc("3e2731")
# gaviaozinho em tons claros (pele/areia/creme): no fundo azul-marinho escuro da torre, com o
# "ambiente" da fase escurecendo tudo, o cobre/marrom de antes virava uma mancha so com o
# contorno; o escuro agora fica so na silhueta de 1 px e o miolo e uma mancha clara continua
G_PELE = hexc("c28569")
G_CORPO, G_ASA, G_ASA_LONGE, G_PEITO = G_PELE, G_PELE, E_COBRE, E_CREME
G_LUZ, G_PONTA = E_PELE, E_CREME  # luz de cima (areia) e ponta clara da cauda
A_CORPO, A_ASA, A_ASA_LONGE, A_BRANCO = E_MARROM, E_COBRE, E_MARROM, E_BRANCO
BICO, BICO_ESC, PATA_ESC, CINZA = E_AMARELO, E_LARANJA, E_LARANJA, hexc("636363")
