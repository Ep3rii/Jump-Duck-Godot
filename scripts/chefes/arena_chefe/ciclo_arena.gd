class_name CicloArena
extends RefCounted
## Maquina de estados da arena de chefe (arena_chefe.gd): aberta -> fechando -> luta ->
## vencida -> liberada.
##
## Fechando, a camera desliza para dentro do retangulo enquanto os portoes fecham; fechados, o
## chefe e avisado. Depois da vitoria: espera espera_saida quadros, abre a saida (animacao
## reversa) e, com ela aberta, solta a camera com uma transicao suave. Se o pato reaparecer fora
## da arena com ela fechada (caiu num buraco e voltou no checkpoint), tudo volta ao estado de
## antes: portoes abertos na hora, camera solta e o chefe reiniciado. Depois da vitoria, se ele
## reaparecer do lado de fora da entrada, a entrada abre na hora (nunca fica preso do lado de
## fora). Game over recarrega a fase inteira (Game.restart_level).

signal fechou  ## o pato entrou: camera presa e portoes fechando
signal luta_comecou  ## portoes fechados; o chefe foi avisado
signal vencida  ## chefe derrotado (a saida abre depois de espera_saida quadros)
signal liberada  ## saida aberta e camera solta
signal reiniciada  ## o pato voltou para fora com a arena fechada: tudo reaberto

var estado: String = "aberta"  # aberta | fechando | luta | vencida | liberada
var _timer: int = 0
var _portoes: PortoesArena
var _deteccao: DeteccaoPatoArena
var _camera: CameraArena
var _chefe: ChefeDaArena
var _cortina: CortinaArena
var _tocar_som: Callable  # (nome: String) -> void
var _espera_saida: int
var _reabrir_entrada: bool
var _soltar_quadros: int


func _init(portoes: PortoesArena, deteccao: DeteccaoPatoArena, camera: CameraArena,
		chefe: ChefeDaArena, cortina: CortinaArena, tocar_som: Callable) -> void:
	_portoes = portoes
	_deteccao = deteccao
	_camera = camera
	_chefe = chefe
	_cortina = cortina
	_tocar_som = tocar_som


## espera_saida: quadros entre a derrota e a saida abrir; reabrir_entrada: abre tambem a
## entrada depois da vitoria; soltar_quadros: transicao da camera ao soltar.
func configurar(espera_saida: int, reabrir_entrada: bool, soltar_quadros: int) -> void:
	_espera_saida = espera_saida
	_reabrir_entrada = reabrir_entrada
	_soltar_quadros = soltar_quadros


## Um quadro de fisica (com o jogo rodando).
func passo(p: Player) -> void:
	_portoes.avancar()
	_deteccao.rastrear(p)
	match estado:
		"aberta":
			_passo_aberta(p)
		"fechando":
			_passo_fechando(p)
		"luta":
			_passo_luta(p)
		"vencida":
			_passo_vencida(p)
		"liberada":
			_passo_liberada(p)
	_cortina.atualizar(fechada())


## Fecha a arena (chamado sozinho quando o pato entra; os testes podem chamar direto).
func fechar() -> void:
	if estado != "aberta":
		return
	estado = "fechando"
	_camera.prender()
	_portoes.fechar_todos()
	_tocar_som.call("door")
	fechou.emit()


## Chefe derrotado: a saida abre depois de espera_saida quadros.
func vencer() -> void:
	_chefe.marcar_derrotado()
	if estado != "luta" and estado != "fechando":
		return  # derrotado antes de fechar (testes): fica marcado e segue
	estado = "vencida"
	_timer = maxi(1, _espera_saida)
	vencida.emit()


## Volta tudo ao estado de antes de entrar (pato reapareceu fora da arena).
func reiniciar() -> void:
	_portoes.abrir_todos(true)
	estado = "aberta"
	_camera.soltar(1)  # corte seco: o pato acabou de reaparecer no checkpoint
	_chefe.avisar_reinicio()
	_cortina.atualizar(fechada())
	reiniciada.emit()


func fechada() -> bool:
	return estado == "fechando" or estado == "luta" or estado == "vencida"


func _passo_aberta(p: Player) -> void:
	if _deteccao.dentro(p):
		fechar()


func _passo_fechando(p: Player) -> void:
	if _deteccao.fora(p):
		reiniciar()
		return
	if not _portoes.todos_fechados():
		return
	estado = "luta"
	_chefe.avisar_comeco()
	luta_comecou.emit()


func _passo_luta(p: Player) -> void:
	if _deteccao.fora(p):
		reiniciar()
	elif _chefe.derrotado():
		vencer()


func _passo_vencida(p: Player) -> void:
	if _deteccao.fora(p):  # caiu depois da vitoria: abre tudo (entrada tambem) de uma vez
		_portoes.abrir_todos(true)
		_liberar(1)
		return
	_timer -= 1
	if _timer == 0:
		_abrir_saida()
	elif _timer < 0 and _portoes.saida_aberta():
		_liberar(_soltar_quadros)


## A entrada ficou fechada (reabrir_entrada falso) e o pato reapareceu do lado de fora dela
## (checkpoint antes da arena): abre na hora para ele nunca ficar preso.
func _passo_liberada(p: Player) -> void:
	if _deteccao.do_lado_da_entrada(p) and not _portoes.entrada_aberta():
		_portoes.abrir_entrada(true)


func _abrir_saida() -> void:
	_portoes.abrir_saida()
	if _reabrir_entrada:
		_portoes.abrir_entrada(false)
	_tocar_som.call("door")


func _liberar(quadros: int) -> void:
	estado = "liberada"
	_camera.soltar(quadros)
	_cortina.atualizar(fechada())
	liberada.emit()
