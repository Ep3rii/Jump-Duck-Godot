class_name RoteiroInicial
extends RefCounted
## Roteiro da cutscene inicial (cutscene_inicial.gd): os momentos, as marcas do palco, as falas e
## os sons, em segundos desde o comeco da cena (~38 s, ritmo calmo). Os atores de
## scripts/cutscenes/cutscene_inicial/ leem daqui; mudar um tempo aqui move a cena inteira junto.

const DURATION := 38.0

# --- cenas, em ordem (s)
const T_PARA := 5.0  # o casal chega e para
const T_FLOR := 5.6  # o pato mostra a flor
const T_ENTREGA := 7.6  # a flor vai para a Pata (ate 8,4)
const T_SOMBRA := 11.0  # a sombra cruza o chao (ate 12,6)
const T_MERGULHO := 14.0  # o gaviao mergulha (ate T_AGARRA)
const T_AGARRA := 15.4  # agarra a Pata (a flor cai)
const T_SOBE := 16.0  # sobe ate pairar (ate T_PAIRA)
const T_PAIRA := 17.0  # paira e provoca (ate T_VOA)
const T_VOA := 23.0  # voa para a torre (ate 25,4)
const T_PEGA_FLOR := 28.8  # o pato volta e pega a flor (ate 30,0)
const T_CORAGEM := 32.2
const T_PARTE := 35.4

# --- marcas do palco (px do mundo = px da tela: a camera fica parada em 0,0)
const FLOOR_Y := 176.0  # topo do chao
const DUCK_START := -20.0
const DUCK_STOP := 162.0  # para entre o celeiro e a cerca (nao some na porta do celeiro)
const PATA_GAP := 20.0  # a Pata anda ao lado, um pouco a frente
const LEGENDA_Y := 40.0  # meio da caixa das falas (centrada na largura da tela)

const COR_REI := Color("#feae34")  # falas do Rei Gaviao em amarelo

## [segundo, som]
const SONS := [
	[T_ENTREGA + 0.8, "life"],  # a Pata recebe a flor
	[T_SOMBRA, "wind"],
	[T_MERGULHO, "rei_grito"],
	[T_AGARRA, "swoop"],
	[T_PAIRA + 0.4, "rei_grito"],
	[T_PEGA_FLOR + 1.4, "flower"],
	[T_CORAGEM, "checkpoint"],
]


static func falas() -> Array[FalaCutscene]:
	var narrador := TextoCaixa.COR_TEXTO
	var lista: Array[FalaCutscene] = [
		FalaCutscene.new(0.6, 4.8, "UMA MANHÃ TRANQUILA NA FAZENDA...", narrador),
		FalaCutscene.new(5.8, 10.6, "O PATO TROUXE UMA FLOR PARA A PATA.", narrador),
		FalaCutscene.new(11.2, 13.8, "DE REPENTE, UMA SOMBRA CRUZOU O CÉU!", narrador),
		FalaCutscene.new(17.4, 20.0, "REI GAVIÃO: ESSA PATA AGORA É MINHA!", COR_REI),
		FalaCutscene.new(20.2, 22.8, "QUER ELA DE VOLTA? VENHA ATÉ A MINHA TORRE!", COR_REI),
		FalaCutscene.new(25.4, 28.6, "O REI GAVIÃO LEVOU A PATA PARA A TORRE!", narrador),
		FalaCutscene.new(29.0, 32.0, "O PATO GUARDOU A FLOR PARA ENTREGAR A ELA.", narrador),
		FalaCutscene.new(32.4, 35.2, "ENTÃO REUNIU TODA A SUA CORAGEM...", narrador),
		FalaCutscene.new(35.6, 38.0, "...E PARTIU PARA SALVAR A PATA!", narrador),
	]
	return lista
