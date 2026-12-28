@tool
extends StaticBody2D
## Bloque solido: cambia "size" en el inspector y se ajustan dibujo y colision.

@export var size := Vector2(256, 32):
	set(value):
		size = value
		_apply()
@export var color := Color(0.27, 0.27, 0.36):
	set(value):
		color = value
		queue_redraw()
## Apagado, solo queda la colision (el dibujo esta en las capas del castillo).
@export var shown := true:
	set(value):
		shown = value
		queue_redraw()


func _ready() -> void:
	$Shape.shape = RectangleShape2D.new()
	_apply()


func _apply() -> void:
	if is_node_ready():
		$Shape.shape.size = size
		$Shape.position = size / 2
	queue_redraw()


func _draw() -> void:
	if not shown:
		return
	draw_rect(Rect2(Vector2.ZERO, size), color)
	draw_rect(Rect2(Vector2.ZERO, Vector2(size.x, 6)), color.lightened(0.35))
