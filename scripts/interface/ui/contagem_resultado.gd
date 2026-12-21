class_name ContagemResultado
extends RefCounted
## Ritmo da tela VOCE CONSEGUIU! (pedido 2026-12-21): tempo, flores e pontos aparecem um de cada
## vez, com os pontos contando do zero, e so depois as estrelas acendem. Contas puras sobre os ms
## desde que a tela abriu; os botoes funcionam desde o comeco, entao ninguem precisa esperar.

const ESPERA_MS := 300
const LINHA_MS := 550
const CONTANDO_MS := 400
const LINHAS := 3
const ESTRELAS_MS := ESPERA_MS + LINHA_MS * LINHAS
const ENTRE_ESTRELAS_MS := 350


static func linha_visivel(linha: int, ms: int) -> bool:
	return ms >= ESPERA_MS + LINHA_MS * linha


## Valor mostrado agora na linha (0 .. valor).
static func valor(linha: int, valor_final: int, ms: int) -> int:
	var k := clampf(float(ms - ESPERA_MS - LINHA_MS * linha) / CONTANDO_MS, 0.0, 1.0)
	return roundi(valor_final * k)


## Ms desde que a estrela 's' comecou a acender (negativo = ainda apagada).
static func tempo_da_estrela(s: int, ms: int) -> int:
	return ms - ESTRELAS_MS - ENTRE_ESTRELAS_MS * s


static func terminou(estrelas: int, ms: int) -> bool:
	return tempo_da_estrela(estrelas, ms) >= 0
