class_name OlharPato
extends RefCounted
## Parado no chao segurando CIMA ou BAIXO o pato olha; segurando um pouco, a camera vai junto
## (camera.gd soma Game.sala.camera_olhar ao enquadramento).

## Quadros segurando CIMA/BAIXO parado no chao antes de a camera deslizar, e quantos px ela
## mostra a mais acima/abaixo.
const OLHAR_ESPERA := 24
const OLHAR_PX := 64.0

## Olhando: -1 cima, 1 baixo, 0 nao; e ha quantos quadros segura a mesma direcao.
var olhar_dir: int = 0
var olhar_quadros: int = 0

var _entrada: EntradaPato
var _sala: SalaAtual
var _listar_grupo: Callable  # (grupo: StringName) -> Array[Node]


func _init(entrada: EntradaPato, sala: SalaAtual, listar_grupo: Callable) -> void:
	_entrada = entrada
	_sala = sala
	_listar_grupo = listar_grupo


## Direcao pedida neste quadro (-1, 1 ou 0); pode_olhar = parado no chao, fora d'agua e do cipo.
func direcao_pedida(pode_olhar: bool) -> int:
	if not pode_olhar:
		return 0
	var cima := _entrada.cima
	if cima and _perto_de_falante():
		cima = false  # perto de um animal, CIMA conversa (animal.gd) em vez de olhar
	if cima == _entrada.baixo:
		return 0
	return -1 if cima else 1


## Conta ha quanto tempo olha para o mesmo lado e move a camera depois da espera.
func atualizar(olhar: int) -> void:
	if olhar == 0:
		olhar_quadros = 0
	elif olhar == olhar_dir:
		olhar_quadros += 1
	else:
		olhar_quadros = 1
	olhar_dir = olhar
	_sala.camera_olhar = OLHAR_PX * olhar if olhar_quadros >= OLHAR_ESPERA else 0.0


## Machucado, morrendo ou andando sozinho: sem olhar e com a camera no lugar.
func zerar() -> void:
	olhar_dir = 0
	olhar_quadros = 0
	_sala.camera_olhar = 0.0


func _perto_de_falante() -> bool:
	for falante: Node in _listar_grupo.call(&"falante"):
		if falante.get("perto"):
			return true
	for placa: Node in _listar_grupo.call(&"placa_leitura"):
		if placa.get("perto"):
			return true  # perto de uma placa, CIMA abre/fecha o texto (dica.gd) em vez de olhar
	return false
