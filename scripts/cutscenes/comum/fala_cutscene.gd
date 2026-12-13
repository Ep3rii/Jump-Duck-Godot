class_name FalaCutscene
extends RefCounted
## Uma legenda do roteiro de uma cutscene (uma linha da tabela de falas): aparece de 'inicio' a
## 'fim' (s) na cor 'cor', desbotando para dentro ate 'entrada_ate' e para fora de 'saida_de' a
## 'saida_ate' (o padrao e entrar e sair em meio segundo, terminando no fim).

var inicio: float
var fim: float
var texto: String
var cor: Color
var entrada_ate: float
var saida_de: float
var saida_ate: float


func _init(de: float, ate: float, fala: String, cor_do_texto: Color, entrada: float = 0.5,
		saida: float = 0.5) -> void:
	inicio = de
	fim = ate
	texto = fala
	cor = cor_do_texto
	entrada_ate = de + entrada
	saida_de = ate - saida
	saida_ate = ate


## Para a fala que some antes do proprio fim (a caixa sai antes da proxima entrar).
func com_saida(de: float, ate: float) -> FalaCutscene:
	saida_de = de
	saida_ate = ate
	return self
