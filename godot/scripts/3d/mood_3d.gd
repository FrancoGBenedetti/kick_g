extends WorldEnvironment
## Ambiente de la noche: tine a los personajes dibujados segun la luna y el fuego que tengan cerca.
## Niebla, bloom, reflejos y color estan en el recurso Environment de la escena.

const NIGHT := Color(0.66, 0.73, 0.90)
const RIM := Color(0.62, 0.78, 1.0)
const WARM := Color(1.05, 0.84, 0.66)
const WARM_RIM := Color(1.0, 0.58, 0.26)
const NEAR := 6.5                   ## metros a los que el fuego deja de pintar

@export var player: Node3D

var warmth := 0.0


func _process(delta: float) -> void:
	var target := 0.0
	for fire: Node3D in get_tree().get_nodes_in_group("fire"):
		target = maxf(target, 1.0 - fire.global_position.distance_to(player.global_position + Vector3.UP) / NEAR)
	warmth = lerpf(warmth, sqrt(target), minf(delta * 5.0, 1.0))
	var rim := RIM.lerp(WARM_RIM, warmth)
	rim.a = lerpf(0.55, 1.1, warmth)
	RenderingServer.global_shader_parameter_set("mood_tint", NIGHT.lerp(WARM, warmth))
	RenderingServer.global_shader_parameter_set("mood_rim", rim)
