class_name ColisaoPato
extends RefCounted
## Mascara de colisao do pato contra a foto dos solidos do quadro, degraus finos (mao unica) e a
## camada de escada em que ele pisa.
##
## O GameMaker usa a mascara de colisao do sprite. Aqui a mascara e um Rect2 equivalente (bbox
## 9..23 x 8..22 do sprite 32x32 com origem 16,23), espelhada quando o jogador olha para a
## esquerda, e testada contra os solidos (ver solids.gd).

const Solids := preload("res://scripts/nucleo/solids.gd")

## Pisando num lance da camada "EscadasFrente" (z acima do pato, level.gd) o pato sobe este
## tanto de z para ficar na frente dela; nas outras ele passa atras.
const Z_FRENTE_DA_ESCADA := 25

## Foto dos solidos do quadro atual (Solids.snapshot), trocada pelo player.gd a cada quadro.
var solidos: Array = []
## Degraus finos (mao unica, solids.gd): quadros que ainda ignora os finos (desceu com BAIXO +
## PULO) e a camada (EscadasFrente/EscadasFundo) do lance em que esta pisando: andando num
## lance so gruda nos degraus da mesma camada (os lances podem se cruzar). null = qualquer uma.
var fino_ignora: int = 0
var fino_camada: TileMapLayer = null
var na_frente: bool = false  # z somado de Z_FRENTE_DA_ESCADA (pisando na EscadasFrente)

var _corpo: CorpoPato


func _init(corpo: CorpoPato) -> void:
	_corpo = corpo


## Mascara em (px, py). O GameMaker arredonda a posicao para pixels inteiros.
func mascara(px: float, py: float) -> Rect2:
	var rx := roundf(px)
	var ry := roundf(py)
	if _corpo.xscale >= 0:
		return Rect2(rx - 7.0, ry - 15.0, 15.0, 15.0)
	return Rect2(rx - 8.0, ry - 15.0, 15.0, 15.0)


func mascara_atual() -> Rect2:
	var pos := _corpo.posicao
	return mascara(pos.x, pos.y)


func place_meeting(px: float, py: float) -> bool:
	var r := mascara(px, py)
	if Solids.hits(solidos, r):
		return true
	return fino_conta() \
		and not Solids.fino_em(solidos, r, roundf(_corpo.posicao.y), fino_camada).is_empty()


## Algo firme (solido ou degrau fino) logo abaixo do pe.
func no_chao() -> bool:
	var pos := _corpo.posicao
	return place_meeting(pos.x, pos.y + 1.0)


## Os degraus finos so seguram quem esta caindo ou parado (subindo no pulo, atravessa) e nao
## enquanto desce atraves deles (BAIXO + PULO).
func fino_conta() -> bool:
	return _corpo.spdv >= 0.0 and fino_ignora <= 0


## Em pe so sobre degrau fino (nenhum solido embaixo)? Devolve o degrau ({} se nao).
func fino_sob_os_pes() -> Dictionary:
	if not fino_conta():
		return {}
	var pos := _corpo.posicao
	var r := mascara(pos.x, pos.y + 1.0)
	if Solids.hits(solidos, r):
		return {}
	return Solids.fino_em(solidos, r, roundf(pos.y), fino_camada)


## Um quadro a menos ignorando os degraus finos.
func contar_quadro() -> void:
	if fino_ignora > 0:
		fino_ignora -= 1


## Desce atraves do degrau fino (BAIXO + PULO): ignora os finos por 'quadros'.
func descer_pelo_fino(quadros: int) -> void:
	fino_ignora = quadros
	fino_camada = null


## Lembra a camada do lance em que pisa; no ar, num patamar ou no chao normal volta a aceitar
## qualquer camada.
func atualiza_camada_fino() -> void:
	var degrau := fino_sob_os_pes()
	if not degrau.is_empty() and int(degrau["rampa"]) != 0:
		fino_camada = degrau["camada"]
	else:
		fino_camada = null
	# no ar continua como estava (pulando no lance da frente ele nao "pisca" para tras dele)
	if not degrau.is_empty() or no_chao():
		poe_na_frente(fino_camada != null and fino_camada.name == &"EscadasFrente")


func poe_na_frente(v: bool) -> void:
	if v == na_frente:
		return
	na_frente = v
	_corpo.z_do_pato += Z_FRENTE_DA_ESCADA if v else -Z_FRENTE_DA_ESCADA


## Reapareceu no checkpoint: volta a pisar em qualquer degrau, atras das escadas.
func esquecer_degraus() -> void:
	fino_ignora = 0
	fino_camada = null
	poe_na_frente(false)


## Vira o pato para d (1/-1). A mascara nao e simetrica (1 px a mais de um lado): virando
## encostado numa parede ela entraria 1 px nela, entao o pato se afasta esse pixel.
func virar(d: int) -> void:
	if d == 0 or d == _corpo.xscale:
		return
	var pos := _corpo.posicao
	var ja_sobrepunha := place_meeting(pos.x, pos.y)
	_corpo.xscale = d
	if not ja_sobrepunha and place_meeting(pos.x, pos.y):
		_corpo.posicao.x -= d
