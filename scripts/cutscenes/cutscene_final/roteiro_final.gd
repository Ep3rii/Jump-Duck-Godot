class_name RoteiroFinal
extends RefCounted
## Roteiro da cutscene final (cutscene.gd): os momentos, as marcas do palco, as falas e os sons,
## em segundos desde o comeco da cena. Os atores de scripts/cutscenes/cutscene_final/ leem daqui.

const DURATION := 22.0

# --- cenas, em ordem (s)
const T_PATO_CORRE := 0.5  # o pato entra correndo (ate T_PATO_PARA); o buque aparece
const T_PATO_PARA := 4.0
const T_PATA_PULA := 4.2  # a Pata ve o pato e da um pulo de alegria (ate T_PATA_PULA_FIM)
const T_PATA_PULA_FIM := 4.8
const T_CORACAOZINHO := 4.5  # coracaozinho sobre ela (ate T_CORACAOZINHO_FIM)
const T_CORACAOZINHO_FIM := 6.5
const T_PATA_ANDA := 5.0  # ela anda ate ele (ate T_PATA_CHEGA); o sol comeca a se por
const T_PATA_CHEGA := 7.0  # encontro: coracao grande crescendo (ate T_OLHAM_O_SOL)
## O pato estende o buque (pose 'give', se a tira existir e ele trouxer flores): x = comeco,
## y = fim; a tira inteira toca nessa janela.
const T_GIVE := Vector2(6.4, 7.4)
const T_ENTREGA := 7.4  # o buque passa para a Pata (ate T_ENTREGA_FIM) e ela o abraca
const T_ENTREGA_FIM := 8.2
const T_OLHAM_O_SOL := 9.0  # os dois se viram para o sol; o coracao grande passa a bater
const T_FELIZ_FIM := 9.5
const T_CASAL := 12.0  # casal de bico encostado (casal_final.png)
const T_CORACAO_SOME := 16.0  # o coracao grande desbota (ate T_SOL_POSTO)
const T_SOL_POSTO := 18.0
const T_LETREIRO_FIM := 18.5  # "FIM" aparece (ate T_LETREIRO_FIM_CHEIO)
const T_LETREIRO_FIM_CHEIO := 19.5

# --- marcas do palco: a cena foi montada em 320x180 e a tela tem 384x216 (TelaJanela.TELA); a
# camera mostra a cena centrada na horizontal e encostada embaixo
const FLOOR_Y := 140.0
const DUCK_START_X := -16.0
const DUCK_STOP_X := 150.0
const PATA_START_X := 262.0
const PATA_STOP_X := 168.0
const CAM_POS := Vector2(-32, -36)
const ESQ := -32.0  # borda esquerda da tela, no mundo
const DIR := 352.0  # borda direita
const CANTO_DE_BAIXO := Vector2(DIR, 180.0)  # canto de baixo/direita da tela, no mundo
const LEGENDA_CENTRO := Vector2(160, 160)

## O que o pato traz para a Pata (Pontuacao.buque_nivel, pelas flores colhidas): 0 nada, 1 uma
## flor, 2 buque pequeno, 3 buque grande.
const BUQUE_TEXTO := ["SEM FLORES... MAS COM AMOR", "UMA FLOR PARA A PATA",
	"UM BUQUÊ PARA A PATA", "UM GRANDE BUQUÊ PARA A PATA!"]

## [segundo, som]
const SONS := [
	[T_CORACAOZINHO, "life"],
	[T_PATA_CHEGA, "flower"],
]


static func falas(nivel_buque: int) -> Array[FalaCutscene]:
	var cor := TextoCaixa.COR_TEXTO
	var lista: Array[FalaCutscene] = [
		FalaCutscene.new(8.3, 11.0, BUQUE_TEXTO[nivel_buque], cor, 0.6).com_saida(10.3, 10.9),
		FalaCutscene.new(11.0, 18.0, "JUNTOS, ENFIM.", cor, 1.5, 1.0),
	]
	return lista
