class_name FollowCamera
extends Camera2D
## Mismo encuadre que la vista DEFAULT del juego (1792x1008) y el mismo temblor (do_shake).

const LOOK_AHEAD := 224.0
const OFFSET_Y := -126.0
const SHAKE_DECAY := 0.85

@export var player: Player

var shake_intensity := 0.0
var shake_left := 0


func _ready() -> void:
	position = player.position + Vector2(0, OFFSET_Y)


func shake(intensity: float, steps: int) -> void:
	shake_intensity = maxf(shake_intensity, intensity)
	shake_left = maxi(shake_left, steps)


func _physics_process(_delta: float) -> void:
	position = position.lerp(player.position + Vector2(player.facing * LOOK_AHEAD, OFFSET_Y), 0.08)
	offset = Vector2.ZERO
	if shake_left > 0:
		shake_left -= 1
		offset = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * shake_intensity
		shake_intensity *= SHAKE_DECAY
	else:
		shake_intensity = 0.0
