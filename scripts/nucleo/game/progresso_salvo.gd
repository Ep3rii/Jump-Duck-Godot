class_name ProgressoSalvo
extends RefCounted
## Progresso salvo do jogador (user://jump_duck_save.cfg): fases liberadas, recordes e flores de
## cada fase, chave do Rei, fim visto. Le, grava, migra saves antigos e registra resultados.
## O formato do arquivo (secao "progress") nao pode mudar: saves de jogadores dependem dele.
## Modulo do autoload Game (Game.progresso); recebe a lista de fases (o indice de cada uma).

## Versao do save (progress/versao). 2 = depois da reforma da torre, 3 = escadas de degraus
## finos, 4 = fazenda longa, brejo, escadas vai-e-volta e portao do topo, 5 = pulo mais baixo,
## checkpoints invisiveis, jacare da mordida presa e torre redecorada, 6 = jacare das fases de
## vida, porta do topo e terraco aberto, 7 = fazenda mais curta, 8 = caminho longo,
## 9 = brejo longo,
## 10 = caminho ate o jacare, 11 = corredor do rei longo, 12 = sala do trono longa,
## 13 = escadaria longa, 14 = sala do trono alongada,
## 15 = corredor do rei alongado, 16 = jacare gigante alongado,
## 18 = caminho alongado, 19 = vento forte refeito,
## 20 = poco alto refeito, 21 = topo da torre refeito (ver _migrar).
const SAVE_VERSAO := 21
## Fases cujo conteudo mudou em cada versao do save: recordes e flores antigos nao valem mais.
## Versao 2 (reforma da torre): fase4, fase5 e fase_final reconstruidas. Versao 3: a escadaria
## (fase6) e o vento forte (fase7) refeitas com escadas de degraus finos. Versao 4: a fazenda
## bem mais longa, o caminho e o brejo (fase1..fase3), as escadas vai-e-volta (fase6, fase7) e o
## portao do topo (fase8 e fase_final). Versao 5: o pulo mais baixo refez os paredoes da fazenda
## e do caminho, a arena do jacare ganhou a mordida presa no tronco, a torre comeca no brejo e
## ganhou decoracao, e o portao do topo e a arena final mudaram (so o brejo, fase2, ficou igual).
## Versao 6: arena do jacare maior com as fases de vida (fase3), a porta trancada no fim do poco
## (fase8) e o terraco a ceu aberto com a arena aberta do Rei (fase_final). Versao 7: a fazenda
## ficou um terco mais curta, sem os trechos que repetiam licao (tutorial). Versao 8: o caminho
## (fase1) refeito, tres vezes mais longo. Versao 9: o brejo (fase2) refeito, com aldeia e canal.
## Versao 10: o caminho ate a arena do jacare (fase3). Versao 11: o corredor do rei (fase4) em
## quatro trechos. Versao 12: a sala do trono (fase5), com banquete, adega, claustro e antessala.
## Versao 13: a escadaria (fase6), com contrapesos, relogio e campanario.
## Versao 14: a sala do trono (fase5) em andares, com a adega em ziguezague e os tanques do claustro.
## Versao 15: o corredor do rei (fase4) com porao, biblioteca em andares e lustres de ida e volta.
## Versao 16: o caminho ate o jacare (fase3) com a cacada nos juncos, o aqueduto em dois niveis e a estacada.
## Versao 17: o brejo (fase2) com os tuneis de bolhas, a canoa e o braco fundo do canal.
## Versao 18: o caminho (fase1) com a carroca, a toca das raposas, as tabuas que balancam e a lama.
## Versao 19: o vento forte (fase7) com as venezianas, a muralha, os cestos e a chamine.
## Versao 20: o poco alto (fase8) com a agua que sobe, os baldes, a roda d'agua e a cheia.
## Versao 21: o topo da torre (fase_final) com as gaiolas, os telhados, o viveiro e a revoada.
const FASES_REFEITAS := {2: ["fase4", "fase5", "fase_final"], 3: ["fase6", "fase7"],
	4: ["tutorial", "fase1", "fase2", "fase3", "fase6", "fase7", "fase8", "fase_final"],
	5: ["tutorial", "fase1", "fase3", "fase4", "fase5", "fase6", "fase7", "fase8", "fase_final"],
	6: ["fase3", "fase8", "fase_final"], 7: ["tutorial"], 8: ["fase1"], 9: ["fase2"], 10: ["fase3"], 11: ["fase4"], 12: ["fase5"], 13: ["fase6"], 14: ["fase5"], 15: ["fase4"],
	16: ["fase3"], 17: ["fase2"], 18: ["fase1"], 19: ["fase7"], 20: ["fase8"], 21: ["fase_final"]}
const SECAO := "progress"

## Caminho do arquivo (variavel para os testes usarem um arquivo proprio).
var save_path: String = "user://jump_duck_save.cfg"
var unlocked_count: int = 1  # quantas fases (na ordem de Game.fases.lista) estao liberadas
var best: Dictionary = {}  # id da fase -> {score, stars, time, flores, flores_total}
## Ja terminou a aventura (viu a cutscene final): libera FASES no menu principal.
var zerado: bool = false
## Chave dourada do Rei (cai na Sala do Trono depois do duelo; libera a saida dela).
## Fica no save: jogando o topo pelo menu FASES ela ja esta com o pato.
var chave_rei: bool = false
## Penas douradas secretas pegas (id da fase -> true); com todas, o pato ganha um chapeu.
var penas: Dictionary = {}
## Bichos ja encontrados (id de BichosAlbum -> true), para o ALBUM DO PATO.
var bichos: Dictionary = {}
## Chapeu escolhido no album ("" = nenhum); ver chapeu_vestido().
var chapeu: String = ""
## Ja venceu a ultima fase: o mapa oferece VER O FINAL.
var final_concluido: bool = false

var _fases: ListaFases


func _init(fases: ListaFases) -> void:
	_fases = fases


func tem_pena(id: String) -> bool:
	return penas.has(id)


## Pena dourada da fase 'id' pega: grava. Devolve true se ela ainda nao tinha sido pega.
func registrar_pena(id: String) -> bool:
	if id.is_empty() or penas.has(id):
		return false
	var antes := chapeus_ganhos()
	penas[id] = true
	_vestir_chapeu_novo(antes)
	salvar()
	return true


func registrar_bicho(id: String) -> void:
	if id.is_empty() or bichos.has(id):
		return
	bichos[id] = true
	salvar()


func chapeus_ganhos() -> Array[String]:
	return Chapeus.ganhos(_fases.lista, penas, best)


func tem_chapeu(id: String) -> bool:
	return id in chapeus_ganhos()


## O chapeu que o pato usa agora ("" = nenhum, ou o escolhido ainda nao foi ganho).
func chapeu_vestido() -> String:
	return chapeu if tem_chapeu(chapeu) else ""


## Escolha do album; "" tira o chapeu. Devolve false se ele ainda nao foi ganho.
func vestir_chapeu(id: String) -> bool:
	if not id.is_empty() and not tem_chapeu(id):
		return false
	chapeu = id
	salvar()
	return true


## Chapeu que nao estava em 'antes': ja sai vestido. Devolve o id ("" = nenhum novo).
func _vestir_chapeu_novo(antes: Array[String]) -> String:
	for id in chapeus_ganhos():
		if not id in antes:
			chapeu = id
			return id
	return ""


func tem_progresso() -> bool:
	return unlocked_count > 1 or not best.is_empty()


func fase_liberada(indice: int) -> bool:
	return indice < unlocked_count


## Indice da fase mais adiante ja liberada: onde o mapa abre.
func fase_atual() -> int:
	return clampi(unlocked_count - 1, 0, maxi(0, _fases.lista.size() - 1))


## Flores colhidas (melhor de cada fase) e o total delas no jogo (buque da cutscene final).
func flores_colhidas() -> Vector2i:
	return Pontuacao.flores_colhidas(_fases.lista, best)


## Volta ao comeco (sem gravar).
func zerar() -> void:
	unlocked_count = 1
	best = {}
	zerado = false
	chave_rei = false
	penas = {}
	bichos = {}
	chapeu = ""
	final_concluido = false


## NOVO JOGO confirmado: apaga fases liberadas, recordes, flores e o "zerado".
func apagar() -> void:
	zerar()
	salvar()


## Le o save (sem arquivo: comeco do jogo). Saves antigos sao migrados e regravados.
func carregar() -> void:
	zerar()
	var total_fases := _fases.lista.size()
	var indice_trono := _fases.indice("fase5")
	var cfg := ConfigFile.new()
	if ArquivoCfg.carregar(cfg, save_path) != OK:
		return
	unlocked_count = clampi(int(cfg.get_value(SECAO, "unlocked", 1)), 1, total_fases)
	zerado = bool(cfg.get_value(SECAO, "zerado", false))
	# quem ja passou da Sala do Trono sempre tem a chave: sem ela a porta do topo travaria a fase 9
	chave_rei = bool(cfg.get_value(SECAO, "chave_rei", false)) \
		or (indice_trono >= 0 and unlocked_count > indice_trono + 1)
	final_concluido = bool(cfg.get_value(SECAO, "final_concluido", false))
	var penas_salvas: Variant = cfg.get_value(SECAO, "penas", {})
	if penas_salvas is Dictionary:
		penas = penas_salvas
	_ler_bichos(cfg.get_value(SECAO, "bichos", {}))
	var saved: Variant = cfg.get_value(SECAO, "best", {})
	if saved is Dictionary:
		best = saved
	# save de antes do album: quem ja tinha todas as penas continua com o chapeu na cabeca
	var chapeu_padrao := Chapeus.EXPLORADOR if tem_chapeu(Chapeus.EXPLORADOR) else ""
	chapeu = String(cfg.get_value(SECAO, "chapeu", chapeu_padrao))
	var versao := int(cfg.get_value(SECAO, "versao", 1))
	if versao < SAVE_VERSAO:
		_migrar(versao)


## So os que ainda existem: a aguia saiu do jogo e deixaria o album com "14 DE 13".
func _ler_bichos(salvos: Variant) -> void:
	if not salvos is Dictionary:
		return
	for id: String in BichosAlbum.IDS:
		if salvos.has(id):
			bichos[id] = true


func salvar() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value(SECAO, "versao", SAVE_VERSAO)
	cfg.set_value(SECAO, "unlocked", unlocked_count)
	cfg.set_value(SECAO, "best", best)
	cfg.set_value(SECAO, "zerado", zerado)
	cfg.set_value(SECAO, "chave_rei", chave_rei)
	cfg.set_value(SECAO, "penas", penas)
	cfg.set_value(SECAO, "bichos", bichos)
	cfg.set_value(SECAO, "chapeu", chapeu)
	cfg.set_value(SECAO, "final_concluido", final_concluido)
	ArquivoCfg.gravar(cfg, save_path)


## Guarda o resultado de uma fase da lista e grava. 'resultado' e a entrada de
## Pontuacao.resultado_fase (mais "ileso": sem perder coracao) e recebe "chapeu_novo", o chapeu
## ganho com ele. Devolve true se foi recorde. Laboratorio / cena fora da lista: nao
## salva nada (e nao e recorde).
func registrar_resultado(resultado: Dictionary) -> bool:
	var id: String = resultado["level_name"]
	var indice := _fases.indice(id)
	if indice < 0:
		return false
	var chapeus_antes := chapeus_ganhos()
	var score: int = resultado["score"]
	var prev: Dictionary = best.get(id, {})
	var recorde := prev.is_empty() or score > int(prev.get("score", 0))
	if recorde:
		best[id] = {"score": score, "stars": Pontuacao.stars_for(score)}
	# flores: o melhor de cada fase fica guardado a parte (vale para o buque da cutscene final)
	var reg: Dictionary = best.get(id, {})
	var flores_total: int = resultado["collectible_total"]
	# (nunca mais flores que as da fase: a fase pode ter mudado desde o recorde)
	reg["flores"] = mini(maxi(int(prev.get("flores", 0)), int(resultado["collectibles"])),
		flores_total)
	reg["flores_total"] = flores_total
	# o melhor tempo tambem nao depende do recorde: ate o tempo-alvo os pontos sao iguais
	var tempo: float = resultado["time_seconds"]
	reg["time"] = minf(float(prev.get("time", tempo)), tempo)
	# medalha de tempo: uma vez ganha, fica (como as flores, a parte do recorde de pontos)
	reg["medalha"] = bool(prev.get("medalha", false)) or bool(resultado.get("medalha", false))
	reg["ileso"] = bool(prev.get("ileso", false)) or bool(resultado.get("ileso", false))
	best[id] = reg
	resultado["chapeu_novo"] = _vestir_chapeu_novo(chapeus_antes)
	if id == ListaFases.FASE_FINAL:
		final_concluido = true
	unlocked_count = clampi(maxi(unlocked_count, indice + 2), 1, _fases.lista.size())
	salvar()
	return recorde


## Save de uma versao antiga: os recordes/flores das fases que mudaram depois dela
## (FASES_REFEITAS) sao descartados.
func _migrar(versao: int) -> void:
	for v: int in FASES_REFEITAS:
		if versao < v:
			_apagar_recordes(FASES_REFEITAS[v])
	salvar()
	Registro.info("save_migrado", {"de_versao": versao, "para_versao": SAVE_VERSAO})


func _apagar_recordes(ids: Array) -> void:
	for id: String in ids:
		best.erase(id)
