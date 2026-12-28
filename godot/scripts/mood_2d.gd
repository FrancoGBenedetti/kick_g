extends WorldEnvironment
## Noche del modo 2D: bloom y color (en el recurso Environment) y personajes tenidos por la luna o el fuego cercano.

const NIGHT := Color(0.86, 0.91, 1.02)
const WARM := Color(1.08, 0.96, 0.84)
const NEAR := 420.0                 ## px a los que el fuego deja de pintar

@export var figures: Array[Node2D] = []


func _enter_tree() -> void:
	get_viewport().use_hdr_2d = true    # el bloom necesita colores sobre 1


func _exit_tree() -> void:
	get_viewport().use_hdr_2d = false


func _process(_delta: float) -> void:
	for figure in figures:
		if not is_instance_valid(figure):
			continue
		var warmth := 0.0
		for fire: Node2D in get_tree().get_nodes_in_group("fire"):
			warmth = maxf(warmth, 1.0 - fire.global_position.distance_to(figure.global_position + Vector2(0, -90)) / NEAR)
		figure.modulate = NIGHT.lerp(WARM, sqrt(warmth))
