extends MeshInstance3D
## Mancha justo debajo del jugador: en el aire muestra donde va a caer.

@export var player: Player3D


func _physics_process(_delta: float) -> void:
	var from := player.global_position + Vector3.UP * 0.3
	var query := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 30, 1, [player.get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	visible = not hit.is_empty()
	if visible:
		global_position = hit.position + Vector3.UP * 0.02
		scale = Vector3.ONE * clampf(1.0 - from.distance_to(hit.position) * 0.10, 0.45, 1.0)
