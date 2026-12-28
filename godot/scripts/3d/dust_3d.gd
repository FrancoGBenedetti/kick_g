class_name Dust3D
extends Blobs3D
## Nube de polvo dibujada, con los colores de dust.gd.


func _init() -> void:
	drag = Dust.DRAG
	rim = 1.12


func _size(t: float) -> float:
	return minf(0.6 + t * 3.0, 1.0) * (1.0 - t * t * t)


func _colors(_t: float) -> Array:
	return [Dust.INK, Dust.FILL]
