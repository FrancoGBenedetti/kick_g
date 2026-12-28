class_name FollowCamera3D
extends Camera3D
## Camara detras del jugador. El mouse o el stick derecho la giran; si no se tocan,
## acompana sola los giros. Se acerca cuando hay una pared en medio.

const DISTANCE := 5.4
const HEIGHT := 1.25          ## punto del cuerpo que mira
const MOUSE := 0.0028
const STICK := 0.05
const PITCH := Vector2(-1.2, 0.35)
const AUTO_TURN := 0.007      ## radianes por step corriendo de lado
const AUTO_DELAY := 75        ## steps sin tocar la camara antes de que gire sola
const FOLLOW := 0.18
const FOLLOW_Y := 0.10        ## mas lenta en vertical: los saltos no marean
const PX := 0.01

@export var player: Player3D

var yaw := 0.0
var pitch := -0.30
var focus := Vector3.ZERO
var distance := DISTANCE
var idle := AUTO_DELAY
var shake_intensity := 0.0
var shake_left := 0


func _ready() -> void:
	focus = player.global_position + Vector3.UP * HEIGHT
	_place()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_look(event.relative * MOUSE)


## Misma firma que FollowCamera: intensidad en px.
func shake(intensity: float, steps: int) -> void:
	shake_intensity = maxf(shake_intensity, intensity)
	shake_left = maxi(shake_left, steps)


func _look(turn: Vector2) -> void:
	yaw -= turn.x
	pitch = clampf(pitch - turn.y, PITCH.x, PITCH.y)
	idle = 0


func _physics_process(_delta: float) -> void:
	var stick := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
	if stick.length() > 0.2:
		_look(stick * STICK)
	idle += 1
	if idle > AUTO_DELAY and player.state in [Player.State.MOVE, Player.State.DASH]:
		var aside := player.direction.dot(Basis(Vector3.UP, yaw).x)
		yaw -= aside * AUTO_TURN
	var target := player.global_position + Vector3.UP * HEIGHT
	focus = Vector3(lerpf(focus.x, target.x, FOLLOW), lerpf(focus.y, target.y, FOLLOW_Y), lerpf(focus.z, target.z, FOLLOW))
	_place()
	_apply_shake()


func _place() -> void:
	basis = Basis.from_euler(Vector3(pitch, yaw, 0))
	var free := _free_distance()
	distance = free if free < distance else lerpf(distance, free, 0.08)
	global_position = focus + basis.z * distance


func _free_distance() -> float:
	var query := PhysicsRayQueryParameters3D.create(focus, focus + basis.z * (DISTANCE + 0.3), 1, [player.get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	return DISTANCE if hit.is_empty() else maxf(focus.distance_to(hit.position) - 0.3, 0.8)


func _apply_shake() -> void:
	if shake_left == 0:
		shake_intensity = 0.0
		return
	shake_left -= 1
	global_position += (basis.x * randf_range(-1, 1) + basis.y * randf_range(-1, 1)) * shake_intensity * PX
	shake_intensity *= FollowCamera.SHAKE_DECAY
