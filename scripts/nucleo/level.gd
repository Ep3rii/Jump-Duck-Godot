class_name Level
extends Node2D
## Base de toda fase. Cada fase e uma cena cujo no raiz usa este script (ou um que herda dele).
## Ela avisa o Game quando entra (tamanho da sala) e quando fica pronta (begin_level).
## A ordem das fases e o nome mostrado nas telas ficam em Game.fases.lista.
## Montagem: auto-tile dos blocos de 16 px (AutoTileGrama), estrada do fim (CamadaDeArte),
## camadas de escada, entrada andando e os nos de cenario (Ambiente, Sombras, Luz).
##
## Para uma fase nova: duplique uma cena de fase, ajuste os @export abaixo e, se precisar
## montar algo em codigo (tiles gerados etc.), sobrescreva _build_level().

## Identificador da fase = id em Game.fases.lista (padrao: nome do arquivo da cena; fases em
## subpastas de scenes/ precisam do caminho, ex. "testes/fase_teste").
@export var level_id := ""
## Tamanho da sala em pixels (limite da camera e da rede de seguranca do jogador).
@export var room_size := Vector2i(320, 180)
## Quanto a camera olha acima (negativo) ou abaixo (positivo) do pato. O original usa -50
## (mais ceu); fases com agua embaixo das plataformas ficam melhores com 0.
@export var camera_offset_y := -50.0
## Comeco da fase: o pato entra andando pela borda da tela ate o ponto inicial (player.gd,
## estado "chegando"), como continuacao do fim da fase anterior (placa com seta, saida.gd).
## A camera ja fica no enquadramento do ponto inicial; o trecho da borda ate ele deve ser chao
## plano na altura do pe (o pato anda sem colisao).
@export var entrada_andando := false
## Por qual borda ele entra: 0 = automatico (a borda da sala mais perto do ponto inicial),
## 1 = pela esquerda, 2 = pela direita.
@export_enum("Automático", "Pela esquerda", "Pela direita") var entrada_lado := 0
## Legado: o portal de chegada saiu do jogo. Cena antiga com "portal_inicio = ..." (ainda nao
## regerada) conta como entrada_andando = true. Fica guardado (sem aparecer no inspetor) para o
## editor nao apagar o campo dessas cenas ao salvar.
@export_storage var portal_inicio := ""

## Fim de fase ao ar livre: a camada de enfeite "ChaoSeguinte" (tools/fases/mescla_fim.py, por
## cima do topo do Terreno) vira estrada de terra batida, com os blocos de topo de
## cenario/estrada.png (tools/arte/revisao_16_estrada.py; 4 variacoes pela posicao).
## A camada "ChaoAnterior" (opcional, mesmo formato) faz o mesmo no COMECO da fase: a fase que
## comeca onde a anterior terminou em estrada mostra a mesma estrada nos primeiros blocos.
## Para outro enfeite de topo (ou nenhum: "" deixa os tiles da camada como estao, por exemplo
## blocos do tileset do brejo pintados no editor), mude arte_chao_seguinte / arte_chao_anterior.
const ESTRADA_ARTE := "cenario/estrada"
## Enfeite de topo da camada ChaoSeguinte (tira de blocos de 16 px em assets/sprites/arte/).
@export var arte_chao_seguinte := ESTRADA_ARTE
## Enfeite de topo da camada ChaoAnterior.
@export var arte_chao_anterior := ESTRADA_ARTE

## O Ambiente (ambiente.gd) poe tufos e florzinhas no topo de todo bloco solido; na estrada do
## fim (ChaoSeguinte / ChaoAnterior) e na pedra da torre que chega no fim de uma fase ao ar livre
## (TerrenoSeguinte) eles nao combinam: saem (pedrinhas ficam). Os detalhes do brejo (capim,
## broto de junco, cogumelo) saem tambem.
const TIRA_NA_ESTRADA: Array[String] = ["tufo", "flor", "capim", "broto", "cogumelo"]
const CAMADAS_SEM_TUFO: Array[String] = ["ChaoSeguinte", "ChaoAnterior", "TerrenoSeguinte"]
## Camadas dos degraus finos (solids.gd): "EscadasFrente" desenha na frente do pato (ele passa
## atras dela andando na camada do fundo) e "EscadasFundo" atras dele, na frente do terreno.
const Z_ESCADAS_FRENTE := -480  # pato -500, caixa carregada -450
const Z_ESCADAS_FUNDO := -790  # terreno -800, mecanicas -750
## Sombras no chao: acima do terreno e das plataformas, abaixo dos bichos.
const Z_SOMBRAS := -690
const BLOCO := 16


# _enter_tree roda antes do _ready dos filhos (a camera precisa do tamanho da sala).
func _enter_tree() -> void:
	if level_id.is_empty():
		level_id = scene_file_path.get_file().get_basename()
	Game.sala.room = level_id
	Game.sala.room_width = room_size.x
	Game.sala.room_height = room_size.y
	Game.sala.camera_offset_y = camera_offset_y


func _ready() -> void:
	_build_level()
	AutoTileGrama.retile(_camadas_de_blocos(), int(room_size.y / BLOCO))
	_camadas_de_escada()
	CamadaDeArte.enfeite_de_topo(get_node_or_null("ChaoSeguinte") as TileMapLayer, arte_chao_seguinte)
	CamadaDeArte.enfeite_de_topo(get_node_or_null("ChaoAnterior") as TileMapLayer, arte_chao_anterior)
	# a moldura (paredes e teto fora da sala) so segura o pato; com a camera afastada ela
	# aparecia nas salas mais baixas que a tela
	var moldura := get_node_or_null("Moldura") as CanvasItem
	if moldura != null:
		moldura.visible = false
	_entrada_andando()
	_montar_cenario()
	Game.begin_level(self)


## Sobrescreva para montar partes da fase em codigo.
func _build_level() -> void:
	pass


## Ambiente, sombras no chao e a pelicula de luz ambiente / tochas (acima do mundo, abaixo do HUD).
func _montar_cenario() -> void:
	var amb := Ambiente.new()
	amb.name = "Ambiente"
	add_child(amb)
	_limpa_ambiente.call_deferred(amb)  # depois da leitura do chao (tambem adiada) do ambiente
	var sombras := Node2D.new()
	sombras.name = "Sombras"
	sombras.z_index = Z_SOMBRAS
	sombras.set_script(preload("res://scripts/cenario/sombras.gd"))
	add_child(sombras)
	var luz := CanvasLayer.new()
	luz.name = "Luz"
	luz.set_script(preload("res://scripts/cenario/luz.gd"))
	add_child(luz)


func _entrada_andando() -> void:
	if not entrada_andando and portal_inicio.is_empty():
		return
	var p := get_tree().get_first_node_in_group("player") as Player
	if p == null or not is_ancestor_of(p):
		return
	var lado := -1
	if entrada_lado == 2 or (entrada_lado == 0 and p.position.x > room_size.x * 0.5):
		lado = 1
	p.caminhada.entrar_andando(lado)


## Camadas de blocos de 16 px desta fase (grama e pedra): as que o auto-tile le e troca.
func _camadas_de_blocos() -> Array[TileMapLayer]:
	var camadas: Array[TileMapLayer] = []
	for layer: TileMapLayer in get_tree().get_nodes_in_group("solid_tiles"):
		if not is_ancestor_of(layer) or layer.tile_set == null:
			continue
		if layer.tile_set.tile_size == Vector2i(BLOCO, BLOCO):
			camadas.append(layer)
	return camadas


func _camadas_de_escada() -> void:
	var frente := get_node_or_null("EscadasFrente") as TileMapLayer
	if frente != null:
		frente.z_index = Z_ESCADAS_FRENTE
	var fundo := get_node_or_null("EscadasFundo") as TileMapLayer
	if fundo != null:
		fundo.z_index = Z_ESCADAS_FUNDO


## Tira do Ambiente os tufos e flores que ficaram em cima da estrada do fim (TIRA_NA_ESTRADA).
func _limpa_ambiente(amb: Node) -> void:
	if not is_instance_valid(amb):
		return
	var cobertos := _blocos_sem_tufo()
	if cobertos.is_empty():
		return
	(amb as Ambiente).detalhes.remover_nos_blocos(TIRA_NA_ESTRADA, cobertos)
	amb.queue_redraw()


## Blocos (celula de 16 px do mundo -> true) das camadas de CAMADAS_SEM_TUFO; o TerrenoSeguinte
## do brejo/grama umida fica de fora: os detalhes dele sao do proprio chao.
func _blocos_sem_tufo() -> Dictionary:
	var cobertos := {}
	for nome in CAMADAS_SEM_TUFO:
		var l := get_node_or_null(nome) as TileMapLayer
		if l == null or TilesetCamada.do_brejo(l):
			continue
		for c in l.get_used_cells():
			var centro := l.to_global(l.map_to_local(c))
			cobertos[Vector2i(floori(centro.x / BLOCO), floori(centro.y / BLOCO))] = true
	return cobertos
