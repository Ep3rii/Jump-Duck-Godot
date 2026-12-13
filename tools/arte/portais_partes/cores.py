"""Cores dos portais (todas da Endesga 32, em hex) e a conversao para RGBA."""
PALETA = [
    "be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633",
    "e43b44", "f77622", "feae34", "fee761", "63c74d", "3e8948", "265c42", "193c3e",
    "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
    "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]
PAL = set(PALETA)
assert len(PAL) == 32

PRETO = "181425"                                    # o mais escuro (fundo das aberturas)
NOITE, NOITE_L = "262b44", "3a4466"
PEDRA = ("c0cbdc", "8b9bb4", "5a6988")              # pedra clara (tileset_pedra)
REJUNTE = "3a4466"
PEDRA_ESC = ("8b9bb4", "5a6988", "3a4466")          # pedra na sombra / gasta
CONT = "3e2731"                                     # contorno da madeira / tinta escura
MAD = ("c28569", "b86f50", "733e39")                # a mesma madeira da cerca
MAD_CLARA = ("e4a672", "c28569", "b86f50")
FOLHA_CONT = "193c3e"
VERDE = ("63c74d", "3e8948", "265c42")
VERDE_ESC = ("3e8948", "265c42", "193c3e")
TERRA = ("c28569", "b86f50", "733e39")
AGUA = ("2ce8f5", "0099db", "124e89")
VERM = ("f6757a", "e43b44", "a22633")
OURO = ("fee761", "feae34", "f77622")
FERRO = ("5a6988", "3a4466", "262b44")
MORTO = ("8b9bb4", "5a6988", "3a4466")              # madeira morta acinzentada do pantano


def rgba(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
