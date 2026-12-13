class_name FilaLegendas
extends RefCounted
## Fila de legendas e falas da caixa de texto (ui.gd desenha a da vez, no alto da tela).
## Cada item: {texto, corpo, nome, fala, espera, dur_ms, ini_ms, fim_ms, letras}.
## Avisos (fala = false) passam sozinhos por tempo. Falas de personagem (fala = true) esperam o
## jogador apertar PULO/ENTER (espera = true); quem congela a fase enquanto isso e o estado do
## jogo (EstadoJogo.atualizar_dialogo, avisado a cada mudanca da fila).
## Modulo do autoload Game (Game.legendas.fila): fases, cutscenes e chefes poem falas; ui.gd desenha.

const CaixaTexto := preload("res://scripts/interface/caixa_texto.gd")

## Largura maxima (px) do texto dentro da caixa das legendas (ui.gd usa a mesma).
const LEGENDA_LARGURA := 264.0
## "NOME: texto" so vira aba de nome se o nome tiver ate isto de letras (e for maiusculo).
const NOME_MAX_LETRAS := 16
## Fim "infinito" de uma fala que espera o jogador (ela nao sai por tempo).
const FIM_SEM_PRAZO := 1 << 50
## Uma fala que espera devolve 1 quadro: quem conta o tempo da fala so volta a contar quando a
## ultima fala for dispensada.
const QUADRO_S := 1.0 / 60.0

## Legendas e falas na ordem em que aparecem (a da vez e a primeira).
var fila: Array = []
## Relogio das legendas (ms): anda com o jogo e para na pausa (fim_ms e medido nele).
var legenda_ms := 0.0
## true: as falas de personagem passam sozinhas por tempo, como os avisos (era assim antes da
## caixa de texto nova; os testes que nao apertam teclas podem ligar).
var falas_automaticas := false

var _tocar_blip: Callable  # (grave: bool) -> void
var _tocar_sfx: Callable  # (nome: String) -> void
var _estado: EstadoJogo


func _init(tocar_blip: Callable, tocar_sfx: Callable, estado: EstadoJogo) -> void:
	_tocar_blip = tocar_blip
	_tocar_sfx = tocar_sfx
	_estado = estado


## Poe textos na fila, um depois do outro. "NOME: texto" vira a aba com o nome de quem fala (os
## textos seguintes da mesma chamada herdam o nome). Fala: devolve QUADRO_S (ou passa sozinha com
## falas_automaticas). Aviso: cada um fica 'segundos' na tela; devolve o total de segundos da
## fila nova (ate o ultimo texto sair).
func legendar(textos: Array, segundos := 2.6, fala := true) -> float:
	var restante := _enfileirar(textos, segundos, fala)
	_estado.atualizar_dialogo(primeira_espera())
	return restante


func _enfileirar(textos: Array, segundos: float, fala: bool) -> float:
	var espera := fala and not falas_automaticas
	var nome := ""
	for tx: String in textos:
		var corpo := tx
		var sep := tx.find(": ")
		if sep > 0 and sep <= NOME_MAX_LETRAS and tx.left(sep) == tx.left(sep).to_upper():
			nome = tx.left(sep)
			corpo = tx.substr(sep + 2)
		fila.append({"texto": tx, "corpo": corpo, "nome": nome, "fala": fala, "espera": espera,
			"dur_ms": int(segundos * 1000.0), "ini_ms": -1, "fim_ms": 0, "letras": 0.0})
	_recalcular()
	if espera:
		return QUADRO_S
	if fila.is_empty():
		return 0.0
	return maxf(0.0, (float(fila[-1]["fim_ms"]) - legenda_ms) / 1000.0)


## Legenda da vez ({} = nenhuma). Os avisos vencidos saem da fila.
func atual() -> Dictionary:
	var agora := int(legenda_ms)
	while not fila.is_empty() and not fila[0]["espera"] \
			and int(fila[0]["fim_ms"]) <= agora:
		var fim := int(fila[0]["fim_ms"])
		fila.pop_front()
		if not fila.is_empty():
			# o da vez comeca quando o anterior acabou (sem acumular atraso de quadro)
			fila[0]["ini_ms"] = fim
			_recalcular()
	return {} if fila.is_empty() else fila[0]


## A primeira da fila e uma fala esperando o jogador.
func primeira_espera() -> bool:
	return not fila.is_empty() and fila[0]["espera"]


## Apertou PULO/ENTER (ou o teste chamou): a fala da vez aparece inteira; se ja estava inteira,
## passa para a proxima (avisos tambem podem ser passados assim).
func avancar() -> void:
	if not _tirar_a_da_vez():
		return
	_tocar_sfx.call("select")
	_estado.atualizar_dialogo(primeira_espera())


## Passa todas as falas e avisos da fila de uma vez (testes).
func pular_todas() -> void:
	limpar()
	_estado.atualizar_dialogo(primeira_espera())


## A fala da vez aparece inteira; se ja estava inteira, sai da fila. Devolve true se saiu.
func _tirar_a_da_vez() -> bool:
	if fila.is_empty():
		return false
	var l: Dictionary = fila[0]
	var total := CaixaTexto.total_letras(linhas(l))
	if float(l["letras"]) < total:
		l["letras"] = float(total)
		return false
	fila.pop_front()
	if not fila.is_empty():
		fila[0]["ini_ms"] = int(legenda_ms)
	_recalcular()
	return true


## Esvazia a fila sem avisar (o comeco de fase ja solta o congelamento por conta propria).
func limpar() -> void:
	fila.clear()


## Linhas da legenda como ui.gd as desenha (o mesmo corte de linha da caixa).
func linhas(l: Dictionary) -> PackedStringArray:
	return CaixaTexto.quebra(String(l.get("corpo", l.get("texto", ""))), LEGENDA_LARGURA)


## Quadro de fisica do Game. O relogio das legendas corre nos menus, nas cutscenes e jogando;
## para na pausa e no fade (fala congelada com a pausa aberta em CONFIGURACOES/CONTROLES: o
## relogio tambem para). apertou_avancar: PULO/ENTER neste quadro (sem o START, que so pausa).
func passo_do_quadro(delta: float, arvore_pausada: bool, apertou_avancar: bool) -> void:
	var congelada := _estado.dialogo_congelado
	var menu_da_pausa := _estado.in_level and congelada and _estado.game_state != "playing"
	if _estado.game_state == "pause" or menu_da_pausa or (arvore_pausada and not congelada):
		return
	var l := passo(delta, _estado.in_level)
	if l.is_empty() or not l["espera"]:
		return
	if apertou_avancar and not _estado.transitioning \
			and _estado.game_state in ["playing", "cutscene"]:
		avancar()


## Anda o relogio e a maquina de escrever da legenda da vez. em_fase = false: uma fala que ficou
## para tras (saiu da fase) vira aviso e passa sozinha. Devolve a legenda da vez ({} = nenhuma).
func passo(delta: float, em_fase: bool) -> Dictionary:
	var l := _passo_da_vez(delta, em_fase)
	_estado.atualizar_dialogo(primeira_espera())
	return l


func _passo_da_vez(delta: float, em_fase: bool) -> Dictionary:
	legenda_ms += delta * 1000.0
	var l := atual()
	if l.is_empty():
		return l
	if l["espera"] and not em_fase:
		l["espera"] = false
		_recalcular()
	var linhas_da_vez := linhas(l)
	var total := CaixaTexto.total_letras(linhas_da_vez)
	var antes := int(l["letras"])
	if antes >= total:
		return l
	l["letras"] = minf(float(total), float(l["letras"]) + delta * CaixaTexto.LETRAS_POR_SEG)
	_blip_das_letras_novas(linhas_da_vez, antes, int(l["letras"]), String(l["nome"]))
	return l


## Um blip a cada BLIP_A_CADA letras novas (espacos nao contam); grave quando o Rei fala.
func _blip_das_letras_novas(linhas_da_vez: PackedStringArray, antes: int, depois: int,
		nome: String) -> void:
	for k in range(antes, depois):
		if k % CaixaTexto.BLIP_A_CADA == 0 and not CaixaTexto.eh_espaco(linhas_da_vez, k):
			_tocar_blip.call(nome.begins_with("REI"))
			return


## Encadeia os tempos: o da vez comeca em ini_ms (ou agora); cada aviso termina dur_ms depois
## do anterior; uma fala que espera o jogador nao tem fim marcado (e o que vem depois dela so
## ganha tempo quando ela sair).
func _recalcular() -> void:
	if fila.is_empty():
		return
	var primeira: Dictionary = fila[0]
	if int(primeira["ini_ms"]) < 0:
		primeira["ini_ms"] = int(legenda_ms)
	var t := float(primeira["ini_ms"])
	var parado := false
	for l: Dictionary in fila:
		if parado or l["espera"]:
			parado = true
			l["fim_ms"] = FIM_SEM_PRAZO
			continue
		t += float(l["dur_ms"])
		l["fim_ms"] = int(t)
