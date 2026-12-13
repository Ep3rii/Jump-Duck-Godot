"""Os 11 icones de 9x9 da tela FASES (10 fases + o cadeado das trancadas), em mapas de letras.
Cada letra e uma cor da Endesga 32 (CORES); "O" e o contorno de 1 px e "." e transparente."""

CORES = {
    "O": "181425",  # contorno
    "r": "a22633", "R": "e43b44",  # telhado e paredes do celeiro, bandeira
    "W": "ffffff", "C": "c0cbdc",  # branco e cinza claro (vento, brilho)
    "Y": "fee761", "y": "feae34", "F": "f77622",  # amarelos e laranja (flor, coroa, chama)
    "g": "63c74d", "G": "3e8948", "d": "265c42",  # verdes (caule, jacare)
    "b": "733e39",  # marrom (taboa, cabo da tocha)
    "B": "0099db",  # agua e ceu
    "L": "c0cbdc", "S": "8b9bb4",  # pedra: topo claro e face
}

ICONES = [
    ("A FAZENDA: celeiro", [
        "...OOO...",
        "..ORRRO..",
        ".ORRRRRO.",
        "OOOOOOOOO",
        "OrrWrWrrO",
        "OrrrWrrrO",
        "OrrWrWrrO",
        "OrrrrrrrO",
        "OOOOOOOOO"]),
    ("O CAMINHO: flor", [
        "...OOO...",
        "..OYYYO..",
        ".OYYFYYO.",
        "..OYyYO..",
        "...OgO...",
        "..OOgOO..",
        ".OggOggO.",
        "..OOgOO..",
        "...OOO..."]),
    ("O BREJO: taboa na agua", [
        "...OOO...",
        "..ObbbO..",
        "..ObbbO..",
        "..OOgOO..",
        "...OgO...",
        "OOOOgOOOO",
        "OBWBgBBBO",
        "OBBBBBWBO",
        "OOOOOOOOO"]),
    ("O JACARE GIGANTE: cabeca", [
        ".OOO.....",
        "OGWGOOOOO",
        "OGGGGGGGO",
        "OGGWGWGWO",
        "OGRRRRRRO",
        "OdWdWdWdO",
        "OdddddddO",
        ".OOOOOOO.",
        "........."]),
    ("O CORREDOR DO REI: tocha", [
        "....O....",
        "...OFO...",
        "..OFYFO..",
        "..OFYFO..",
        "..OOOOO..",
        "...ObO...",
        "...ObO...",
        "...ObO...",
        "...OOO..."]),
    ("A SALA DO TRONO: coroa", [
        ".........",
        ".O..O..O.",
        "OYOOYOOYO",
        "OYYYYYYYO",
        "OYYYRYYYO",
        "OYYYYYYYO",
        "OyyyyyyyO",
        "OOOOOOOOO",
        "........."]),
    ("A ESCADARIA: degraus", [
        "......OOO",
        "......OLO",
        "....OOOSO",
        "....OLLSO",
        "..OOOSSSO",
        "..OLLSSSO",
        "OOOSSSSSO",
        "OLLSSSSSO",
        "OOOOOOOOO"]),
    ("VENTO FORTE: rajadas", [
        "OOOOOOO..",
        "OWWWWWWO.",
        "OOOOOOOO.",
        "..OOOOOOO",
        ".OCCCCCCO",
        "..OOOOOOO",
        "OOOOOO...",
        "OWWWWWO..",
        "OOOOOO..."]),
    ("O POCO ALTO: janela para o ceu", [
        "..OOOOO..",
        ".OSSSSSO.",
        "OSSOOOSSO",
        "OSOBWBOSO",
        "OSOBBBOSO",
        "OSOBBBOSO",
        "OSOBBBOSO",
        "OSSSSSSSO",
        "OOOOOOOOO"]),
    ("O TOPO DA TORRE: torre com bandeira", [
        "....OOOO.",
        "....ORRO.",
        "....OOOO.",
        "OOO.O.OOO",
        "OSOOOOOSO",
        "OSSSSSSSO",
        "OSSSOSSSO",
        "OSSSOSSSO",
        "OOOOOOOOO"]),
    ("trancada: cadeado", [
        "..OOOOO..",
        ".OSOOOSO.",
        ".OSO.OSO.",
        "OOOOOOOOO",
        "OYYYYYYYO",
        "OYYYOYYYO",
        "OYYYOYYYO",
        "OyyyyyyyO",
        "OOOOOOOOO"]),
]
LADO = 9

# Medalha de tempo (ui/medalha.png, 9x9): fita vermelha e o disco dourado com brilho.
MEDALHA = [
    "ORRO.ORRO",
    ".ORRORRO.",
    "..ORRRO..",
    "..OOOOO..",
    ".OYYYYyO.",
    "OYWYYYYyO",
    "OYYYYYyyO",
    ".OyyyyyO.",
    "..OOOOO..",
]
