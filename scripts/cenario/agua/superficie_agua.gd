@tool
class_name SuperficieAgua
extends RefCounted
## Superficie da agua: a espuma animada (agua.png / agua_brejo.png, tiles vizinhos defasados de
## 4 quadros), as folhas boiando do brejo e, na arte antiga, os brilhinhos de reserva.

const Sprites := preload("res://scripts/nucleo/sprites.gd")

## Folhas boiando do brejo (16 quadros de 16x6, a linha 3 do quadro na linha d'agua): uma a
## cada FOLHAS_A_CADA tiles (escolhidos pela posicao do tile no mundo, sempre os mesmos).
const FOLHAS_A_CADA := 5
const FOLHAS_FPS := 6.0
const FOLHA_LINHA_AGUA := 3.0
## Brilhos de reserva: cores opacas da Endesga 32, em degraus (ponto -> cruz -> ponto).
const BRILHO := Color("#ffffff")
const BRILHO_FRACO := Color("#c0cbdc")
const BRILHO_ACENDE := 0.82
const BRILHO_CRUZ := 0.93
const BLOCO := 16.0


## Desenha no 'canvas' a superficie de tiles.x blocos; x_mundo = x da origem no mundo (escolhe
## os tiles com folha); vaos = trechos (x, largura) sem espuma (AguaFase.vaos).
static func desenhar(canvas: CanvasItem, estilo: EstiloAgua, arte_nova: bool, tiles: Vector2i,
		tempo: float, x_mundo: float, vaos: Array[Vector2] = []) -> void:
	var h := BLOCO * tiles.y
	var frame := int(tempo * estilo.fps_superficie)  # 16 (lago) ou 8 (brejo) quadros por segundo
	for i in tiles.x:
		_espuma(canvas, estilo.arte_superficie, Vector2(i * BLOCO, -h), posmod(frame + i * 4, 16), vaos)
	if estilo.folhas:
		_folhas(canvas, tiles, tempo, x_mundo)
	if arte_nova:
		return  # as faiscas ja vem pintadas na tira da espuma (2 por tile, fases proprias)
	for i in tiles.x * 2:
		_brilho(canvas, i, BLOCO * tiles.x, h, tempo)


## Um tile de espuma, em pedacos quando ha estaca nele.
static func _espuma(canvas: CanvasItem, arte: String, canto: Vector2, quadro: int, vaos: Array[Vector2]) -> void:
	var de := 0.0
	var trechos: Array[Vector2] = []
	for vao in vaos:
		var x := vao.x - canto.x
		if x + vao.y <= 0.0 or x >= BLOCO:
			continue
		trechos.append(Vector2(de, x))
		de = x + vao.y
	trechos.append(Vector2(de, BLOCO))
	for trecho in trechos.filter(func(t: Vector2) -> bool: return t.y > t.x):
		var pedaco := Rect2(trecho.x, 0.0, trecho.y - trecho.x, BLOCO)
		canvas.draw_texture_rect_region(Sprites.art(arte), Rect2(canto + pedaco.position, pedaco.size),
			Rect2(pedaco.position + Vector2(quadro * BLOCO, 0.0), pedaco.size))


## Folhas boiando em alguns tiles (pela coluna do tile no mundo: sempre as mesmas).
static func _folhas(canvas: CanvasItem, tiles: Vector2i, tempo: float, x_mundo: float) -> void:
	var h := BLOCO * tiles.y
	var col0 := floori(x_mundo / BLOCO)
	var fq := int(tempo * FOLHAS_FPS)
	for i in tiles.x:
		var col := col0 + i
		if posmod(col * 7 + 3, FOLHAS_A_CADA) != 0:
			continue
		Sprites.draw_art(canvas, EstiloAgua.FOLHAS, i * BLOCO, -h - FOLHA_LINHA_AGUA,
			posmod(fq + col * 5, 16), 16)


## Reserva (arte antiga): brilhinho i, opaco e da paleta; no pico, a cruzinha.
static func _brilho(canvas: CanvasItem, i: int, w: float, h: float, tempo: float) -> void:
	var s := sin(tempo * 1.7 + i * 2.39)
	if s <= BRILHO_ACENDE:
		return
	var gx := floorf(fposmod(i * 8.0 + i * i * 3.0, w - 4.0))
	if s > BRILHO_CRUZ:
		canvas.draw_rect(Rect2(gx, -h + 5, 3, 1), BRILHO)
		canvas.draw_rect(Rect2(gx + 1, -h + 4, 1, 3), BRILHO)
		return
	canvas.draw_rect(Rect2(gx + 1, -h + 5, 1, 1), BRILHO_FRACO)
