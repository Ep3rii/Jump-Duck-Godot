"""Cores do jacare gigante (so Endesga 32). O contorno do corpo usa CONTORNO_FOLHA: a mesma
EXCECAO CONSCIENTE dos lotes 5 e 14 (o jacare comum usa o mesmo verde-escuro)."""
from pixelkit.contorno import CONTORNO_FOLHA
from pixelkit.paleta import hexc

JV, JV_L, JV_S, JV_ESC = hexc("3e8948"), hexc("63c74d"), hexc("265c42"), hexc(CONTORNO_FOLHA)
BARRIGA, PLACA = hexc("ead4aa"), hexc("e4a672")
DENTE = hexc("ffffff")
# boca aberta: garganta escura (o fundo vermelho chapado "nao fazia sentido", pediu o dono),
# lingua rosa so em cima da mandibula; o contorno do miolo usa o 3e2731 (familia bicho)
GARGANTA, GARGANTA_FUNDA = hexc("3e2731"), hexc("262b44")
LINGUA, LINGUA_ESC = hexc("f6757a"), hexc("b55088")
OLHO, PUPILA = hexc("fee761"), hexc("181425")
ROSA, ROSA_ESC = hexc("f6757a"), hexc("a22633")
ROXO, ROXO_L = hexc("68386c"), hexc("b55088")
AMARELO, OURO, BRANCO = hexc("fee761"), hexc("feae34"), hexc("ffffff")
CIANO, AZUL, AZUL_ESC = hexc("2ce8f5"), hexc("0099db"), hexc("124e89")
PRETO = hexc("181425")
VERDES = (JV, JV_L, JV_S)

PARTES_VERDES = ("corpo", "cabeca", "pata")
