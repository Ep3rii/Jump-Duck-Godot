"""Folha do tileset de pedra 16x16 que esta no jogo (64x144, 1 px = 1 px do jogo), em texto, com
a legenda das letras (cores da Endesga 32)."""

# A folha que esta no jogo fica aqui em texto, pixel a pixel (editavel a mao); o --salvar grava
# ESTA folha, com as correcoes da revisao de 26/11/2026 aplicadas por corrige_pedra()
# (correcoes.py): sem pixel claro solto no canto de cada bloco (a grade de pontinhos) e
# rachaduras em zigue-zague continuo.
LEGENDA_PEDRA = {
    ".": None,
    "a": "181425",  # contorno de fora do bloco
    "b": "265c42",  # musgo sombra
    "c": "3a4466",  # rejunte / rachadura / buraco
    "d": "3e8948",  # musgo
    "e": "5a6988",  # sombra da pedra (baixo/direita)
    "f": "8b9bb4",  # corpo da pedra
    "h": "c0cbdc",  # fio de luz (cima/esquerda)
}
# Na folha em texto abaixo, "e" e "f" ainda sao so "pedra" (tijolo / laje); corrige_pedra() troca
# isso pelo volume final (h luz, f corpo, e sombra). A parede de FUNDO da torre usa #262b44 e
# #3a4466, entao o chao jogavel fica claro (#8b9bb4) para se separar dela e do contorno do pato.
PEDRA16 = """
feeeeeceeeeeeeecfeeeeeceeeeeeeecfeeeeeceeeeeeeecfeeeeeceeeeeeeec
eeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeec
eeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeec
eeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeec
eeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeec
cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
affffffcfffffffcfffffffcfffffffcfffffffcffffffeaaffffffcffffffea
affffffcfffffffcfffffffcfffffffcfffffffcffffffeaaffffffcffffffea
affffffcfffffffcfffffffcfffffffcfffffffcffffffeaaffffffcffffffea
accccccccccccccccccccccccccccccccccccccccccccceaacccccccccccccea
accccccccccccccccccccccccccccccccccccccccccccceaacccccccccccccea
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaaeeeceeeeeeeceea
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaaeeeceeeeeeeceea
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaaeeeceeeeeeeceea
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaaeeeceeeeeeeceea
accccccccccccccccccccccccccccccccccccccccccccceaacccccccccccccea
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaaeeeeeeeeeceeeea
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaaeeeeeeeeeceeeea
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaaeeeeeeeeeceeeea
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaacccccccccccccca
accccccccccccccccccccccccccccccccccccccccccccceaaaaaaaaaaaaaaaaa
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaeeeeeceeeeeeeec
affffffcfffffffcfffffffcfffffffcfffffffcffffffeaeeeeeeceeeeeeeec
affffffcfffffffcfffffffcfffffffcfffffffcffffffeaeeeeeeceeeeeeeec
affffffcfffffffcfffffffcfffffffcfffffffcffffffeaeeeeeeceeeeeeeec
accccccccccccccccccccccccccccccccccccccccccccceaeeeeeeceeeeeeeec
accccccccccccccccccccccccccccccccccccccccccccceacccccccccccccccc
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
accccccccccccccccccccccccccccccccccccccccccccceacccccccccccccccc
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
accccccccccccccccccccccccccccccccccccccccccccccaeeeeeeeeeeceeeec
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaacccccccccccccccc
aeeeeeceeeeeeeecfeeeeeceeeeeeeecfeeeeeceeeeeeeeafeeeeeceeeeeeeec
aeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeaeeeeeeceeeeeeeec
aeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeaeeeeeeceeeeeeeec
aeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeaeeeeeeceeeeeeeec
aeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeaeeeeeeceeeeeeeec
accccccccccccccccccccccccccccccccccccccccccccceacccccccccccccccc
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
accccccccccccccccccccccccccccccccccccccccccccceacccccccccccccccc
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
accccccccccccccccccccccccccccccccccccccccccccceacccccccccccccccc
aaaaaaaaaaaaaaaaaaabbfaaaabaaaaaaaaaaaaaaaaaaaaaaaaaaafaaaaaaaaa
fffffffcfffffffcffdddffcffddfffcfffffffafffffffcfffffffcfffffffc
fffffffcfffffffcffdddffcffddfffcfffffffefffffffcfffffffcfffffffc
fffffffcfffffffcfffdfffcfffffffcfffffffafffffffcfffffffcfffffffc
cccccccccccccccccccccccccccccccccccccccacccccccccccccccccccccccc
ccccccccccccccccccccccccccccccccccccccaccccccccccccccccccccccccc
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeecfeeeeeeceeeeeeeceeeeeeeceee
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
feeeeefeeeeeeeeceeeeeeeeeeeeeeecfeeeeeceeeeeeeecaaaaaaaaaaaaaaaa
eeeeeeaeeeeeeeeceeeeeeeeeeeeeeeceeeeeeceeeeeeeecaccccccccccccccc
eeeeeeceeeeeeeeceeeeeeeeeeeeeeeceeeeeeceeeeeeeecaccccccccccccccc
eeeeeefeeeeeeeeceeeeeeeeeeeeeeeceeeeeeceeeeeeeecaccccccccccccccc
eeeeeeaeeeeeeeeceeeeeeeeeeeeeeeceedddeceeeeeeeecaccccccccccccccc
cccccccacfcccccceeeeeeeeeeeeeeeecdddddccccccccccaccccccccccccccc
eeeeceeaeeeeceeeeeeeeeeeeeeeeeeeeedddbeeeeeeceeeaccccccccccccccc
eeeeceeeeeeeceeeeeeeeeeeeeeeeeeeeeedbeeeeeeeceeeecccccccccccccce
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
eeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceee
cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
eeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeec
cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc
feeeeeceeeeeeeeeaaaaaaaaaaaaaaaaaeeeeeceeeeeeeeaaeeeeeceeeeeeeea
eeeeeeceeeeeeeecaffffffcffffffeaaeeeeeceeeeeeeeaaeeeeeceeeeeeeea
eeeeeeceeeeeeeecaffffffcffffffeaaeeeeeceeeeeeeeaaeeeeeceeeeeeeea
eeeeeeceeeeeeeecaffffffcffffffeaaeeeeeceeeeeeeeaaeeeeeceeeeeeeea
eeeeeeceeeeeeeecaccccccccccccceaaeeeeeceeeeeeeeaaeeeeeceeeeeeeea
ccccccccccccccccaccccccccccccceaaccccccccccccceaacccccccccccccea
eeeeceeeeeeeceeeaeeeceeeeeeeceeaaeeeceeeeeeeceeaaeeeceeeeeeeceea
eeeeceeeeeeeceeeaeeeceeeeeeeceeaaeeeceeeeeeeceeaaeeeceeeeeeeceea
eeeeceeeeeeeceeeaeeeceeeeeeeceeaaeeeceeeeeeeceeaaeeeceeeeeeeceea
eeeeceeeeeeeceeeaeeeceeeeeeeceeaaeeeceeeeeeeceeaaeeeceeeeeeeceea
ccccccccccccccccaccccccccccccceaaccccccccccccceaacccccccccccccea
eeeeeeeeeeceeeecaeeeeeeeeeceeeeaaeeeeeeeeeceeeeaaeeeeeeeeeceeeea
eeeeeeeeeeceeeecaeeeeeeeeeceeeeaaeeeeeeeeeceeeeaaeeeeeeeeeceeeea
eeeeeeeeeeceeeecaeeeeeeeeeceeeeaaeeeeeeeeeceeeeaaeeeeeeeeeceeeea
eeeeeeeeeeceeeecaeeeeeeeeeceeeeaaeeeeeeeeeceeeeaacccccccccccccca
ccccccccccccccccaccccccccccccceaaccccccccccccceaaaaaaaaaaaaaaaaa
aeeeeeceeeeeeeecfeeeeeceeeeeeeecfeeeeeceeeeeeeeafeeeeeceeeeeeeec
aeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeaeeeeeeceeeeeeeec
aeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeaeeeeeeceeeeeeeec
aeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeaeeeeeeceeeeeeeec
aeeeeeceeeeeeeeceeeeeeceeeeeeeeceeeeeeceeeeeeeeaeeeeeeceeeeeeeec
accccccccccccccccccccccccccccccccccccccccccccceacccccccccccccccc
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
aeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeeeeeeceeaeeeeceeeeeeeceee
accccccccccccccccccccccccccccccccccccccccccccceacccccccccccccccc
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
aeeeeeeeeeceeeeceeeeeeeeeeceeeeceeeeeeeeeeceeeeaeeeeeeeeeeceeeec
accccccccccccccccccccccccccccccccccccccccccccccaeeeeeeeeeeceeeec
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaacccccccccccccccc
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
aeeeeeefeeeeeeeeeeeeeeefeeeeeeeeeeeeeeefeeeeeeeaeeeeeeefeeeeeeee
aeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeaeeeeeeeeeeeeeeee
aeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeaeeeeeeeeeeeeeeee
aeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeaeeeeeeeeeeeeeeee
aeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeaeeeeeeeeeeeeeeee
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
................................................................
................................................................
................................................................
................................................................
................................................................
................................................................
................................................................
................................................................
................................................................
""".split()
