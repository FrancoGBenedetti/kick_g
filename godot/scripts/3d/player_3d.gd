class_name Player3D
extends CharacterBody3D
## El mismo movimiento de player.gd en tres dimensiones: usa sus constantes (px por step a 60 steps,
## 100 px = 1 m), pero corre hacia cualquier lado, relativo a la camara.

const STEP := 0.6             ## de px por step a metros por segundo
const PX := 0.01              ## de px a metros
const RADIUS := 0.28
const FALL_LIMIT := -12.0     ## por debajo de esto vuelve al inicio

var state := Player.State.MOVE
var steps := 0                ## steps transcurridos en el estado actual
var facing := Vector3.FORWARD
var direction := Vector3.ZERO ## hacia donde apunta el jugador; cero si no toca nada
var vel := Vector3.ZERO       ## px por step, con Y hacia arriba
var wall := Vector3.ZERO      ## normal de la pared que esta tocando
var dash_jump := false
var jump_buffer := 0
var coyote := 0
var dash_cooldown := 0
var roll_cooldown := 0
var wall_lock := 0
var can_air_dash := true
var dash_grace := 0
var jump_sync := 0
var jumped_from_wall := false
var turn_left := 0            ## derrape, igual que en player.gd
var ran := Vector3.ZERO
var ran_memory := 0
var start := Vector3.ZERO

@onready var combat: PlayerCombat3D = $Combat
@onready var shape: CapsuleShape3D = $Shape.shape


func _ready() -> void:
	start = global_position


func _physics_process(_delta: float) -> void:
	_read_input()
	match state:
		Player.State.MOVE: _move()
		Player.State.DASH: _dash()
		Player.State.ROLL: _roll()
		Player.State.WALL: _wall()
		_: combat.update()
	if state != Player.State.DASH:
		vel.y = maxf(vel.y - Player.GRAVITY, -(Player.WALL_FALL if state == Player.State.WALL else Player.MAX_FALL))
	velocity = vel * STEP
	move_and_slide()
	vel = velocity / STEP
	steps += 1
	if is_on_floor():
		coyote = Player.COYOTE
		can_air_dash = true
		dash_jump = false
	elif global_position.y < FALL_LIMIT:
		global_position = start
		vel = Vector3.ZERO


func set_state(next: Player.State) -> void:
	if state == Player.State.ROLL and next != Player.State.ROLL:
		_set_height(Player.BODY.y)
		roll_cooldown = Player.ROLL_COOLDOWN
	state = next
	steps = 0
	turn_left = 0


## Velocidad horizontal en px por step.
func flat() -> Vector3:
	return Vector3(vel.x, 0, vel.z)


func set_flat(value: Vector3) -> void:
	vel = Vector3(value.x, vel.y, value.z)


func height() -> float:
	return shape.height


## Durante la pausa de impacto el jugador no avanza, pero las teclas no se pierden.
func queue_input() -> void:
	if Input.is_action_just_pressed("jump"):
		jump_buffer = Player.JUMP_BUFFER
	combat.buffer_input()


func brake() -> void:
	if is_on_floor():
		set_flat(flat().move_toward(Vector3.ZERO, Player.GROUND_DECEL))


func run() -> void:
	var speed := flat()
	var target := direction * (Player.DASH_JUMP_SPEED if dash_jump else Player.WALK_SPEED)
	var rate := Player.AIR_ACCEL
	if is_on_floor():
		rate = Player.GROUND_DECEL if direction == Vector3.ZERO else (Player.GROUND_TURN if speed.dot(target) < 0 else Player.GROUND_ACCEL)
		if turn_left > 0:
			rate = Player.TURN_RATE
	elif wall_lock > 0:
		return
	elif dash_jump:
		rate = 0.25 if direction == Vector3.ZERO else 3.0
	elif direction == Vector3.ZERO or speed.dot(target) < 0:
		rate = Player.AIR_DECEL
	set_flat(speed.move_toward(target, rate))


## Inercia de player.gd; aqui "sentido contrario" es girar mas de unos 135 grados.
func _update_turn() -> void:
	turn_left = maxi(turn_left - 1, 0)
	var speed := flat()
	if not is_on_floor() or direction.dot(ran) > -0.5:
		turn_left = 0
	if is_on_floor() and direction.dot(ran) < -0.7 and ran_memory > 0:
		turn_left = ceili((Player.WALK_SPEED + minf(speed.length(), Player.WALK_SPEED)) / (Player.WALK_SPEED * 2) * Player.TURN_STEPS)
		ran_memory = 0
	elif is_on_floor() and speed.length() >= Player.TURN_FROM and turn_left == 0:
		ran = speed.normalized()
		ran_memory = Player.TURN_MEMORY


func try_jump() -> bool:
	if jump_buffer == 0 or coyote == 0:
		return false
	vel.y = -Player.JUMP_SPEED
	jump_buffer = 0
	coyote = 0
	jump_sync = Player.DASH_JUMP_SYNC
	jumped_from_wall = false
	if _dash_pressed():  # Espacio y Shift en el mismo step
		_boost_jump()
	elif dash_grace > 0:
		dash_jump = true
	return true


func _read_input() -> void:
	var stick := Input.get_vector("left", "right", "up", "down")
	var view := Basis(Vector3.UP, get_viewport().get_camera_3d().global_rotation.y)
	direction = (view * Vector3(stick.x, 0, stick.y)).normalized()
	jump_buffer = Player.JUMP_BUFFER if Input.is_action_just_pressed("jump") else maxi(jump_buffer - 1, 0)
	coyote = maxi(coyote - 1, 0)
	dash_cooldown = maxi(dash_cooldown - 1, 0)
	roll_cooldown = maxi(roll_cooldown - 1, 0)
	wall_lock = maxi(wall_lock - 1, 0)
	dash_grace = maxi(dash_grace - 1, 0)
	jump_sync = maxi(jump_sync - 1, 0)
	ran_memory = maxi(ran_memory - 1, 0)


func _face_direction() -> void:
	if direction != Vector3.ZERO:
		facing = direction


func _move() -> void:
	if wall_lock == 0:
		_face_direction()
	_update_turn()
	run()
	if _late_dash_jump() or try_jump() or _try_dash() or _try_roll() or combat.try_start():
		return
	if not is_on_floor() and vel.y < 0 and wall_lock == 0 and _touching_wall():
		set_state(Player.State.WALL)


func _dash_pressed() -> bool:
	return Input.is_action_just_pressed("dash") and dash_cooldown == 0


## Shift llego unos steps despues de Espacio: el salto ya hecho pasa a ser salto dash.
func _late_dash_jump() -> bool:
	if jump_sync == 0 or is_on_floor() or not _dash_pressed():
		return false
	_boost_jump()
	return true


func _boost_jump() -> void:
	dash_jump = true
	dash_cooldown = Player.DASH_COOLDOWN
	jump_sync = 0
	if jumped_from_wall:
		set_flat(facing * Player.WALL_DASH_JUMP.x)
		vel.y -= Player.WALL_DASH_JUMP.y - Player.WALL_JUMP.y
		can_air_dash = false
	else:
		set_flat(facing * Player.DASH_SPEED)


func _try_dash() -> bool:
	if not _dash_pressed() or not (is_on_floor() or can_air_dash):
		return false
	can_air_dash = is_on_floor()
	dash_grace = Player.DASH_JUMP_GRACE if is_on_floor() else 0
	dash_jump = false
	set_state(Player.State.DASH)
	return true


func _dash() -> void:
	vel = facing * Player.DASH_SPEED
	if try_jump():
		dash_jump = true
		_end_dash()
	elif combat.try_start():
		dash_cooldown = Player.DASH_COOLDOWN
	elif steps >= Player.DASH_STEPS or _blocked_ahead():
		vel = facing * Player.WALK_SPEED
		_end_dash()


func _end_dash() -> void:
	dash_cooldown = Player.DASH_COOLDOWN
	set_state(Player.State.MOVE)


func _try_roll() -> bool:
	if not Input.is_action_just_pressed("roll") or not is_on_floor() or roll_cooldown > 0:
		return false
	set_state(Player.State.ROLL)
	_set_height(Player.ROLL_HEIGHT)
	return true


func _roll() -> void:
	set_flat(facing * Player.ROLL_SPEED)
	if steps >= Player.ROLL_STEPS:
		if _has_headroom():
			set_flat(facing * Player.WALK_SPEED)
			set_state(Player.State.MOVE)
		elif direction != Vector3.ZERO:
			facing = direction  # dentro de un tunel se puede elegir la salida
		elif _blocked_ahead():
			facing = -facing


func _set_height(px: float) -> void:
	shape.height = px * PX
	$Shape.position.y = shape.height / 2


func _has_headroom() -> bool:
	return not test_move(global_transform, Vector3.UP * (Player.BODY.y * PX - shape.height))


## Chocar de frente; rozar una pared en diagonal no corta el dash.
func _blocked_ahead() -> bool:
	return is_on_wall() and get_wall_normal().dot(facing) < -0.7


func _touching_wall() -> bool:
	if not is_on_wall():
		return false
	wall = get_wall_normal()
	wall.y = 0
	wall = wall.normalized()
	return direction.dot(wall) < -0.4


func _wall() -> void:
	facing = -wall
	set_flat(-wall * 2.0)  # se mantiene pegado
	if jump_buffer > 0:
		facing = wall
		vel = facing * Player.WALL_JUMP.x + Vector3.UP * -Player.WALL_JUMP.y
		wall_lock = Player.WALL_JUMP_LOCK
		jump_buffer = 0
		jump_sync = Player.DASH_JUMP_SYNC
		jumped_from_wall = true
		if _dash_pressed():
			_boost_jump()
		set_state(Player.State.MOVE)
	elif is_on_floor() or (steps > 1 and not _touching_wall()):
		set_state(Player.State.MOVE)
