"""Cores das pecas da torre do Rei (todas da Endesga 32) e as trocas de um passo de tom."""
PALETA = [
    "be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633",
    "e43b44", "f77622", "feae34", "fee761", "63c74d", "3e8948", "265c42", "193c3e",
    "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
    "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]


def c(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = set(c(h) for h in PALETA)
assert len(PAL) == 32

ESC = c("181425")                                   # contorno da pedra e da madeira / o escuro
PEDRA = (c("8b9bb4"), c("5a6988"), c("3a4466"))     # luz, meio, sombra (como a coluna/tileset)
REJ = c("262b44")                                   # rejunte entre blocos
MADEIRA = (c("b86f50"), c("733e39"), c("3e2731"))   # madeira escura da porta
OURO = (c("fee761"), c("feae34"), c("f77622"))
OURO_C = c("733e39")                                # contorno do ouro
BRANCO = c("ffffff")
VERM = (c("f6757a"), c("e43b44"), c("a22633"))      # pano / almofada (como a bandeira)
VERM_C = c("3e2731")
RUBI = [c("a22633"), c("e43b44"), c("ff0044"), c("f6757a")]   # do escuro ao brilho

# escurecer um passo (folha da porta virando para dentro, longe da luz)
ESCURECE = {
    c("ffffff"): c("fee761"), c("fee761"): c("feae34"), c("feae34"): c("f77622"),
    c("f77622"): c("be4a2f"), c("be4a2f"): c("733e39"),
    c("b86f50"): c("733e39"), c("733e39"): c("3e2731"), c("3e2731"): c("181425"),
    c("181425"): c("181425"),
    c("f6757a"): c("e43b44"), c("e43b44"): c("a22633"), c("a22633"): c("3e2731"),
    c("ff0044"): c("e43b44"),
}
# clarear um passo (brilho correndo no ouro)
CLAREIA = {c("fee761"): BRANCO, c("feae34"): c("fee761"), c("f77622"): c("feae34"),
           BRANCO: BRANCO}
