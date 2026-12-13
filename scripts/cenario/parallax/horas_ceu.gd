extends RefCounted
## Cores de cada hora do dia ('hora' do parallax.gd): ceu, tom das camadas e luz ambiente da fase
## (luz.gd multiplica a cena por ela). O sol fica sempre a esquerda, de onde vem a luz dos desenhos.

## Por hora: 5 faixas do ceu (de cima para baixo), tom das camadas, tom das nuvens, astro
## (sol/lua), posicao dele na tela (fracao), tom dele e luz ambiente da fase.
## As faixas do ceu usam so cores da ENDESGA 32 (a paleta da arte); como ela tem poucos
## azuis, faixas vizinhas podem repetir a cor. A faixa de baixo nunca e a cor das montanhas.
const HORAS: Array[Dictionary] = [
	{"ceu": [0x0099db, 0x0099db, 0x2ce8f5, 0xc0cbdc, 0xffffff], "tinta": Color(1, 1, 1),
		"nuvem": Color(1, 1, 1), "astro": "sol", "pos": Vector2(0.3, 0.37),
		"astro_tinta": Color(1, 1, 1), "ambiente": Color(1, 1, 1)},
	{"ceu": [0x0099db, 0x0099db, 0x0099db, 0x2ce8f5, 0xc0cbdc], "tinta": Color(1, 1, 1),
		"nuvem": Color(1, 1, 1), "astro": "sol", "pos": Vector2(0.23, 0.3),
		"astro_tinta": Color(1, 1, 1), "ambiente": Color(1, 1, 1)},
	{"ceu": [0x0099db, 0x0099db, 0xc0cbdc, 0xead4aa, 0xe8b796], "tinta": Color(1.0, 0.97, 0.9),
		"nuvem": Color(1.0, 0.97, 0.9), "astro": "sol", "pos": Vector2(0.3, 0.36),
		"astro_tinta": Color(1.0, 0.92, 0.72), "ambiente": Color(1, 1, 1)},
	{"ceu": [0x3a4466, 0x68386c, 0xb55088, 0xf77622, 0xfeae34], "tinta": Color(0.95, 0.7, 0.74),
		"nuvem": Color(1.0, 0.74, 0.68), "astro": "sol", "pos": Vector2(0.2, 0.6),
		"astro_tinta": Color(1.0, 0.66, 0.4), "ambiente": Color(1.0, 0.9, 0.82),
		"sobre_morros": false},
	{"ceu": [0x181425, 0x181425, 0x262b44, 0x262b44, 0x3a4466], "tinta": Color(0.42, 0.5, 0.8),
		"nuvem": Color(0.5, 0.56, 0.86), "astro": "lua", "pos": Vector2(0.24, 0.2),
		"astro_tinta": Color(1, 1, 1), "ambiente": Color(0.66, 0.72, 0.96)},
	# Brejo: entardecer enevoado, camadas puxadas para o verde, sol baixo atras do brejo; a faixa
	# de baixo (a que aparece nos vaos da margem) e o verde do vapor do pantano
	{"ceu": [0x262b44, 0x3a4466, 0x5a6988, 0x8b9bb4, 0x3e8948], "tinta": Color(0.78, 0.9, 0.8),
		"nuvem": Color(0.8, 0.88, 0.84), "astro": "sol", "pos": Vector2(0.2, 0.62),
		"astro_tinta": Color(1.0, 0.72, 0.5), "ambiente": Color(0.86, 0.95, 0.88),
		"sobre_morros": false},
	# Tarde sombria (topo da torre, luta final; pedido 2026-12-13): o sol da tarde ja baixo,
	# abafado por um ceu de chumbo; tudo puxado para o cinza-arroxeado
	{"ceu": [0x262b44, 0x3a4466, 0x5a6988, 0xc28569, 0xd77643], "tinta": Color(0.74, 0.68, 0.78),
		"nuvem": Color(0.56, 0.56, 0.68), "astro": "sol", "pos": Vector2(0.22, 0.56),
		"astro_tinta": Color(1.0, 0.7, 0.45), "ambiente": Color(0.84, 0.76, 0.8),
		"sobre_morros": false},
]
## Hora da noite: a unica com lua, estrelas e passaros mais escuros.
const HORA_NOITE := 4
## Onde cada faixa do ceu comeca (fracao da altura da tela).
const FAIXAS: Array[float] = [0.0, 0.24, 0.44, 0.6, 0.74]
## Por dentro da torre a luz vem da parede escura, nao do ceu: uma luz ambiente propria por hora.
const AMBIENTE_TORRE: Array[Color] = [Color(0.72, 0.72, 0.86), Color(0.72, 0.72, 0.86),
	Color(0.7, 0.68, 0.82), Color(0.66, 0.62, 0.8), Color(0.6, 0.62, 0.85), Color(0.64, 0.7, 0.74), Color(0.66, 0.6, 0.72)]
## Cor da luz que entra pelas janelas da torre, por hora.
const LUZ_JANELA: Array[Color] = [Color(0.9, 0.95, 1.0), Color(0.9, 0.95, 1.0),
	Color(1.0, 0.92, 0.8), Color(1.0, 0.78, 0.7), Color(0.7, 0.8, 1.0), Color(0.86, 0.95, 0.86),
	Color(1.0, 0.74, 0.6)]


## Luz ambiente da hora: a do ceu (cenario 0) ou a da parede da torre (cenario 1).
static func luz_da_hora(cenario: int, hora: int) -> Color:
	if cenario == 1:
		return AMBIENTE_TORRE[hora]
	return HORAS[hora]["ambiente"]
