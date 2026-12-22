class_name TelaAlbumUi
extends RefCounted
## ALBUM DO PATO (pedido 2026-12-21): o que ja foi conquistado na aventura inteira: penas
## douradas, medalhas de tempo, bichos encontrados e os chapeus (LayoutAlbum: escolher um veste).
## A linha de baixo diz o nome do chapeu escolhido ou o que falta para ganha-lo.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFont := preload("res://scripts/interface/pixel_font.gd")

const RETRATOS := "ui/album_bichos"
const ROTULO_X := 18.0
const ICONES_X := 76.0
const ICONES_PASSO := 18.0
const CONTA_X := 302.0
const PENAS_Y := 40.0
const MEDALHAS_Y := 55.0
const BICHOS_Y := 70.0
const RETRATOS_Y := 78.0
const RETRATOS_X := 31.0
const RETRATOS_PASSO := 20.0
const CHAPEUS_ROTULO_Y := 106.0
const DICA_Y := 154.0
## Meia largura do pato (16x16) na casinha e a linha dos pes dele, abaixo do centro dela.
const PATO_MEIO := 8.0
const PATO_PES := 10.0

var _ci: CanvasItem
var _pincel: PincelUi
var _moldura: MolduraMenuUi
var _botao: BotaoUi
var _icones: IconesUi
var _progresso: ProgressoSalvo
var _fases: ListaFases


func _init(ci: CanvasItem, pincel: PincelUi, moldura: MolduraMenuUi, botao: BotaoUi,
		icones: IconesUi) -> void:
	_ci = ci
	_pincel = pincel
	_moldura = moldura
	_botao = botao
	_icones = icones


func ligar(progresso: ProgressoSalvo, fases: ListaFases) -> void:
	_progresso = progresso
	_fases = fases


## Desenha a tela; devolve a partir de qual botao o laco generico segue (o VOLTAR).
func desenha(layout: Array, sel: int, now: int) -> int:
	_moldura.painel(6, 2, 314, 178)
	_moldura.titulo(4, "ÁLBUM DO PATO")
	_desenha_penas_e_medalhas()
	_desenha_bichos()
	_pincel.texto(ROTULO_X, CHAPEUS_ROTULO_Y, "CHAPÉUS", Color.WHITE, PixelFont.LEFT)
	_conta(CHAPEUS_ROTULO_Y, _progresso.chapeus_ganhos().size(), Chapeus.LISTA.size())
	var casinhas := 0
	for r: Dictionary in layout:
		if not r.has("chapeu"):
			break
		_desenha_casinha(r, casinhas == sel, now)
		casinhas += 1
	if sel < casinhas:
		_desenha_dica(layout[sel]["chapeu"])
	return casinhas


func _desenha_penas_e_medalhas() -> void:
	_pincel.texto(ROTULO_X, PENAS_Y, "PENAS", Color.WHITE, PixelFont.LEFT)
	_pincel.texto(ROTULO_X, MEDALHAS_Y, "MEDALHAS", Color.WHITE, PixelFont.LEFT)
	var medalhas := 0
	for i in _fases.lista.size():
		var id: String = _fases.lista[i]["id"]
		var x := ICONES_X + i * ICONES_PASSO
		var ganhou := bool((_progresso.best.get(id, {}) as Dictionary).get("medalha", false))
		medalhas += int(ganhou)
		_icones.desenha(IconesUi.PENA if _progresso.tem_pena(id) else IconesUi.PENA_FALTA, x, PENAS_Y)
		_icones.medalha(x, MEDALHAS_Y, ganhou)
	_conta(PENAS_Y, _progresso.penas.size(), _fases.lista.size())
	_conta(MEDALHAS_Y, medalhas, _fases.lista.size())


func _desenha_bichos() -> void:
	_pincel.texto(ROTULO_X, BICHOS_Y, "BICHOS", Color.WHITE, PixelFont.LEFT)
	_conta(BICHOS_Y, _progresso.bichos.size(), BichosAlbum.IDS.size())
	if not Sprites.has_art(RETRATOS):
		return
	for i in BichosAlbum.IDS.size():
		var achou := _progresso.bichos.has(BichosAlbum.IDS[i])
		Sprites.draw_frame(_ci, RETRATOS, Rect2(RETRATOS_X + i * RETRATOS_PASSO, RETRATOS_Y, 16.0, 16.0),
			BichosAlbum.retrato(i, achou))


func _conta(y: float, tem: int, total: int) -> void:
	_pincel.texto(CONTA_X, y, "%d DE %d" % [tem, total],
		CoresUi.COL_YELLOW if tem >= total else CoresUi.COL_HINT, PixelFont.RIGHT)


## Casinha do chapeu: o pato com ele; ainda nao ganho, o "?". O que o pato usa ganha o coracao.
func _desenha_casinha(r: Dictionary, selecionada: bool, now: int) -> void:
	_botao.desenha(r, selecionada, now)
	var centro := Vector2((r["x1"] + r["x2"]) / 2.0, (r["y1"] + r["y2"]) / 2.0).floor()
	var id: String = r["chapeu"]
	if not id.is_empty() and not _progresso.tem_chapeu(id):
		_icones.desenha(IconesUi.INTERROGACAO, centro.x - 4.0, centro.y)
		return
	var pes := centro + Vector2(0.0, PATO_PES)
	Sprites.draw_frame(_ci, "pato_parado", Rect2(pes - Vector2(PATO_MEIO, 15.0), Vector2(16.0, 16.0)), 0)
	var dados := Chapeus.dados(id)
	if not dados.is_empty() and Sprites.has_art(dados["arte"]):
		_ci.draw_texture(Sprites.art(dados["arte"]), pes + dados["pos"])
	if id == _progresso.chapeu_vestido():
		_icones.desenha(IconesUi.CORACAO, r["x2"] - 9.0, r["y2"] - 5.0)


func _desenha_dica(id: String) -> void:
	var texto := "SEM CHAPÉU"
	var cor := Color.WHITE
	if not id.is_empty():
		var tem := _progresso.tem_chapeu(id)
		texto = Chapeus.dados(id)["nome" if tem else "como"]
		cor = Color.WHITE if tem else CoresUi.COL_HINT
	_pincel.texto(160.0, DICA_Y, texto, cor, PixelFont.CENTER)
