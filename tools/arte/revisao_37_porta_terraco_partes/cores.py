"""Cores da porta do terraco: as da pedra, da madeira e do ferro vem do portao antigo
(revisao_30_portao_partes.cores); aqui entram o ceu do por do sol (hora 4 das fases da torre) e a
luz que vaza pelas frestas. So Endesga 32 (c() recusa cor fora da paleta)."""
from revisao_30_portao_partes.cores import LINHA_MAD, MAD_SOMBRA, c

# ceu do poente, de cima para baixo
CEU_ALTO, CEU_ROSA, CEU_SALMAO = c("68386c"), c("b55088"), c("f6757a")
CEU_LARANJA, CEU_OURO, CEU_CLARO = c("f77622"), c("feae34"), c("fee761")
NUVEM, NUVEM_LUZ = c("e8b796"), c("ead4aa")

# luz do ceu entrando pelas frestas das tabuas e por baixo da porta
FRESTA, FRESTA_FORTE = CEU_OURO, CEU_CLARO
HALO = c("d77643")                     # madeira encostada na fresta, tingida pela luz

# folha girando: a luz some das frestas e do postigo (a porta aberta nao tem mais o ceu atras)
APAGA_LUZ = {FRESTA: LINHA_MAD, FRESTA_FORTE: LINHA_MAD, HALO: MAD_SOMBRA,
             CEU_SALMAO: LINHA_MAD, CEU_LARANJA: LINHA_MAD}
