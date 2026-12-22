@tool
class_name FundoAgua
extends RefCounted
## Fundo opaco do lago (atras de tudo, na frente do fundo da fase: sem ele os morros do fundo
## apareciam "dentro" d'agua) com os raios de luz num shader so (atras do pato). Com a arte nova
## (agua_corpo.png, tools/arte/revisao_07_agua.py) o corpo inteiro e o tile animado do lago; sem
## ela, as duas faixas chapadas de antes (metade de cima e metade funda).
##
## Os raios sao faixas inclinadas de pixels soltos em dither ordenado (Bayer 4x4, preso ao mundo),
## opacos e da paleta; a forca muda em degraus de 1/16, nunca por alfa. Um raio a cada 48 px, que
## balanca devagar. Os raios acendem os limiares MAIS ALTOS do Bayer (o veu usa os mais baixos):
## o veu nao os apaga.

const Sprites := preload("res://scripts/nucleo/sprites.gd")
const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

const SHADER_FUNDO := """
shader_type canvas_item;
uniform float tempo = 0.0;
uniform vec2 origem = vec2(0.0);
uniform float largura = 64.0;
uniform float altura = 48.0;
uniform float cobertura = 0.1875;
uniform vec4 raio : source_color = vec4(1.0);
varying vec2 px;

//BAYER

void vertex() {
	px = VERTEX;
}

void fragment() {
	vec2 p = floor(px);
	float y0 = floor(-altura + 6.0);
	float y1 = -4.0;
	if (p.y >= y0 && p.y < y1) {
		float i = floor(p.x / 48.0);  // o raio i fica todo dentro de [48 i, 48 i + 48)
		if (i < floor(largura / 48.0)) {
			float rx = floor(i * 48.0 + 12.0 + sin(tempo * 0.6 + i) * 6.0);
			float t = (p.y - y0) / (y1 - y0);
			float l = floor(mix(rx, rx + 4.0, t));
			float r = floor(mix(rx + 6.0, rx + 14.0, t));
			float forca = cobertura + floor(sin(tempo + i) + 0.5) / 16.0;
			// mais ralo no pe do raio (some em degraus, nao em degrade)
			float cob = forca * (t < 0.6 ? 1.0 : 0.5);
			if (p.x >= l && p.x < r && bayer4(origem + p) >= 1.0 - cob) {
				COLOR = raio;
			}
		}
	}
}
"""
## Corpo do lago: tile de 16x16 em 16 quadros que ladrilha nos 4 lados. Ondula devagar (loop
## ambiente) e cada tile comeca numa fase diferente para a grade nao aparecer.
const CORPO_FPS := 8.0
const BLOCO := 16.0

## Shader compilado uma vez so e dividido por todos os lagos.
static var _sh_fundo: Shader

var material: ShaderMaterial


func _init() -> void:
	if _sh_fundo == null:
		_sh_fundo = Shader.new()
		_sh_fundo.code = PixelFx.com_bayer(SHADER_FUNDO)
	material = ShaderMaterial.new()
	material.shader = _sh_fundo
	material.set_shader_parameter("cobertura", EstiloAgua.RAIO_COBERTURA)
	material.set_shader_parameter("raio", EstiloAgua.RAIO)


## Cobertura e cor do raio do estilo.
func aplicar_estilo(estilo: EstiloAgua) -> void:
	material.set_shader_parameter("cobertura", estilo.raio_cobertura)
	material.set_shader_parameter("raio", estilo.raio)


## Os uniforms vao todo quadro (os raios balancam continuamente pelo 'tempo').
func atualizar(tempo: float, origem: Vector2, tamanho: Vector2) -> void:
	material.set_shader_parameter("tempo", tempo)
	material.set_shader_parameter("origem", origem)
	material.set_shader_parameter("largura", tamanho.x)
	material.set_shader_parameter("altura", tamanho.y)


## Desenha no 'canvas' (o no "Fundo", com o shader dos raios por cima) o fundo de tiles_w x
## tiles_h blocos com a origem no canto inferior esquerdo. 'linhas' = da primeira ate antes da ultima que
## a tela mostra, contadas da superficie (ZERO = todas).
static func desenhar(canvas: CanvasItem, estilo: EstiloAgua, arte_nova: bool, tiles: Vector2i,
		tempo: float, linhas := Vector2i.ZERO) -> void:
	var w := BLOCO * tiles.x
	var h := BLOCO * tiles.y
	if not arte_nova:
		canvas.draw_rect(Rect2(0, -h + 4, w, h - 4), estilo.col_back)
		canvas.draw_rect(Rect2(0, -h * 0.5, w, h * 0.5), estilo.col_deep)
		return
	# por baixo da espuma (as linhas 0-2 do tile da superficie podem ser vazias: ceu nos vaos)
	canvas.draw_rect(Rect2(0, -h + 4, w, 12.0), estilo.col_deep)
	var frame := int(tempo * CORPO_FPS)
	var faixa := Vector2i(1, tiles.y) if linhas == Vector2i.ZERO else linhas
	for j in range(faixa.x, faixa.y):
		for i in tiles.x:
			var quadro := posmod(frame + i * 5 + j * 3, 16)
			Sprites.draw_frame(canvas, estilo.arte_corpo, Rect2(i * BLOCO, -h + j * BLOCO, BLOCO, BLOCO), quadro)
