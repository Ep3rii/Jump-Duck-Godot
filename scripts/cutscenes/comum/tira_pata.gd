class_name TiraPata
extends RefCounted
## A Pata das cutscenes: pata.png (tools/arte/revisao_08_cutscene.py), quadros de 16 px em blocos
## de 16: parada, andando, feliz, agarrada (pendurada pelas costas), recebe (abraca a flor ou o
## buque) e pulo. A tira antiga tinha so 48 quadros (parada, andando, feliz).

const Sprites := preload("res://scripts/nucleo/sprites.gd")

const ARTE := "pata"
const QUADRO := 16
const PARADA := 0
const ANDANDO := 16
const FELIZ := 32
const AGARRADA := 48
const RECEBE := 64
const PULO := 80
const QUADROS_TIRA_NOVA := 96
const PIVO := Vector2(8, 15)  # pes da Pata no quadro (como o pato)
## Agarrada pelo Rei Gaviao: desenhada com o pivo no ponto de agarre (o alto das costas).
const PIVO_AGARRADA := Vector2(5, 6)


static func n_quadros() -> int:
	return int(Sprites.art(ARTE).get_width() / QUADRO)


## Tira de revisao_08_cutscene.py (com agarrada, recebe e pulo).
static func tira_nova() -> bool:
	return n_quadros() >= QUADROS_TIRA_NOVA


## Recebendo o presente ha 'segundos': abraca (0..15 uma vez) e balanca abracada (8..15 em laco).
static func quadro_recebe(segundos: float) -> int:
	var r := int(segundos * 16.0)
	return RECEBE + (r if r < 16 else 8 + (r - 16) % 8)
