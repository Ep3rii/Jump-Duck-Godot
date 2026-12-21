@tool
class_name TipoDecoracao
extends RefCounted
## Numeros do 'tipo' da Decoracao (decoracao.gd), na ordem do @export_enum: as cenas e os
## geradores de fase (tools/fases/*.py escrevem "tipo = N") usam estes numeros, entao nao mudam.

const MOINHO := 0
const CELEIRO := 1
const CERCA := 2
const ARVORE := 3
const ARBUSTO := 4
const PLACA_SAIDA := 5
const JUNCO := 6
const PILAR := 7
const ARVORE_JOVEM := 8
const MILHO := 9
const REPOLHO := 10
const CENOURA := 11
const ESPANTALHO := 12
const TRONO := 13
const ESTANDARTE := 14
const TAPETE := 15
const TOCHA := 16
# brejo
const ARVORE_MORTA := 17
const MANGUE := 18
const TABOA := 19
const COGUMELOS := 20
const TOCO := 21
const VITORIA_REGIA := 22
const NEVOA := 23
# torre
const ESTANTE := 24
const BARRIL := 25
const PILHA_BARRIS := 26
const ARMADURA := 27
const CORRENTES := 28
const TAPECARIA := 29
const CAIXOTES := 30
const RETRATO := 31
const JANELA_GRADE := 32
const TEIA := 33
const VELAS := 34
const CANDELABRO := 35
const ESCUDO := 36
# terraco da torre (fase 10 a ceu aberto)
const AMEIA := 37
# andares da torre (revisao_44_torre_andares.py)
const QUADROS := 38
const JANELA_QUEBRADA := 39
const VASO := 40
const MESA_MAPA := 41
const GAIOLA := 42
# aldeia de palafitas e canal escuro do brejo (revisao_47_palafitas.py)
const CASA_PALAFITA := 43
const LAMPIAO := 44
const VAGALUMES := 45
# territorio do jacare gigante (revisao_48_territorio.py)
const OSSOS := 46
const TRONCO_MORDIDO := 47
# sala do trono (revisao_50_trono.py)
const CADEIRA := 48
const FONTE := 49

## Os que mexem (o relogio da peca so anda neles; os outros ficam no quadro da posicao): moinho
## gira; copa, arbusto, junco, plantacoes, enfeites do rei, chama, brejo e torre balancam.
const ANIMADOS: Array[int] = [MOINHO, ARVORE, ARBUSTO, JUNCO, MILHO, REPOLHO, CENOURA, ESPANTALHO,
	TRONO, ESTANDARTE, TAPETE, TOCHA,
	ARVORE_MORTA, MANGUE, TABOA, VITORIA_REGIA, NEVOA,
	ARMADURA, CORRENTES, TAPECARIA, JANELA_GRADE, TEIA, VELAS, CANDELABRO, JANELA_QUEBRADA,
	GAIOLA, LAMPIAO, VAGALUMES, FONTE]
## Arvores que soltam folhas (ambiente.gd, grupo "decoracao_arvore").
const ARVORES: Array[int] = [ARVORE, ARVORE_JOVEM]
## Comprimento da sombra deitada no chao de cada tipo (sem entrada = sem sombra), em px.
const SOMBRA := {MOINHO: 70.0, CELEIRO: 120.0, ARVORE: 64.0, ARBUSTO: 34.0, ARVORE_JOVEM: 40.0,
	ARVORE_MORTA: 40.0, TOCO: 22.0, ESTANTE: 36.0, BARRIL: 16.0, PILHA_BARRIS: 40.0,
	ARMADURA: 24.0, CAIXOTES: 34.0, CANDELABRO: 12.0, VASO: 14.0, MESA_MAPA: 38.0}
