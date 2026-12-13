"""Medidas e cores do lote 14 (os 3 blocos novos do jacare gigante)."""
from chefes_partes.jacare_cores import (BOCHECHA, BOCHECHA_ESC, CONT_ESTRELA, PINGO, PINGO_LUZ)
from pixelkit.paleta import hexc
from revisao_05_chefes_partes.cores import JH_CABECA

H = JH_CABECA  # x onde comeca a cabeca (o mesmo de jac_pose)
QUADROS_ANTES = 96
BLOCOS_NOVOS = ("dano", "desmaio", "desmaiado")
QUADROS = QUADROS_ANTES + 16 * len(BLOCOS_NOVOS)  # 144 (QUADROS em scripts/chefes/jacare_chefe.gd)
BRANCO, AMARELO, OURO = hexc("ffffff"), hexc("fee761"), hexc("feae34")
CIANO, AZUL, AZUL_ESC = hexc("2ce8f5"), hexc("0099db"), hexc("124e89")
ROSA, ROSA_ESC = BOCHECHA, BOCHECHA_ESC
PRETO = CONT_ESTRELA
EFEITOS = {BRANCO, AMARELO, OURO, CIANO, AZUL, AZUL_ESC, PRETO, PINGO, PINGO_LUZ}
