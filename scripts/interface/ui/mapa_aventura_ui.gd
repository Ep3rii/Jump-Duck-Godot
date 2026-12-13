class_name MapaAventuraUi
extends RefCounted
## O MAPA DA AVENTURA do menu (pedido 2026-12-13): o desenho do mapa (ui/mapa_aventura.png,
## 320x180, tools/arte/revisao_38_mapa_aventura.py), um marco por fase (ui/mapa_marcos.png:
## liberada, trancada, anel de selecao, concluida) nos PontosMapa e o pato parado no marco da
## fase atual, andando pela trilha quando a selecao muda.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const FUNDO := "ui/mapa_aventura"
const MARCOS := "ui/mapa_marcos"
const Q_LIBERADA := 0
const Q_TRANCADA := 1
const Q_ANEL := 2
const Q_CONCLUIDA := 3
const PATO_PASSO := 2.0  # px por quadro andando de um marco ao outro
const PATO_ACIMA := 9.0  # o pe do pato fica acima do centro do marco (na base da bandeira)
## Mais longe que isso (outra tela, fase distante) o pato aparece direto no marco: andar em reta
## por cima do mapa cortaria o ceu. Entre marcos vizinhos (~55 px) ele anda.
const PATO_SALTO := 70.0

var _ci: CanvasItem
var _progresso: ProgressoSalvo
var _lista_fases: ListaFases
var _pato := Vector2(-1, -1)  # onde o pato esta desenhado (anda ate o marco escolhido)


func _init(ci: CanvasItem, progresso: ProgressoSalvo, lista_fases: ListaFases) -> void:
	_ci = ci
	_progresso = progresso
	_lista_fases = lista_fases


func desenha_fundo() -> void:
	if Sprites.has_art(FUNDO):
		_ci.draw_texture(Sprites.art(FUNDO), Vector2.ZERO)


## Um marco por fase; 'selecionada' (-1 = nenhuma) ganha o anel por cima.
func desenha_marcos(selecionada: int) -> void:
	var pontos := PontosMapa.pontos()
	for i in mini(pontos.size(), _lista_fases.lista.size()):
		_marco(pontos[i], quadro_do_marco(i))
		if i == selecionada:
			_marco(pontos[i], Q_ANEL)


## A fase em que o pato esta no mapa: a mais adiante ja liberada.
func fase_atual() -> int:
	return clampi(_progresso.unlocked_count - 1, 0, _lista_fases.lista.size() - 1)


## Liberada, trancada ou concluida (tem recorde).
func quadro_do_marco(i: int) -> int:
	if not _progresso.fase_liberada(i):
		return Q_TRANCADA
	var id: String = _lista_fases.lista[i]["id"]
	return Q_CONCLUIDA if _progresso.best.has(id) else Q_LIBERADA


## O pato no marco 'i' (anda ate ele pela reta, PATO_PASSO por quadro), balancando de leve.
func desenha_pato(i: int, now: int) -> void:
	var pontos := PontosMapa.pontos()
	if pontos.is_empty():
		return
	var alvo := pontos[clampi(i, 0, pontos.size() - 1)] + Vector2(0, -PATO_ACIMA)
	_pato = alvo if _pato.distance_to(alvo) > PATO_SALTO else _pato.move_toward(alvo, PATO_PASSO)
	var andando := _pato != alvo
	var q := int(now / 1000.0 * 12.0) % 16
	var anim := "pato_andando" if andando else "pato_parado"
	Sprites.draw_frame(_ci, anim, Rect2(_pato.floor() + Vector2(-8, -16), Vector2(16, 16)), q)


func _marco(centro: Vector2, quadro: int) -> void:
	var lado := float(PontosMapa.LADO_MARCO)
	Sprites.draw_frame(_ci, MARCOS, Rect2((centro - Vector2(lado, lado) * 0.5).floor(), Vector2(lado, lado)), quadro)
