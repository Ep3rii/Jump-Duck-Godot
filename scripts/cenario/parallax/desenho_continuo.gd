extends Node2D
## Camada do cenario que muda a cada quadro (nevoa, vaga-lumes, celeiro escolhido na hora, a parede da
## torre que chega): um no com lugar proprio na ordem das camadas, que so chama 'desenhar'.

## (canvas: CanvasItem) -> void
var desenhar: Callable


func _init(como_desenhar: Callable) -> void:
	desenhar = como_desenhar
	use_parent_material = true  # some junto com o tema (quadriculado do no pai)


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	desenhar.call(self)
