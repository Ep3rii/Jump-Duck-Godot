extends RefCounted
## Ordem das camadas do ceu aberto, do fundo para a frente: ceu em faixas, estrelas (a noite), sol
## ou lua, nuvens de longe, montanhas, nuvens de perto, torre do gaviao (opcional), colinas de
## longe (ou brejo, ou lago; com um horizonte pintado no tema, ele no lugar das montanhas e
## destas colinas), arvores secas, passaros, colinas de perto (ou margem do brejo),
## estrada e celeiro. O no do parallax preenche os campos abaixo antes de cada desenho.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const Vista := preload("res://scripts/cenario/parallax/vista_parallax.gd")
const HorasCeu := preload("res://scripts/cenario/parallax/horas_ceu.gd")
const CeuParallax := preload("res://scripts/cenario/parallax/ceu_parallax.gd")
const CamadasMorro := preload("res://scripts/cenario/parallax/camadas_morro.gd")
const BrejoParallax := preload("res://scripts/cenario/parallax/brejo_parallax.gd")
const PecasCampo := preload("res://scripts/cenario/parallax/pecas_campo.gd")
const TorreAoLonge := preload("res://scripts/cenario/parallax/torre_ao_longe.gd")
const TorreEnorme := preload("res://scripts/cenario/parallax/torre_enorme.gd")
const CeleiroFundo := preload("res://scripts/cenario/parallax/celeiro_fundo.gd")
const HorizonteFundo := preload("res://scripts/cenario/parallax/horizonte_fundo.gd")

var hora := 1
## Pecas extras em uso ("brejo", "estrada", "agua_longe", ...; ver temas_parallax.gd).
var pecas: Array = []
var mostrar_torre := false
var torre_distancia := 0
## Lugar do celeiro de fundo (CeleiroFundo.lugar(); [] = sem celeiro).
var celeiro: Array = []
## X no mundo da beira da parede enorme (so vale com a peca "torre_enorme").
var beira_torre_enorme := 0.0
## No filho do tema seguinte a parede vai por ultimo, para cobrir a margem, a nevoa e os
## vaga-lumes de perto na placa; se a proxima fase comeca ao ar livre (comeco_seguinte), ela fica
## atras da margem como no TemaAnterior dela.
var parede_por_ultimo := false


func desenhar(v: Vista) -> void:
	var cores: Dictionary = HorasCeu.HORAS[hora]
	var tinta: Color = cores["tinta"]
	var brejo := "brejo" in pecas and Sprites.has_art(CamadasMorro.BREJO_LONGE[0])
	_desenhar_ceu(v, cores, tinta, brejo)
	_desenhar_longe(v, tinta, brejo)
	_desenhar_perto(v, tinta, brejo)


func _desenhar_ceu(v: Vista, cores: Dictionary, tinta: Color, brejo: bool) -> void:
	CeuParallax.desenhar_faixas(v, cores["ceu"])
	if cores["astro"] == "lua":
		CeuParallax.desenhar_estrelas(v)
	CeuParallax.desenhar_astro(v, cores)
	var nuvem: Color = cores["nuvem"]
	CeuParallax.desenhar_nuvens_longe(v, nuvem.lerp(tinta, 0.35))
	var horizonte := HorizonteFundo.arte_das_pecas(pecas)
	if horizonte.is_empty():
		CamadasMorro.desenhar_tira(v, CamadasMorro.MONTANHAS, tinta)
	else:
		HorizonteFundo.desenhar(v, horizonte, tinta)
	if brejo:
		BrejoParallax.desenhar_nevoa(v, BrejoParallax.NEVOA_LONGE, tinta)
	CeuParallax.desenhar_nuvens_perto(v, nuvem)
	if mostrar_torre:
		TorreAoLonge.desenhar(v, torre_distancia, tinta)


func _desenhar_longe(v: Vista, tinta: Color, brejo: bool) -> void:
	if HorizonteFundo.arte_das_pecas(pecas).is_empty():
		_desenhar_colinas_longe(v, tinta, brejo)
	if brejo:
		BrejoParallax.desenhar_nevoa(v, BrejoParallax.NEVOA_MEIO, tinta)
		BrejoParallax.desenhar_vagalumes(v, BrejoParallax.VAGALUMES_LONGE)
	if "arvores_mortas" in pecas:
		PecasCampo.desenhar_arvores_mortas(v, tinta)
	if not brejo:
		CeuParallax.desenhar_passaros(v, hora)


func _desenhar_colinas_longe(v: Vista, tinta: Color, brejo: bool) -> void:
	if brejo:
		CamadasMorro.desenhar_tira(v, CamadasMorro.BREJO_LONGE, tinta)
	elif "agua_longe" in pecas:
		PecasCampo.desenhar_agua_longe(v, tinta)
	else:
		CamadasMorro.desenhar_tira(v, CamadasMorro.COLINAS_LONGE, tinta)


func _desenhar_perto(v: Vista, tinta: Color, brejo: bool) -> void:
	var torre_enorme := "torre_enorme" in pecas
	if torre_enorme and not parede_por_ultimo:
		TorreEnorme.desenhar(v, beira_torre_enorme, tinta)
	if brejo:
		CamadasMorro.desenhar_tira(v, CamadasMorro.BREJO_PERTO, tinta)
		BrejoParallax.desenhar_nevoa(v, BrejoParallax.NEVOA_PERTO, tinta)
		BrejoParallax.desenhar_vagalumes(v, BrejoParallax.VAGALUMES_PERTO)
	elif not "sem_colinas" in pecas:  # no alto da torre so ha nuvens embaixo
		CamadasMorro.desenhar_tira(v, CamadasMorro.COLINAS_PERTO, tinta)
	if "estrada" in pecas:
		PecasCampo.desenhar_estrada(v, tinta)
	CeleiroFundo.desenhar(v, celeiro, tinta)
	if torre_enorme and parede_por_ultimo:
		# sem a tinta verde do brejo: na placa, os tijolos ficam iguais aos do Corredor (fase4), que
		# a luz ambiente propria do tema ("luz" = Corredor, hora 3) escurece do mesmo jeito
		TorreEnorme.desenhar(v, beira_torre_enorme, Color(1, 1, 1))
