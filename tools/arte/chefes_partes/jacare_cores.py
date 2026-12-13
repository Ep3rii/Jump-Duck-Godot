"""Paleta e medidas do jacare gigante (Fase 3). Cores ja na Endesga 32 (a conversao nao escolhe
nada sozinha). O chefe e desenhado direto em 32 px de altura (1 px = 1 px do jogo) e so ampliado
2x para a grade de 64: o reduz2 ve blocos 2x2 de uma cor so e apenas amostra, entao olho, dentes,
narina e estrelas saem exatamente como desenhados."""
from pixelkit.paleta import hexc

VERDE, VERDE_L, VERDE_S, VERDE_ESC = hexc("3e8948"), hexc("63c74d"), hexc("265c42"), hexc("193c3e")
BARRIGA, ESCAMA = hexc("ead4aa"), hexc("265c42")
DENTE, BOCA, BOCA_ESC = hexc("ffffff"), hexc("e43b44"), hexc("a22633")
BOCHECHA, BOCHECHA_ESC = hexc("f6757a"), hexc("a22633")
ESTRELA, OLHO, PUPILA = hexc("fee761"), hexc("fee761"), hexc("181425")
CURATIVO, CURATIVO_ESC, CURATIVO_CONT = hexc("e4a672"), hexc("b86f50"), hexc("3e2731")
CONT_ESTRELA = hexc("181425")
PINGO, PINGO_LUZ = hexc("2ce8f5"), hexc("ffffff")
SUOR_CONT = hexc("124e89")
OLHO_ROXO, OLHO_ROXO_L = hexc("68386c"), hexc("b55088")
JG_BARRIGA = 28  # linha da barriga no quadro de 32 (PIVO.y em scripts/chefes/jacare_chefe.gd)
JG_W = 72  # largura do quadro do jacare gigante em px do jogo (grade de 144; PIVO.x = JG_W / 2)
JG_H = 32  # altura de cada linha (estagio de dano) da tira, em px do jogo
JG_ESTAGIOS = 5  # linhas da tira: 0 = inteiro, 1..4 = golpes levados (dano acumulado, sem barra)
JG_CABECA = 19  # comprimento da cabeca em px (a cabeca comeca em JG_W - JG_CABECA)
