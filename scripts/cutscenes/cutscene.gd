extends Node2D
## Cutscene final (cena "cutscene_final"): no topo da torre o pato encontra a Pata, entrega o que
## colheu na aventura e os dois olham o por do sol. O cenario e o casal escurecem em degraus de luz
## (LuzPoente). ESPACO avanca para a proxima fala; no fim chama Game.finish_ending() (vai para os
## creditos).
##
## Este no e a borda com o autoload Game: monta os modulos de scripts/cutscenes/cutscene_final/
## (o roteiro em RoteiroFinal; ceu, aves soltas, topo da torre, pato, Pata, buque, casal, coracoes e o FIM) e
## os comuns de scripts/cutscenes/comum/ (relogio, legendas, sons), e os desenha em ordem.
## Quem esta de fora usa o modulo direto (cena.relogio.t, cena.pato.x(), cena.buque.nivel...).

var relogio: RelogioCutscene
var ceu: CeuPoenteCutscene
var aves: AvesSoltasCutscene
var pato: PatoCutsceneFinal
var pata: PataCutsceneFinal
var casal: CasalCutsceneFinal
var buque: BuqueCutsceneFinal
var coracoes: CoracoesCutsceneFinal
var legendas: LegendasCutscene
var sons: SonsCutscene
var _done := false
var _camada_de_cima: Node2D


func _enter_tree() -> void:
	Game.leave_level()
	Game.sala.room = "cutscene_final"
	Game.sala.room_width = 320
	Game.sala.room_height = 180
	Game.sala.cam_pos = RoteiroFinal.CAM_POS
	Game.sala.view_size = Vector2(TelaJanela.TELA)


func _ready() -> void:
	if Game.estado.game_state != "cutscene":
		Game.estado.game_state = "cutscene"
	var flores := Game.progresso.flores_colhidas()
	var nivel_buque := Pontuacao.buque_nivel(flores.x, flores.y)
	PalcoCutscene.criar_camera(self, RoteiroFinal.CAM_POS)
	_montar_modulos(nivel_buque)
	add_child(pato.sprite)
	_camada_de_cima = PalcoCutscene.criar_camada_de_cima(self, 10, _desenhar_camada_de_cima)


func _process(delta: float) -> void:
	if _done:
		return
	relogio.avancar(delta)
	if PalcoCutscene.pediu_avancar(relogio.t):
		relogio.t = legendas.inicio_da_proxima(relogio.t, RoteiroFinal.DURATION)
		sons.calar_ate(relogio.t)
	pato.atualizar(casal.visivel())
	sons.tocar_ate(relogio.t)
	if relogio.t >= RoteiroFinal.DURATION:
		encerrar()
		return
	queue_redraw()
	_camada_de_cima.queue_redraw()


## Fim da cena: creditos com "FIM".
func encerrar() -> void:
	if _done:
		return
	_done = true
	Game.finish_ending()


func _draw() -> void:
	var sol := ceu.sunset()
	var k := LuzPoente.luz_degrau(sol)  # tons do cenario em degraus; o sol desce liso
	var d := LuzPoente.degrau(k)
	ceu.desenhar(self, sol, k, d)
	aves.desenhar(self)
	TopoTorreCutscene.desenhar(self, d)
	if casal.visivel():
		buque.desenhar(self, d)  # o buque fica atras dela, segurado pela asa
		casal.desenhar(self, d)
		return
	pata.desenhar(self, d)
	buque.desenhar(self, d)
	pato.desenhar(self, d)


func _desenhar_camada_de_cima() -> void:
	coracoes.desenhar(_camada_de_cima)
	legendas.desenhar(_camada_de_cima)
	LetreiroFimCutscene.desenhar(_camada_de_cima, relogio)


func _montar_modulos(nivel_buque: int) -> void:
	relogio = RelogioCutscene.new()
	ceu = CeuPoenteCutscene.new(relogio)
	aves = AvesSoltasCutscene.new(relogio)
	pato = PatoCutsceneFinal.new(relogio, nivel_buque)
	pata = PataCutsceneFinal.new(relogio)
	casal = CasalCutsceneFinal.new(relogio)
	buque = BuqueCutsceneFinal.new(nivel_buque, relogio, pato, pata, casal)
	coracoes = CoracoesCutsceneFinal.new(relogio, pata)
	legendas = LegendasCutscene.new(RoteiroFinal.falas(nivel_buque), RoteiroFinal.LEGENDA_CENTRO, relogio,
		Game.audio.tocar_blip)
	sons = SonsCutscene.new(RoteiroFinal.SONS, Game.audio.play_sfx)
