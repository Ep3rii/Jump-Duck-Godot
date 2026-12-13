extends Node2D
## Cutscene inicial (cena "cutscene_inicial"): numa manha na fazenda o pato e a Pata passeiam
## entre os bichos e ele da uma flor para ela. Uma sombra cruza o ceu e assusta os bichos; o
## Rei Gaviao mergulha, agarra a Pata (a flor cai), provoca o pato e voa para a torre. O pato
## guarda a flor, toma coragem e parte para salva-la. Abre o jogo novo (Game.start_new_game) e
## termina no tutorial (Game.play_level(0), sem passar de novo pela cutscene). ESPACO avanca para a proxima fala.
##
## Este no e a borda com o autoload Game: monta os modulos de scripts/cutscenes/cutscene_inicial/
## (o roteiro em RoteiroInicial; cenario, bichos, sombra, pato, Pata, flor, Rei Gaviao e o susto)
## e os comuns de scripts/cutscenes/comum/ (relogio, legendas, sons), e os desenha em ordem.
## Quem esta de fora usa o modulo direto (intro.relogio.t, intro.pato.animacao(),
## intro.flor.posicao()...).

var relogio: RelogioCutscene
var cenario: CenarioFazendaCutscene
var bichos: BichosFazendaCutscene
var sombra: SombraReiCutscene
var pato: PatoCutsceneInicial
var rei: ReiGaviaoCutsceneInicial
var pata: PataCutsceneInicial
var flor: FlorCutsceneInicial
var susto_coracao: SustoCoracaoCutscene
var legendas: LegendasCutscene
var sons: SonsCutscene
var _done := false
var _camada_de_cima: Node2D


func _enter_tree() -> void:
	Game.leave_level()
	Game.sala.room = "cutscene_inicial"
	Game.sala.room_width = TelaJanela.TELA.x
	Game.sala.room_height = TelaJanela.TELA.y
	Game.sala.cam_pos = Vector2.ZERO
	Game.sala.view_size = Vector2(TelaJanela.TELA)


func _ready() -> void:
	if Game.estado.game_state != "cutscene":
		Game.estado.game_state = "cutscene"
	PalcoCutscene.criar_camera(self, Vector2.ZERO)
	_montar_modulos()
	add_child(CenarioFazendaCutscene.criar_fundo())
	add_child(pato.sprite)
	_camada_de_cima = PalcoCutscene.criar_camada_de_cima(self, 20, _desenhar_camada_de_cima)


func _process(delta: float) -> void:
	if _done:
		return
	relogio.avancar(delta)
	if PalcoCutscene.pediu_avancar(relogio.t):
		relogio.t = legendas.inicio_da_proxima(relogio.t, RoteiroInicial.DURATION)
		sons.calar_ate(relogio.t)
	pato.atualizar()
	sons.tocar_ate(relogio.t)
	if relogio.t >= RoteiroInicial.DURATION:
		encerrar()
		return
	queue_redraw()
	_camada_de_cima.queue_redraw()


## Fim da cena: vai para o tutorial.
func encerrar() -> void:
	if _done:
		return
	_done = true
	Game.play_level(0)


func _draw() -> void:
	cenario.desenhar(self)
	bichos.desenhar(self)
	sombra.desenhar(self)
	pata.desenhar(self)
	flor.desenhar(self)
	rei.desenhar(self)


func _desenhar_camada_de_cima() -> void:
	susto_coracao.desenhar(_camada_de_cima)
	legendas.desenhar(_camada_de_cima)


func _montar_modulos() -> void:
	relogio = RelogioCutscene.new()
	cenario = CenarioFazendaCutscene.new(relogio)
	bichos = BichosFazendaCutscene.new(relogio)
	sombra = SombraReiCutscene.new(relogio)
	pato = PatoCutsceneInicial.new(relogio)
	rei = ReiGaviaoCutsceneInicial.new(relogio)
	pata = PataCutsceneInicial.new(relogio, rei)
	flor = FlorCutsceneInicial.new(relogio, pato, pata)
	susto_coracao = SustoCoracaoCutscene.new(relogio, pato, pata)
	var centro_legenda := Vector2(TelaJanela.TELA.x * 0.5, RoteiroInicial.LEGENDA_Y)
	legendas = LegendasCutscene.new(RoteiroInicial.falas(), centro_legenda, relogio, Game.audio.tocar_blip)
	sons = SonsCutscene.new(RoteiroInicial.SONS, Game.audio.play_sfx)
