extends AnimatedSprite2D
## Elige la animacion segun el estado. Todo avanza con los steps del juego,
## asi el dibujo nunca se separa del gameplay ni de la camara lenta.

const FPS := {
	"idle": 10, "run_loop": 24, "run_turn": 30, "run_stop": 30, "dash_start": 30, "dash_loop": 12, "dash_end": 30,
	"jump": 20, "fall_start": 20, "fall": 12, "land": 30, "dash_jump": 12,
	"air_attack_1": 30, "air_attack_2": 30, "air_attack_3": 30, "air_down_start": 30, "air_down": 15, "air_down_bounce": 30, "wallslide": 12, "roll": 30,
	"block_start": 30, "block_loop": 10, "parry": 20, "attack_1": 30, "attack_2": 30, "attack_3": 30,
	"boxidle": 12, "jab": 15, "recto": 15, "gancho": 20,
}
const LOOPS := ["idle", "run_loop", "dash_loop", "fall", "air_down", "wallslide", "block_loop", "boxidle"]
const STOP_AFTER := 10            ## steps corriendo para que al soltar se note la frenada
const LEAN := deg_to_rad(16)      ## inclinacion maxima, al subir en un salto dash
const LEAN_EASE := 0.2            ## cuanto se acerca por step al angulo buscado
const CENTER := Vector2(0, -90)   ## el cuerpo gira por su centro, no por los pies

var clock := 0  ## steps desde que empezo la animacion actual

@onready var player: Player = get_parent()


func _ready() -> void:
	sprite_frames = _load_frames()


func _physics_process(_delta: float) -> void:
	scale.x = player.facing
	clock += 1
	_lean()
	var combat := player.combat
	modulate.a = 0.55 if combat.invulnerable > 0 and Engine.get_physics_frames() % 8 < 4 else 1.0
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
	var intro := "air_down_bounce" if player.combat.down_slash.bounces > 0 else "air_down_start"
	if player.steps * FPS[intro] / 60.0 < sprite_frames.get_frame_count(intro):
		_by_steps(intro, player.steps)
	else:
		_show("air_down")


## En los saltos diagonales el cuerpo sigue la curva: adelante al subir y derecho al caer.
## Depende de la velocidad, asi que el salto dash inclina mas y el salto recto nada.
func _lean() -> void:
	var angle := 0.0
	if player.state == Player.State.MOVE and not player.is_on_floor():
		var climb := clampf(player.vel.y / Player.JUMP_SPEED, -1.0, 1.0)
		angle = LEAN * clampf(player.vel.x / Player.DASH_JUMP_SPEED, -1.0, 1.0) * (0.55 + 0.45 * climb)
	rotation = lerpf(rotation, angle, LEAN_EASE)
	position = CENTER - CENTER.rotated(rotation)


func _movement() -> void:
	if not player.is_on_floor():
		_leave_air_attack()
		if player.dash_jump and (animation != "dash_jump" or not _finished()) and animation != "fall":
			_show("dash_jump")
		elif player.dash_jump:
			_show("fall")
		elif player.vel.y < 0:
			_show("jump")
		elif animation == "fall" or (animation == "fall_start" and _finished()):
			_show("fall")
		else:
			_show("fall_start")
	elif animation in ["dash_start", "dash_loop"] or (animation == "dash_end" and not _finished()):
		_show("dash_end")
	elif player.turn_left > 0:
		_by_steps("run_turn", Player.TURN_STEPS - player.turn_left)
	elif player.direction != 0 and (absf(player.vel.x) > 0.5 or animation == "run_turn"):
		_show("run_loop")
	elif _stopping():
		_show("run_stop")
	elif animation in ["fall_start", "fall", "dash_jump", "air_down_start", "air_down", "air_down_bounce"] or (animation == "land" and not _finished()):
		_show("land")
	else:
		_show("boxidle" if player.combat.boxing_guard > 0 else "idle")


func _stopping() -> bool:
	return player.direction == 0 and ((animation == "run_loop" and clock >= STOP_AFTER) or (animation == "run_stop" and not _finished()))


## Tras un golpe aereo sigue en el ultimo cuadro del salto o cayendo, sin repetir el despegue.
func _leave_air_attack() -> void:
	if animation.begins_with("air_"):
		animation = "jump" if player.vel.y < 0 and not player.dash_jump else "fall"
		clock = 60


## Avanza la animacion con los steps del juego; las de LOOPS se repiten.
func _show(anim: String) -> void:
	if animation != anim:
		clock = 0
	_by_steps(anim, clock)


func _by_steps(anim: String, step: int) -> void:
	if animation != anim:
		animation = anim
		clock = step
	var count := sprite_frames.get_frame_count(anim)
	@warning_ignore("integer_division")
	var index: int = step * FPS[anim] / 60
	frame = index % count if anim in LOOPS else mini(index, count - 1)


func _finished() -> bool:
	return clock * FPS[animation] / 60.0 >= sprite_frames.get_frame_count(animation)


func _load_frames() -> SpriteFrames:
	var frames := SpriteFrames.new()
	for anim: String in FPS:
		frames.add_animation(anim)
		frames.set_animation_speed(anim, FPS[anim])
		var i := 0
		while ResourceLoader.exists("res://assets/player/%s/%02d.png" % [anim, i]):
			frames.add_frame(anim, load("res://assets/player/%s/%02d.png" % [anim, i]))
			i += 1
	return frames
