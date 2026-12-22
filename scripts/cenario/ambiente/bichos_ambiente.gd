class_name BichosAmbiente
extends RefCounted
## Bichinhos do Ambiente: borboletas (fazenda), libelulas (lago), vaga-lumes (brejo) ou poeira
## flutuando na luz (torre). Cada um voa perto da camera, so no ar; quem sai da vista entra de
## novo num lugar de ar perto dela. Na fase de transicao (fase 2: fazenda -> brejo) cada bicho
## nasce conforme o chao embaixo dele (vaga-lume sobre o brejo).

## Indices de cada bicho em 'lista'.
const POS := 0
const VEL := 1
const FASE := 2
const SENTIDO := 3
const TIPO := 4
## Quanto a fase de cada bicho anda por quadro e quanto a dos vizinhos difere.
const PASSO_FASE := 0.05
const FASE_ENTRE_BICHOS := 1.7
## Margem da vista em que o bicho ainda conta como perto da camera.
const MARGEM_VISTA := 60.0
const TENTATIVAS_NO_AR := 8
## Salt do hash que divide a grama umida entre vaga-lume e o bicho da fase.
const SAL_UMIDA := 5

## [posicao, velocidade, fase, sentido (1 ou -1), tipo do bicho (TipoAmbiente.Tipo)].
var lista: Array[Array] = []

var _tipo_fase: TipoAmbiente.Tipo
var _mapa: MapaSolidoAmbiente


func _init(tipo_fase: TipoAmbiente.Tipo, quantos: int, mapa: MapaSolidoAmbiente) -> void:
	_tipo_fase = tipo_fase
	_mapa = mapa
	for i in quantos:
		lista.append([MapaSolidoAmbiente.FORA, Vector2.ZERO, i * FASE_ENTRE_BICHOS, 1.0, tipo_fase])


## Todos nascem de novo (depois de ler o chao: agora as regioes do chao sao conhecidas).
func reiniciar() -> void:
	for b in lista:
		b[POS] = MapaSolidoAmbiente.FORA


## Tipo do bicho que nasce em p: na fazenda/lago, sobre o brejo vira vaga-lume (na grama umida,
## metade, pelo ponto onde nasce); fora disso, o tipo da fase.
func tipo_em(p: Vector2) -> TipoAmbiente.Tipo:
	if _tipo_fase == TipoAmbiente.Tipo.TORRE or _tipo_fase == TipoAmbiente.Tipo.BREJO:
		return _tipo_fase
	if not _mapa.tem_regiao_de_brejo():
		return _tipo_fase
	var c := TipoAmbiente.celula_do_ponto(p)
	var chao := _mapa.chao_da_coluna(c.x)
	var umida_de_brejo := chao == TipoAmbiente.Chao.UMIDA and TipoAmbiente.hash_celula(c, SAL_UMIDA) % 2 == 0
	if chao == TipoAmbiente.Chao.BREJO or umida_de_brejo:
		return TipoAmbiente.Tipo.BREJO
	return _tipo_fase


func atualizar(vista: Rect2) -> void:
	for b in lista:
		b[FASE] += PASSO_FASE
		_atualiza_bicho(b, vista)


## Fora da vista, o bicho volta perto da camera (num lugar de ar, com o tipo de la); depois voa.
func _atualiza_bicho(b: Array, vista: Rect2) -> void:
	var pos: Vector2 = b[POS]
	if not vista.grow(MARGEM_VISTA).has_point(pos):
		pos = _lugar_no_ar(vista, b[FASE])
		b[POS] = pos
		if pos.x < -9999.0:
			return
		b[TIPO] = tipo_em(pos)
	_voar(b, pos)


## Entra de novo perto da camera, so num lugar de ar (ate TENTATIVAS_NO_AR); FORA se nao achar.
func _lugar_no_ar(vista: Rect2, fase: float) -> Vector2:
	for k in TENTATIVAS_NO_AR:
		var q := fase + k * 0.37
		var cand := vista.position + Vector2(fposmod(q * 97.0, vista.size.x),
			30.0 + fposmod(q * 53.0, vista.size.y - 60.0))
		if _mapa.no_ar(cand):
			return cand
	return MapaSolidoAmbiente.FORA


func _voar(b: Array, pos: Vector2) -> void:
	var vel := _velocidade(b[FASE], b[TIPO]) * float(b[SENTIDO])
	var nova := pos + vel
	if _mapa.barrado(nova):
		# bateu na terra (ou na boca da toca): fica onde esta e volta pelo outro lado
		b[SENTIDO] = -float(b[SENTIDO])
		nova = pos
	b[VEL] = vel
	b[POS] = nova


static func _velocidade(t: float, bicho: TipoAmbiente.Tipo) -> Vector2:
	var vel := Vector2(cos(t * 0.7) * 0.5 + sin(t * 1.9) * 0.3, sin(t * 1.3) * 0.35)
	if bicho == TipoAmbiente.Tipo.TORRE:
		return vel * 0.25
	if bicho == TipoAmbiente.Tipo.LAGO:
		return Vector2(cos(t * 0.5) * 1.2, sin(t * 2.3) * 0.4)
	if bicho == TipoAmbiente.Tipo.BREJO:
		return vel * 0.4  # vaga-lume: paira devagar
	return vel
