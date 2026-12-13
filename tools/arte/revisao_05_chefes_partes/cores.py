"""Cores e medidas do lote 5. Contorno externo 3e2731 (o mesmo das aves menores); 181425 so no
miolo. EXCECAO CONSCIENTE: o jacare gigante fica com contorno 193c3e (JV_ESC), igual ao jacare
comum (jacare.png, lote 2), e nao 3e2731 como os outros chefes. Se um dia mudar, mudar os dois
jacares juntos, nunca so o chefe."""
from chefes_partes.jacare_cores import JG_BARRIGA, JG_CABECA, JG_H, JG_W, VERDE, VERDE_ESC, VERDE_L
from pixelkit.contorno import CONTORNO, CONTORNO_FOLHA, CONTORNO_PEDRA
from pixelkit.paleta import hexc

C_BICHO = hexc(CONTORNO)
C_FOLHA = hexc(CONTORNO_FOLHA)
C_PEDRA = hexc(CONTORNO_PEDRA)
BRANCO, AMARELO, OURO, LARANJA = hexc("ffffff"), hexc("fee761"), hexc("feae34"), hexc("f77622")
CIANO, AZUL_ESC = hexc("2ce8f5"), hexc("124e89")
POEIRA, POEIRA_L = hexc("8b9bb4"), hexc("c0cbdc")
VERM, VERM_L, VERM_S = hexc("e43b44"), hexc("f6757a"), hexc("a22633")

# jacare gigante (72x32): os nomes curtos das medidas e do verde de chefes_partes
JW, JH, JB = JG_W, JG_H, JG_BARRIGA
JV, JV_L, JV_ESC = VERDE, VERDE_L, VERDE_ESC
JH_CABECA = JW - JG_CABECA  # x onde comeca a cabeca
