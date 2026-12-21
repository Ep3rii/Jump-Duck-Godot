extends RefCounted
## Quanto do tema seguinte ja aparece (paisagem que muda perto da placa de saida), em 16 degraus:
## o quadriculado do PixelFx.material_dither tem 16, entao cada pixel e de um fundo ou do outro.
## A mudanca comeca a 'transicao' px da placa, mas nunca antes de o pato sair do ponto inicial:
## em sala pequena (ou vertical, com a placa perto em linha reta) o alcance encolhe para 85% da
## distancia do meio da tela no comeco ate a placa, e a fase sempre comeca no proprio tema.

const CameraJogo := preload("res://scripts/nucleo/camera.gd")

## Abaixo desta distancia (px do meio da tela ate a placa) o tema seguinte ja esta inteiro.
const TRANSICAO_PERTO := 96.0
const DEGRAUS := 16.0
const FRACAO_DO_COMECO := 0.85

## Alcance da transicao nesta fase (px; < 0 = ainda nao medido).
var _alcance := -1.0


func tem_alcance() -> bool:
	return _alcance >= 0.0


## Mede o alcance uma vez: 'transicao' da cena, encolhido pela distancia do comeco ate a placa.
func medir_alcance(transicao: float, distancia_do_comeco: float) -> void:
	_alcance = maxf(TRANSICAO_PERTO + 32.0, minf(transicao, distancia_do_comeco * FRACAO_DO_COMECO))


## 0..1 agora, com a placa de saida em 'placa' e o pato tendo comecado em 'inicio'.
func progresso_ate(placa: Vector2, inicio: Vector2, transicao: float, sala: SalaAtual) -> float:
	var tela: Vector2 = CameraJogo.view_size()
	var tamanho := Vector2(sala.room_width, sala.room_height)
	var ajuste := Vector2(0.0, sala.camera_offset_y)
	var alvo := meio_da_tela_em(placa + ajuste, tela, tamanho)
	if not tem_alcance():
		# meio da tela no comeco (a camera centra o pato, presa nos limites da sala)
		medir_alcance(transicao, meio_da_tela_em(inicio + ajuste, tela, tamanho).distance_to(alvo))
	return progresso((sala.cam_pos + sala.view_size * 0.5).distance_to(alvo))


## 0..1 em degraus de 1/16 com o meio da tela a 'distancia' px da placa.
func progresso(distancia: float) -> float:
	var k := clampf((_alcance - distancia) / maxf(1.0, _alcance - TRANSICAO_PERTO), 0.0, 1.0)
	return floorf(k * DEGRAUS) / DEGRAUS


## Meio da tela com a camera centrada em p, presa nos limites da sala. A placa costuma ficar perto
## da borda da sala, onde a camera para: mede-se ate o ponto mais perto dela aonde o meio da tela
## chega (assim, parado na placa, a paisagem ja mudou toda).
static func meio_da_tela_em(p: Vector2, tela: Vector2, sala: Vector2) -> Vector2:
	var cx := clampf(p.x - tela.x * 0.5, 0.0, maxf(0.0, sala.x - tela.x))
	var cy := clampf(p.y - tela.y * 0.5, 0.0, maxf(0.0, sala.y - tela.y))
	return Vector2(cx, cy) + tela * 0.5
