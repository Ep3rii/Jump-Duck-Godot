class_name DesenhoGaviao
extends RefCounted
## Desenho do Rei Gaviao: escolhe o quadro da tira (TiraGaviao) para o estado e a linha do dano
## acumulado (VidaGaviao.nivel_dano). Nada de tinta (modulate): o clarao do grito e a furia da
## etapa 2 sao blocos pintados com a paleta trocada (B_GRITO_CLARAO, B_FURIA, B_VOO_FURIA).
## Ferido ele bate as asas mais devagar; piscando depois do golpe some 2 de cada 4 quadros.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

var _corpo: CorpoGaviao
var _vida: VidaGaviao
var _mergulho: MergulhoGaviao
var _falas: FalasGaviao


func _init(corpo: CorpoGaviao, vida: VidaGaviao, mergulho: MergulhoGaviao, falas: FalasGaviao) -> void:
	_corpo = corpo
	_vida = vida
	_mergulho = mergulho
	_falas = falas


## Quadro da arte para o estado atual.
func quadro() -> int:
	var a := _corpo.anim
	match _corpo.state:
		"mergulho", "queda":
			return _mergulho.quadro_mergulho()
		"investida":
			return TiraGaviao.B_INVESTIDA + int(a / 1.5) % 16
		"atordoado", "caindo":
			return TiraGaviao.B_ATORDOADO + int(a / 2.0) % 16
		"aviso":
			return _quadro_grito()
		"entrada":
			if _falas.fazendo_pose():
				return _quadro_grito()
		"carga_aviso":
			# pairando baixo e raspando as garras no chao (arte antiga: o bloco do grito)
			return _bloco_ou(TiraGaviao.B_RASPAR, TiraGaviao.B_GRITO) + int(a) % 16
		"transicao":
			return _bloco_ou(TiraGaviao.B_FURIA, TiraGaviao.B_GRITO) + int(a / 1.5) % 16
		"fala":
			if _corpo.duelo:
				return _quadro_voo()  # pairando no alto, batendo as asas enquanto fala
			return _bloco_ou(TiraGaviao.B_FALA, TiraGaviao.B_VOO) + int(a / 2.0) % 16
		"fuga":
			return _quadro_fuga()
	return _quadro_voo()


## piscando: is_hurt() do chefe (depois do golpe).
func desenhar(ci: CanvasItem, piscando: bool) -> void:
	# piscando depois do golpe (some 2 de cada 4 quadros: nada de cor fora da paleta)
	if piscando and int(_corpo.anim / 2.0) % 2 == 0:
		return
	var q := quadro()
	var pivo := TiraGaviao.pivo()
	var tremor := _deslocamento(q, pivo)
	var t := Sprites.art(TiraGaviao.ARTE)
	if t == null:
		return
	var qa := TiraGaviao.quadro_arte()
	var linha := mini(_vida.nivel_dano(), int(qa.z) - 1)
	TiraChefe.desenhar_quadro(ci, t, Rect2(-pivo, Vector2(qa.x, qa.y)),
		Rect2(posmod(q, TiraGaviao.n_quadros()) * qa.x, linha * qa.y, qa.x, qa.y), _corpo.dir < 0, tremor)


## Deslocamento so do desenho: preso a grade de pixels, tremendo ao raspar as garras e encostado
## no chao quando caido ou mergulhando.
func _deslocamento(q: int, pivo: Vector2) -> Vector2:
	var tremor := _corpo.posicao.round() - _corpo.posicao
	match _corpo.state:
		"carga_aviso":
			tremor.x += 1.0 if int(_corpo.anim / 2.0) % 2 == 0 else -1.0
		"atordoado", "caindo":
			tremor.y += TiraGaviao.ajuste_atordoado()  # caido: a ultima linha da arte encosta no chao
		"mergulho", "queda":
			# o mergulho para com o centro em chao - 8 (a colisao nao muda), mas a pose em diagonal
			# desce ate o bico bem abaixo disso: perto do chao so o desenho sobe, para o bico
			# encostar no piso sem atravessar
			var fundo := roundf(_corpo.posicao.y) - pivo.y + TiraGaviao.fundo_quadro(q) + 1.0
			tremor.y += minf(0.0, _corpo.chao - fundo)
	return tremor


## Grito; pisca claro a cada 3 quadros (o mesmo quadro do grito com a paleta do clarao).
func _quadro_grito() -> int:
	var g := TiraGaviao.B_GRITO + int(_corpo.anim) % 16
	if int(_corpo.anim / 3.0) % 2 == 0 and TiraGaviao.tem_bloco(TiraGaviao.B_GRITO_CLARAO):
		g += TiraGaviao.B_GRITO_CLARAO - TiraGaviao.B_GRITO
	return g


## Com a chave nas garras enquanto fala; depois de solta-la, so o voo.
func _quadro_fuga() -> int:
	if not _corpo.chave_solta and TiraGaviao.tem_bloco(TiraGaviao.B_FUGA):
		return TiraGaviao.B_FUGA + int(_corpo.anim / 1.5) % 16
	return TiraGaviao.B_VOO + int(_corpo.anim / 1.5) % 16


## Voo, subida, preparar, espera: na etapa 2 pulsa vermelho (1 de cada 4 janelas de 6 quadros).
func _quadro_voo() -> int:
	var voo := int(_corpo.anim / (1.5 + _corpo.golpes() * 0.08)) % 16  # ferido bate as asas mais devagar
	if _corpo.stage == 2 and int(_corpo.anim / 6.0) % 4 == 0 and TiraGaviao.tem_bloco(TiraGaviao.B_VOO_FURIA):
		return TiraGaviao.B_VOO_FURIA + voo
	return TiraGaviao.B_VOO + voo


## O bloco novo, se a tira gravada o tem; senao o da arte antiga.
func _bloco_ou(bloco: int, reserva: int) -> int:
	return bloco if TiraGaviao.tem_bloco(bloco) else reserva
