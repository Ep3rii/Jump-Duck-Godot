class_name PeliculaLuz
extends CanvasLayer
## Luz da fase: uma pelicula por cima do mundo (e por baixo do HUD) que MULTIPLICA a cena pela
## luz ambiente e abre "clareiras" em volta de cada fonte de luz (tocha, janela, chave, pato).
## Em faixas chapadas e presas a grade da arte, sem degrade: o mesmo estilo dos desenhos. Na
## divisa entre duas faixas, um dither ordenado (Bayer 4x4, PixelFx) de poucos px troca uma pela
## outra em quadriculado, preso ao mundo (nao "anda" com a camera), como luz de pixel art.
##
## Quem ilumina: nos do grupo "luz" com a funcao luzes() -> Array de [posicao (mundo), raio (px),
## cor, forca 0..1]. A luz ambiente vem do Fundo da fase (luz_ambiente()).
## De dia, ao ar livre, a luz ambiente e branca e nao ha luzes: a pelicula fica desligada.

const PixelFx := preload("res://scripts/nucleo/pixelfx.gd")

const MAX_LUZES := 32
## Largura do dither na divisa das faixas (fracao do raio; 0.14 de um raio de 40 px = ~5 px).
const DITHER := 0.14
const SHADER := """
shader_type canvas_item;
render_mode blend_mul, unshaded;

uniform vec3 ambiente = vec3(1.0);
uniform vec2 cam = vec2(0.0);
uniform vec2 vista = vec2(384.0, 216.0);
uniform int n = 0;
uniform vec3 luz_pos[32];  // x, y (mundo) e raio
uniform vec4 luz_cor[32];  // cor e forca
uniform float dither = 0.14;

//BAYER

void fragment() {
	// ponto do mundo, preso a grade da arte (1 pixel do jogo)
	vec2 p = floor(cam + UV * vista) + 0.5;
	// deslocamento do quadriculado neste pixel do mundo (+-metade de 'dither')
	float bz = (bayer4(p) - 0.47) * dither;
	// cada luz devolve a clareira a cor da propria arte, com so um leve tom da luz (a pedra
	// azul nao vira cinza/caqui e o pato branco nao fica creme); as luzes se juntam pelo
	// maximo de cada canal, entao a luz branca do pato vence a tocha em cima dele
	vec3 res = ambiente;
	for (int i = 0; i < n; i++) {
		float d = distance(p, luz_pos[i].xy) / luz_pos[i].z + bz;
		// tres faixas chapadas: miolo, meio e borda (a divisa em dither, pelo bz)
		float k = d < 0.45 ? 1.0 : (d < 0.75 ? 0.62 : (d < 1.0 ? 0.3 : 0.0));
		// a forca (que a tocha faz tremular) tambem em degraus de 1/8: nada de brilho continuo
		k = floor(k * luz_cor[i].a * 8.0 + 0.5) / 8.0;
		vec3 tom = mix(vec3(1.0), luz_cor[i].rgb, 0.3);
		res = max(res, mix(ambiente, tom, k));
	}
	COLOR = vec4(res, 1.0);
}
"""

## Shader compilado uma vez so e dividido por todas as peliculas (como em agua.gd); cada uma
## tem o proprio ShaderMaterial, com os proprios uniforms.
static var _sh: Shader

var _rect: ColorRect
var _mat: ShaderMaterial
var _fundo: FundoFase
## O que a pelicula usa agora (para luz_em()): luz ambiente e luzes enviadas ao shader.
var _amb := Color.WHITE
var _ativas: Array = []


func _ready() -> void:
	add_to_group("pelicula_luz")
	add_to_group(MundoNitido.GRUPO_CAMADA_DO_MUNDO)
	layer = 5  # acima do mundo (0), abaixo do HUD (10)
	_rect = ColorRect.new()
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if _sh == null:
		_sh = Shader.new()
		_sh.code = PixelFx.com_bayer(SHADER)
	_mat = ShaderMaterial.new()
	_mat.shader = _sh
	_rect.material = _mat
	add_child(_rect)
	_fundo = get_parent().get_node_or_null("Fundo") as FundoFase
	_update()


func _process(_delta: float) -> void:
	_update()


## Luz ambiente da fase (branco = dia claro).
func ambiente() -> Color:
	if _fundo != null:
		return _fundo.luz_ambiente()
	return Color.WHITE


## Luzes acesas agora: [posicao, raio, cor, forca] de todo no do grupo "luz". Contrato (sem
## classe base comum): quem entra no grupo implementa luzes() -> Array -- fundo_fase.gd (janelas),
## decoracao.gd (tochas), player.gd, chave.gd, chave_rei.gd, saida.gd,
## portao_de_ferro.gd, rei_passagem.gd e gaviao_chefe.gd.
func coletar() -> Array:
	var out := []
	var vista := Rect2(Game.sala.cam_pos, Game.sala.view_size)
	for node in get_tree().get_nodes_in_group("luz"):
		if node.is_queued_for_deletion() or not node.has_method("luzes"):
			continue
		# so as que alcancam a tela (o shader aceita ate MAX_LUZES)
		var na_vista := func(l: Array) -> bool: return vista.grow(float(l[1])).has_point(l[0])
		out.append_array((node.luzes() as Array).filter(na_vista))
	return out


func _update() -> void:
	var amb := ambiente()
	var claro := amb.r > 0.995 and amb.g > 0.995 and amb.b > 0.995
	_rect.visible = not claro
	_ativas = []
	_amb = Color.WHITE if claro else amb
	if claro:
		return
	var luzes := coletar() if _fundo != null and _fundo.usa_luzes() else []
	var pos := PackedVector3Array()
	var cor := PackedColorArray()
	for l: Array in luzes:
		if pos.size() >= MAX_LUZES:
			break
		_ativas.append(l)
		var p: Vector2 = l[0]
		var c: Color = l[2]
		# centro e raio em px inteiros: a borda em degraus nao tremula entre um pixel e outro
		pos.append(Vector3(roundf(p.x), roundf(p.y), roundf(float(l[1]))))
		cor.append(Color(c.r, c.g, c.b, l[3]))
	var n := pos.size()
	pos.resize(MAX_LUZES)
	cor.resize(MAX_LUZES)
	_mat.set_shader_parameter("ambiente", Vector3(amb.r, amb.g, amb.b))
	_mat.set_shader_parameter("cam", Game.sala.cam_pos)
	_mat.set_shader_parameter("vista", Game.sala.view_size)
	_mat.set_shader_parameter("n", n)
	_mat.set_shader_parameter("dither", DITHER)
	_mat.set_shader_parameter("luz_pos", pos)
	_mat.set_shader_parameter("luz_cor", cor)


## A mesma conta do shader para um ponto do mundo: por quanto a pelicula multiplica a cor ali
## (branco = pelicula desligada), sem o dither da divisa das faixas. Com sem_fundo, ignora as
## luzes da parede (tochas e janelas, marcadas com um 5o campo true): quem nao quer ser
## clareado por elas (as pedras que caem) multiplica a propria cor por luz_em(p, true) / luz_em(p).
## 'lista' (de perto()) limita a conta as luzes que alcancam o objeto.
func luz_em(p: Vector2, sem_fundo := false, lista: Variant = null) -> Color:
	var res := _amb
	for l: Array in (_ativas if lista == null else lista):
		if sem_fundo and _do_fundo(l):
			continue
		var d: float = p.distance_to(l[0]) / float(l[1])
		var k := 1.0 if d < 0.45 else (0.62 if d < 0.75 else (0.3 if d < 1.0 else 0.0))
		k = floorf(k * float(l[3]) * 8.0 + 0.5) / 8.0
		var tom := Color.WHITE.lerp(l[2] as Color, 0.3)
		var m := _amb.lerp(tom, k)
		res = Color(maxf(res.r, m.r), maxf(res.g, m.g), maxf(res.b, m.b))
	return res


## Luzes acesas que alcancam o retangulo (mundo).
func perto(r: Rect2) -> Array:
	return _ativas.filter(func(l: Array) -> bool: return r.grow(float(l[1])).has_point(l[0]))


## Alguma luz da parede (tocha, janela) alcanca o retangulo (mundo)?
func fundo_ilumina(r: Rect2) -> bool:
	for l: Array in _ativas:
		if _do_fundo(l) and r.grow(float(l[1])).has_point(l[0]):
			return true
	return false


static func _do_fundo(l: Array) -> bool:
	return l.size() > 4 and l[4] is bool and l[4]
