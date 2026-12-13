class_name MaquinaEscrever
extends RefCounted
## Ritmo do texto letra a letra das caixas (falas, placas, legendas, cutscenes) e de quando o
## "blip" das letras toca (o som em si e o BlipLetras).

## Velocidade da maquina de escrever (letras por segundo) e de quantas em quantas letras toca
## o blip.
const LETRAS_POR_SEG := 45.0
const BLIP_A_CADA := 2


## Letras que a maquina de escrever conta (sem as quebras de linha).
static func total_letras(linhas: PackedStringArray) -> int:
	var n := 0
	for l: String in linhas:
		n += l.length()
	return n


## A letra 'i' (contando de 0, sem as quebras) e um espaco? (o blip nao toca nos espacos)
static func eh_espaco(linhas: PackedStringArray, i: int) -> bool:
	for l: String in linhas:
		if i < l.length():
			return l[i] == " "
		i -= l.length()
	return true
