"""Folha de grama 16x16 APROVADA bloco a bloco pelo dono (64x144, 1 px = 1 px do jogo), em texto,
pixel a pixel (editavel a mao), com a legenda das letras e as cores novas da terra."""

# O original do GameMaker (spr_tileSetGrama01.png) saiu do projeto, entao os blocos nao sao mais
# gerados a partir dele: a folha aprovada fica aqui e corrige_grama() (correcoes.py) aplica por
# cima so as correcoes da revisao de 26/11/2026 (terra menos saturada, sem fresta lateral,
# contorno de 1 px na cor da terra, florzinhas brancas, pedrinhas cinza, corda da ponte pendurada).
LEGENDA_GRAMA = {
    ".": None,
    "a": "265c42",  # contorno verde-escuro (grama)
    "b": "3e2731",  # contorno da madeira (tronco/ponte)
    "c": "3e8948",  # grama sombra
    "d": "63c74d",  # grama
    "e": "733e39",  # contorno da pedrinha / cabo do cogumelo / riscos do tronco
    "f": "a22633",  # cogumelo sombra
    "g": "b86f50",  # terra escura (antiga) / madeira
    "h": "c0cbdc",  # petala (antiga) / xadrez do bloco 0
    "i": "c28569",  # aneis do tronco
    "j": "d77643",  # terra sombra (antiga) / miolo da flor
    "k": "e43b44",  # cogumelo
    "l": "e8b796",  # pedrinha (antiga) / tronco
    "m": "ead4aa",  # petala ou luz da pedrinha (antigas)
    "n": "feae34",  # terra (antiga, laranja saturado demais)
    "o": "fee761",  # florzinha amarela
    "p": "ffffff",  # branco
}
GRAMA16 = """
hhhhhhhhpppppppp.aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.
hhhhhhhhppppppppacddddddddddddddddddddddddddddddddddddddddddddca
hhhhhhhhppppppppacdddhddddddcmcddddddhddddhddddddcmcddddddhdddca
hhhhhhhhppppppppaccdmjmddddcmjmcddddmjmcdmjmddddcmjmcddddmjmdcca
hhhhhhhhppppppppacdcchdddcddcmcddcdddhcdcchdddcddcmcddcdddhccdca
hhhhhhhhppppppppacddccdcccddccdddcccdccddccdcccddccdddcccdccddca
hhhhhhhhpppppppp.acdcgcccncdccjdcncccgccdcgcccncdccjdcncccgcdca.
hhhhhhhhpppppppp.agcjnjjnnncnnncnnnjjnjgcjnjjnnncnnncnnnjjnjcga.
pppppppphhhhhhhh.ajjnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.
pppppppphhhhhhhh.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.
pppppppphhhhhhhh.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.
pppppppphhhhhhhh.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.
pppppppphhhhhhhh.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.
pppppppphhhhhhhh.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.
pppppppphhhhhhhh.agjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjja.
pppppppphhhhhhhh..aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..
.aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..aaaaaaaaaaaaaaa
acddddddddddddddddddddddddddddddddddddddddddddcaacddddddddddddda
acdddhddddddcmcddddddhddddhddddddcmcddddddhdddcaacdddhddddddcmca
accdmjmddddcmjmcddddmjmcdmjmddddcmjmcddddmjmdccaaccdmjmddddcmjma
acdcchdddcddcmcddcdddhcdcchdddcddcmcddcdddhccdcaacdcchdddcddcmca
acddccdcccddccdddcccdccddccdcccddccdddcccdccddcaacddccdcccddccda
.acdcgcccncdccjdcncccgccdcgcccncdccjdcncccgcdca..acdcgcccjcdcca.
.agcjnjjnnncnnncnnnjjnjgcjnjjnnncnnncnnnjjnjcga..agcjnjjnnjcjga.
.ajjnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..agjnnnnnnnnjga.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..agnnnnnnnnnnga.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..agjnnnnnnnnjga.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja...agjnnnnnnjga..
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja...aggjjjjjjgga..
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja....aaggggggaa...
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja......aaaaaa.....
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.................
.aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.ajjnnnnnnnnnnnnn
acddddddddddddddddddddddddddddddddddddddddddddcadcjnnnnnnnnnnnnn
acdddhddddddcmcddddddhddddhddddddcmcddddddhdddcadcjnnnnnnnnnnnnn
accdmjmddddcmjmcddddmjmcdmjmddddcmjmcddddmjmdccaccgnnnnnnnnnnnnn
acdcchdddcddcmcddcdddhcdcchdddcddcmcddcdddhccdcadcgnnnnnnnnnnnnn
acddccdcccddccdddcccdccddccdcccddccdddcccdccddcadcgnnnnnnnnnnnnn
.acdcgcccncdccjdcncccgccdcgcccncdccjdcncccgcdca.cgnnnnnnnnnnnnnn
.agcjnjjnnncnnncnnnjjnjgcjnjjnnncnnncnnnjjnjcga.gnnnnnnnnnnnnnnn
.agjnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.nnnnnnnnnnnnnnnn
.agnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.nnnnnnnnnnnnnnnn
.agjnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnjga.nnnnnnnnnnnnnnnn
..agjnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnjga..nnnnnnnnnnnnnnnn
..aggjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjgga..nnnnnnnnnnnnnnnn
...aaggggggggggggggggggggggggggggggggggggggaa...nnnnnnnnnnnnnnnn
.....aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.....nnnnnnnnnnnnnnnn
................................................nnnnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnnnn
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaadafaaaaaaaaa
ddddddddddddddddddddddddddddddddddddddddddddddddddddfpkkfddddddd
dddddddddddddddddddddoddddoddddddddddddddemedddddddddkkpfddddddd
dddddddcddddddddddddojocdojodddddddddddcellleddddddddfffdddddddd
dcddddcdccddddcddcdddocdccodddcddcddddcdceeeddcddcdddepeccddddcd
dcccdccddccdcccddcccdccddccdcccddcccdccddccdcccddcccdceddccdcccd
cncccgccdcgcccnccncccgccdcgcccnccncccgccdcgcccnccncccgccdcgcccnc
nnnjjnjgcjnjjnnnnnnjjnjgcjnjjnnnnnnjjnjgcjnjjnnnnnnjjnjgcjnjjnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnngnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnngnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnngnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnngnnnnnnnnnnnnnnnnnnnnnnnnnnnjnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnggnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnngnnnnnnnnnnnnnnnnnnngnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nngllnnnnnnnnnnnnnnnnngnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnggnnnnnnnnnnnnnnnnngnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnjjjjjjjjjjjjjjjjnnnnnnnnnnnnnnnn
nnnnnnnnnnmgnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnngllgnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnggnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnjnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnjnnnnnnnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnjnnnnnnn
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
nnnnnnnnnnnnnjja.aaaaaaaaaaaaaa..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnjcdacddddddddddddca.ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnjcdacdddhddddhdddca.ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnngccaccdmjmddmjmdcca.ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnngcdacdcchddddhccdca.ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnngcdacddccdccdccddca.ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnngc.acdcgccccgcdca..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnnng.agcjnjjjjnjcga..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnnnn.ajjnnnnnnnnnja..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnnnn.ajnnnnnnnnnnja..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnnnn.ajnnnnnnnnnnja..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnnnn.ajnnnnnnnnnnja..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnnnn.ajnnnnnnnnnnja..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnnnn.ajnnnnnnnnnnja..ajnnnnnnnnnnja..ajnnnnnnnnnnja.
nnnnnnnnnnnnnnnn.ajnnnnnnnnnnja..ajnnnnnnnnnnja..agjjjjjjjjjjja.
nnnnnnnnnnnnnnnn.ajnnnnnnnnnnja..ajnnnnnnnnnnja...aaaaaaaaaaaa..
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..aaaaaaaaaaaaaa.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.acddddddddddddca
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.acdddhddddhdddca
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.accdmjmddmjmdcca
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.acdcchddddhccdca
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja.acddccdccdccddca
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..acdcgccccgcdca.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..agcjnjjjjnjcga.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajjnnnnnnnnnja.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnja.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnja.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnja.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnja.
.ajnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnja..ajnnnnnnnnnnja.
.agjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjja..agjjjjjjjjjjja.
..aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa....aaaaaaaaaaaa..
..bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb..bjbbbjbbbjbbbjbb
bbiljjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjjllbbgggbgggbgggbgggb
biiiiggggggggeeggggggggggggggeeggggggggggggiiiibgggbgggbgggbgggb
bleligggggggggggggeeegggggggggggggeeeggggggilelbgggbgggbgggbgggb
biiiiggggeeeeggggggggggggeeeeggggggggggggeeiiiibbbbbbbbbbbbbbbbb
bbileeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeellbb................
..bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb..gggggggggggggggg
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

# cores novas da terra (ja da Endesga 32, a paleta nao mexe nelas)
TERRA16 = "b86f50"         # miolo da terra
TERRA16_SOMBRA = "733e39"  # sombra embaixo da grama, riscos, raiz, faixa do fundo
TERRA16_BORDA = "3e2731"   # contorno de 1 px da terra (a grama continua com 265c42)
PEDRA16 = ("5a6988", "8b9bb4", "c0cbdc", "3a4466")  # contorno, corpo, luz, contorno na grama
