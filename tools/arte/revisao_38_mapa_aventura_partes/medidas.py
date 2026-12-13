"""Medidas do mapa da aventura (tela de 320x180 do menu) e as cores usadas, todas da Endesga 32."""
from pixelkit.paleta import hexc

LARGURA_MAPA = 320
ALTURA_MAPA = 180
LADO_MARCO = 16
# Reservas da tela pedidas pelo dono: o jogo desenha o logo (128x32) no canto de cima a
# esquerda e a legenda/botoes na faixa de baixo; o desenho do mapa nao entra nelas.
AREA_LOGO = (8, 6, 136, 38)          # x0, y0, x1, y1 (exclusivos)
TOPO_FAIXA_BAIXO = 150
CHAO_Y = 147                         # ultima linha do chao desenhado (a faixa fica livre)

# Centro de cada ponto de fase, na ordem de scripts/nucleo/game/lista_fases.gd: fazenda,
# caminho, brejo, jacare, e os andares da torre de baixo para cima (o topo e o terraco).
PONTOS_FASES: list[tuple[int, int]] = [
    (40, 132), (94, 136), (148, 128), (204, 118),
    (262, 135), (280, 114), (262, 93), (280, 72), (262, 51), (270, 30),
]

# Torre do Rei Gaviao (lado direito do mapa)
TORRE_X0, TORRE_X1 = 248, 292
TORRE_TOPO_AMEIAS = 22
TORRE_PISO_TERRACO = 38
ALTURA_ANDAR = 21                    # cinco andares de 21 px abaixo do terraco

COR = {nome: hexc(h) for nome, h in {
    "papel": "ead4aa", "papel_mancha": "e4a672", "papel_borda": "c28569", "papel_queimado": "b86f50",
    "tinta": "3e2731", "tinta_clara": "733e39", "moldura": "181425",
    "grama": "63c74d", "grama_escura": "3e8948", "mato": "265c42", "mato_fundo": "193c3e",
    "terra": "c28569", "terra_escura": "b86f50", "trigo": "feae34", "trigo_sombra": "d77643",
    "agua": "124e89", "agua_brilho": "0099db", "espuma": "2ce8f5",
    "pedra_clara": "c0cbdc", "pedra": "8b9bb4", "pedra_media": "5a6988", "pedra_escura": "3a4466",
    "pedra_funda": "262b44", "branco": "ffffff",
    "vermelho": "be4a2f", "vermelho_escuro": "a22633", "vermelho_vivo": "e43b44",
    "amarelo": "fee761", "laranja": "f77622", "ouro": "feae34", "rosa": "f6757a",
    "rosa_claro": "e8b796", "roxo": "b55088", "marrom": "733e39",
}.items()}
