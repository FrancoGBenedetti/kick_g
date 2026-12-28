class_name PlayerVisual3D
extends Node3D
## Anima el modelo de Blender con los steps del juego, eligiendo igual que player_visual.gd.
## En 3D las poses se interpolan y cada cambio de animacion se funde en pocos steps.

const FLAT := preload("res://scripts/player_visual.gd")  ## FPS, LOOPS y valores de inclinacion del 2D
const FILE_FPS := 30.0        ## cuadros por segundo con que se exporto player.glb
const BLEND := 6              ## steps de mezcla entre animaciones
const BLEND_FAST := 2         ## para golpes, dash y parry: responden al instante
const FAST := ["run_turn", "dash_start", "roll", "parry", "jab", "recto", "gancho", "block_start"]
const BOXING := ["boxidle", "jab", "recto", "gancho"]
const TURN := 0.35            ## cuanto gira por step hacia donde mira
const BANK := 1.6             ## cuanto se recuesta hacia la curva al correr
const BANK_MAX := 0.22
## Cuanto falta girar en cada cuadro de run_turn (1 = de espaldas): el mismo giro que tienen los dibujos 2D.
const TURN_YAW := [1.0, 0.95, 0.54, 0.11, 0.0]
const TRAIL_LIFE := 5.0       ## steps que tarda en apagarse la estela del tajo
const CENTER := Vector3(0, 0.9, 0)

var animation := "idle"
var clock := 0
var lean := 0.0
var bank := 0.0
var turn_from := 0.0          ## angulo que recorre el derrape
var blend_left := 0
var blend_total := 1
var from_rotation: Array[Quaternion] = []
var from_position: Array[Vector3] = []
var trails := {}              ## "attack_1-2" -> {node, material, life}

@onready var player: Player3D = get_parent()
@onready var model: Node3D = $Model
@onready var animator: AnimationPlayer = model.find_child("AnimationPlayer", true, false)
@onready var skeleton: Skeleton3D = model.find_child("Skeleton3D", true, false)


func _ready() -> void:
	ToonModel.paint(model)
	animator.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	skeleton.get_node("silueta").hide()
	for node: Node in model.find_children("estela-*", "MeshInstance3D", true, false):
		node.hide()
		trails[node.name.trim_prefix("estela-")] = {"node": node, "life": 0.0}
	rotation.y = _yaw()
	_pose("idle", 0.0)


func _physics_process(_delta: float) -> void:
	clock += 1
	blend_left = maxi(blend_left - 1, 0)
	_fade_trails()
	_choose()
	_turn()


func _choose() -> void:
	var combat := player.combat
	visible = combat.invulnerable == 0 or player.state == Player.State.HURT or Engine.get_physics_frames() % 8 < 5
	match player.state:
		Player.State.DASH: _show("dash_start" if player.steps < 4 else "dash_loop")
		Player.State.WALL: _show("wallslide")
		Player.State.ROLL: _by_steps("roll", player.steps % Player.ROLL_STEPS)
		Player.State.ATTACK: _by_steps(combat.move_name if player.is_on_floor() else "air_" + combat.move_name, player.steps)
		Player.State.DOWN_SLASH: _down_slash()
		Player.State.PUNCH: _by_steps(combat.move_name, player.steps)
		Player.State.PARRY: _by_steps("parry", player.steps)
		Player.State.BLOCK: _show("block_start" if player.steps < 4 else "block_loop")
		Player.State.HURT: _show("fall")
		_: _movement()


func _down_slash() -> void:
	var intro := "air_down_bounce" if player.combat.thrust.bounces > 0 else "air_down_start"
	if player.steps * FLAT.FPS[intro] / 60.0 < _frames(intro):
		_by_steps(intro, player.steps)
	else:
		_show("air_down")


func _movement() -> void:
	if not player.is_on_floor():
		if animation.begins_with("air_"):  # tras un golpe aereo no repite el despegue
			_show("jump" if player.vel.y > 0 and not player.dash_jump else "fall", 60)
		elif player.dash_jump and (animation != "dash_jump" or not _finished()) and animation != "fall":
			_show("dash_jump")
		elif player.dash_jump:
			_show("fall")
		elif player.vel.y > 0:
			_show("jump")
		elif animation == "fall" or (animation == "fall_start" and _finished()):
			_show("fall")
		else:
			_show("fall_start")
	elif animation in ["dash_start", "dash_loop"] or (animation == "dash_end" and not _finished()):
		_show("dash_end")
	elif player.turn_left > 0:
		if animation != "run_turn":
			turn_from = _turn_angle()
		_by_steps("run_turn", Player.TURN_STEPS - player.turn_left)
	elif player.direction != Vector3.ZERO and (player.flat().length() > 0.5 or animation == "run_turn"):
		_show("run_loop")
	elif player.direction == Vector3.ZERO and ((animation == "run_loop" and clock >= FLAT.STOP_AFTER) or (animation == "run_stop" and not _finished())):
		_show("run_stop")
	elif animation in ["fall_start", "fall", "dash_jump", "air_down_start", "air_down", "air_down_bounce"] or (animation == "land" and not _finished()):
		_show("land")
	else:
		_show("boxidle" if player.combat.boxing_guard > 0 else "idle")


## Va siempre por la izquierda cuando es media vuelta: el pie clavado en la animacion es el derecho.
func _turn_angle() -> float:
	var angle := angle_difference(_yaw(), atan2(player.ran.x, player.ran.z))
	return angle - TAU if angle > 0 and angle > 2.6 else angle


func _yaw() -> float:
	return atan2(player.facing.x, player.facing.z)


## Gira hacia donde mira y se inclina con la curva del salto, girando por el centro del cuerpo.
func _turn() -> void:
	var angle := 0.0
	if player.state == Player.State.MOVE and not player.is_on_floor():
		var climb := clampf(player.vel.y / -Player.JUMP_SPEED, -1.0, 1.0)
		var ahead := clampf(player.vel.dot(player.facing) / Player.DASH_JUMP_SPEED, -1.0, 1.0)
		angle = FLAT.LEAN * ahead * (0.55 + 0.45 * climb)
	lean = lerpf(lean, angle, FLAT.LEAN_EASE)
	var yaw := lerp_angle(rotation.y, _yaw(), TURN)
	if animation == "run_turn":
		var at := clampf((Player.TURN_STEPS - player.turn_left) * FLAT.FPS["run_turn"] / 60.0, 0.0, TURN_YAW.size() - 1.001)
		yaw = lerp_angle(rotation.y, _yaw() + turn_from * lerpf(TURN_YAW[int(at)], TURN_YAW[int(at) + 1], fmod(at, 1.0)), 0.6)
	var curve := angle_difference(rotation.y, yaw) if animation == "run_loop" else 0.0
	bank = lerpf(bank, clampf(-curve * BANK, -BANK_MAX, BANK_MAX), 0.2)
	var tilt := Basis(Vector3.RIGHT, lean)
	basis = Basis(Vector3.UP, yaw) * Basis(Vector3.BACK, bank) * tilt
	position = CENTER - Basis(Vector3.UP, yaw) * (tilt * CENTER)
	rotation_order = EULER_ORDER_YXZ


func _show(anim: String, start := 0) -> void:
	if animation != anim:
		clock = start
	_by_steps(anim, clock)


func _by_steps(anim: String, step: int) -> void:
	if animation != anim:
		_start_blend(anim)
		animation = anim
		clock = step
	_pose(anim, step * FLAT.FPS[anim] / 60.0)


## Guarda la pose actual para fundirla con la animacion que empieza.
func _start_blend(next: String) -> void:
	if animation.trim_prefix("air_") == next.trim_prefix("air_"):
		blend_total = BLEND  # aterrizar a mitad de un golpe: solo cambian las piernas
	else:
		blend_total = BLEND_FAST if next in FAST or next.contains("attack") else BLEND
	blend_left = blend_total
	from_rotation.clear()
	from_position.clear()
	for bone in skeleton.get_bone_count():
		from_rotation.append(skeleton.get_bone_pose_rotation(bone))
		from_position.append(skeleton.get_bone_pose_position(bone))


## "at": posicion en cuadros de sprite, con decimales. Los bucles traen un cuadro extra que cierra.
func _pose(anim: String, at: float) -> void:
	var count := _frames(anim)
	at = fposmod(at, count) if anim in FLAT.LOOPS else minf(at, count - 1)
	skeleton.reset_bone_poses()  # el importador omite huesos quietos: que no hereden la pose anterior
	animator.current_animation = _in_file(anim)
	animator.seek((at + 1.0) / FILE_FPS, true)
	if blend_left > 0:
		var old := smoothstep(0.0, 1.0, float(blend_left) / (blend_total + 1))
		for bone in from_rotation.size():
			skeleton.set_bone_pose_rotation(bone, skeleton.get_bone_pose_rotation(bone).slerp(from_rotation[bone], old))
			skeleton.set_bone_pose_position(bone, skeleton.get_bone_pose_position(bone).lerp(from_position[bone], old))
	_dress(anim)
	var key := "%s-%d" % [anim, int(at + 0.5)]  # la pose ya va camino al cuadro siguiente
	if trails.has(key):
		trails[key].life = TRAIL_LIFE


## Lanza solo al usarla; guantes y zapatillas en las poses de boxeo.
func _dress(anim: String) -> void:
	var boxing := anim in BOXING
	skeleton.get_node("guantes_zapatillas").visible = boxing
	skeleton.get_node("manos_botas").visible = not boxing
	skeleton.get_node("lanza").visible = anim.contains("attack") or anim.begins_with("air_down") or anim.begins_with("block") or anim == "parry"


func _fade_trails() -> void:
	for trail: Dictionary in trails.values():
		trail.node.visible = trail.life > 0
		if trail.life > 0:
			ToonModel.set_alpha(trail.node, trail.life / TRAIL_LIFE)
			trail.life -= 1


## Godot le quita "_loop" al nombre cuando importa el modelo.
func _in_file(anim: String) -> String:
	return anim.trim_suffix("_loop")


func _frames(anim: String) -> int:
	var count := roundi(animator.get_animation(_in_file(anim)).length * FILE_FPS)
	return count - 1 if anim in FLAT.LOOPS else count


func _finished() -> bool:
	return clock * FLAT.FPS[animation] / 60.0 >= _frames(animation)
