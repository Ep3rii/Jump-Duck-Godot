"""Paleta (Endesga 32, em hex sem #) e as cores nomeadas do lote 10 de UI."""
import math

from pixelkit.contorno import CONTORNO_PEDRA

N = 16           # quadros por animacao
TAU = 2 * math.pi

PALETA = [
    "be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633",
    "e43b44", "f77622", "feae34", "fee761", "63c74d", "3e8948", "265c42", "193c3e",
    "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
    "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]
PAL = set(PALETA)
assert len(PAL) == 32, "paleta do lote 10 com %d cores (esperado 32, a Endesga 32)" % len(PAL)

MOLDURA = CONTORNO_PEDRA            # 181425: moldura de UI, logo, fonte grande, botoes de toque
BOLHA_CONT = "124e89"
BRANCO, CINZA_L, CINZA, CINZA_E, NOITE_L, NOITE = (
    "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466", "262b44")
AMAR_L, AMAR, LARANJA = "fee761", "feae34", "f77622"
MARROM_L, MARROM, MARROM_E = "b86f50", "733e39", "3e2731"
VERDE_L, VERDE, VERDE_E, VERDE_N = "63c74d", "3e8948", "265c42", "193c3e"
CIANO, AZUL = "2ce8f5", "0099db"
MAD_CLARA = "e4a672"
