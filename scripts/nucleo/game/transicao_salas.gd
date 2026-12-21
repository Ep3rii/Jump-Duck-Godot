class_name TransicaoSalas
extends RefCounted
## Unico caminho para trocar de cena (Game.transicao). Maquina de estados:
##   PARADA -> ESCURECENDO -> TROCANDO -> CLAREANDO -> PARADA
## Um pedido so e aceito parada: quem chama pergunta antes (aceita()) e nada do menu, da musica ou da
## partida muda por um aperto duplo. Se a cena nao abrir, a tela volta a clarear onde estava, com o
## erro registrado, em vez de ficar preta.

signal comecou(sala: String)  ## a tela comecou a escurecer
signal trocando(sala: String)  ## tela preta: hora de limpar o que era da sala anterior
signal terminou(sala: String)  ## tela clara e entrada liberada

enum Etapa { PARADA, ESCURECENDO, TROCANDO, CLAREANDO }

const CENA := "res://scenes/%s.tscn"
const FADE_S := 0.2
const TITULO_S := 0.6  # tela preta com o nome da fase

var etapa := Etapa.PARADA

var _arvore: Callable  # () -> SceneTree
var _cortina: CortinaFade
var _estado: EstadoJogo


func _init(arvore: Callable, cortina: CortinaFade, estado: EstadoJogo) -> void:
	_arvore = arvore
	_cortina = cortina
	_estado = estado


## Pode comecar uma troca agora? O pedido recusado fica registrado (aperto duplo).
func aceita(sala: String) -> bool:
	if etapa == Etapa.PARADA or etapa == Etapa.CLAREANDO:
		return true
	Registro.info("troca_de_sala_recusada", {"sala": sala, "etapa": Etapa.find_key(etapa)})
	return false


## Troca para scenes/<sala>.tscn. titulo: texto na tela preta ("" = sem parar nela). Devolve false se
## o pedido foi recusado ou a cena nao abriu. Ate a tela comecar a clarear a arvore fica pausada e
## os menus nao leem a entrada (EstadoJogo.transitioning).
func ir_para(sala: String, titulo := "") -> bool:
	if not aceita(sala):
		return false
	var na_fase := _estado.in_level
	var fase_andando := _estado.level_started
	etapa = Etapa.ESCURECENDO
	_prender(true)
	_estado.in_level = false
	_estado.level_started = false
	comecou.emit(sala)
	await _cortina.escurecer(FADE_S, titulo)
	etapa = Etapa.TROCANDO
	trocando.emit(sala)
	var abriu := await _abrir_cena(sala)
	if abriu and not titulo.is_empty():
		await _arvore.call().create_timer(TITULO_S).timeout
	if not abriu:  # a sala de antes continua aberta: volta a ela
		_estado.in_level = na_fase
		_estado.level_started = fase_andando
	etapa = Etapa.CLAREANDO
	_prender(false)
	_clarear(sala)
	return abriu


func _prender(preso: bool) -> void:
	_estado.transitioning = preso
	_estado.atualizar_pausa()


func _abrir_cena(sala: String) -> bool:
	var arvore: SceneTree = _arvore.call()
	var erro := arvore.change_scene_to_file(CENA % sala)
	if erro != OK:
		Registro.erro("sala_nao_abriu", {"sala": sala, "erro": error_string(erro)})
		return false
	await arvore.scene_changed
	return true


## Clareando, um pedido novo pode chegar: so quem ainda e a troca da vez encerra.
func _clarear(sala: String) -> void:
	await _cortina.clarear(FADE_S)
	if etapa != Etapa.CLAREANDO:
		return
	etapa = Etapa.PARADA
	terminou.emit(sala)
