class_name Player
extends CharacterBody2D
## Movimiento y estados. Velocidades en px por step a 60 steps, como en obj_player.

enum State { MOVE, DASH, ROLL, WALL, ATTACK, DOWN_SLASH, PUNCH, BLOCK, PARRY, HURT }

const WALK_SPEED := 8.0
const GROUND_ACCEL := 2.4
const GROUND_DECEL := 3.6
const GROUND_TURN := 4.0
const TURN_FROM := 6.0        ## corriendo mas rapido que esto, cambiar de sentido derrapa
const TURN_RATE := 2.0        ## px por step que gana al derrapar; GROUND_TURN lo haria casi instantaneo
const TURN_STEPS := 10        ## duracion de run_turn: casi a la mitad la velocidad pasa por cero
const TURN_MEMORY := 8        ## steps en que aun cuenta como carrera tras soltar la direccion
const AIR_ACCEL := 1.4
const AIR_DECEL := 0.6
const GRAVITY := 1.0
const MAX_FALL := 28.0
const JUMP_SPEED := -20.0
const JUMP_BUFFER := 8
const COYOTE := 6
const WALL_FALL := 4.0
const WALL_JUMP := Vector2(6, -20)
const WALL_JUMP_LOCK := 6
const DASH_SPEED := 20.0
const DASH_STEPS := 16
const DASH_COOLDOWN := 20
const DASH_JUMP_SPEED := 18.0
const DASH_JUMP_GRACE := 24   ## steps desde el inicio del dash en que saltar conserva el impulso
const DASH_JUMP_SYNC := 6     ## margen si Shift llega apenas despues del salto
const WALL_DASH_JUMP := Vector2(18, -24)
const ROLL_STEPS := 18
const ROLL_SPEED := 400.0 / ROLL_STEPS
const ROLL_COOLDOWN := 20
const BODY := Vector2(56, 140)
const ROLL_HEIGHT := 72.0

var state := State.MOVE
var steps := 0          ## steps transcurridos en el estado actual
var facing := 1
var vel := Vector2.ZERO  ## px por step
var direction := 0
var wall_side := 0
var dash_jump := false
var jump_buffer := 0
var coyote := 0
var dash_cooldown := 0
var roll_cooldown := 0
var wall_lock := 0
var can_air_dash := true
var dash_grace := 0
var jump_sync := 0       ## steps restantes para convertir el salto en salto dash
var jumped_from_wall := false
var turn_left := 0       ## steps que faltan del derrape
var ran := 0             ## hacia donde venia corriendo
var ran_memory := 0

@onready var combat: PlayerCombat = $Combat
@onready var shape: RectangleShape2D = $Shape.shape


func _physics_process(_delta: float) -> void:
	_read_input()
	match state:
		State.MOVE: _move()
		State.DASH: _dash()
		State.ROLL: _roll()
		State.WALL: _wall()
		_: combat.update()
	if state != State.DASH:
		vel.y = minf(vel.y + GRAVITY, WALL_FALL if state == State.WALL else MAX_FALL)
	velocity = vel * 60.0
	move_and_slide()
	vel = velocity / 60.0
	steps += 1
	if is_on_floor():
		coyote = COYOTE
		can_air_dash = true
		dash_jump = false


func set_state(next: State) -> void:
	if state == State.ROLL and next != State.ROLL:
		_set_height(BODY.y)
		roll_cooldown = ROLL_COOLDOWN
	state = next
	steps = 0
	turn_left = 0


func body_rect() -> Rect2:
	return Rect2(global_position - Vector2(BODY.x / 2, shape.size.y), shape.size)


func _read_input() -> void:
	direction = int(signf(Input.get_axis("left", "right")))
	jump_buffer = JUMP_BUFFER if Input.is_action_just_pressed("jump") else maxi(jump_buffer - 1, 0)
	coyote = maxi(coyote - 1, 0)
	dash_cooldown = maxi(dash_cooldown - 1, 0)
	roll_cooldown = maxi(roll_cooldown - 1, 0)
	wall_lock = maxi(wall_lock - 1, 0)
	dash_grace = maxi(dash_grace - 1, 0)
	jump_sync = maxi(jump_sync - 1, 0)
	ran_memory = maxi(ran_memory - 1, 0)


## Durante la pausa de impacto el jugador no avanza, pero las teclas no se pierden.
func queue_input() -> void:
	if Input.is_action_just_pressed("jump"):
		jump_buffer = JUMP_BUFFER
	combat.buffer_input()


func _move() -> void:
	if direction != 0 and wall_lock == 0:
		facing = direction
	_update_turn()
	_run()
	if _late_dash_jump() or try_jump() or try_dash() or _try_roll() or combat.try_start():
		return
	if not is_on_floor() and vel.y > 0 and wall_lock == 0 and _touching_wall():
		set_state(State.WALL)


## Inercia: al invertir la carrera el cuerpo sigue de largo un momento. Saltar, dash o atacar la cortan.
func _update_turn() -> void:
	turn_left = maxi(turn_left - 1, 0)
	if not is_on_floor() or direction == 0 or direction == ran:
		turn_left = 0
	if is_on_floor() and direction == -ran and ran_memory > 0:
		# Si solto la tecla un momento ya casi freno: entra al derrape por la parte que corresponde.
		turn_left = ceili((WALK_SPEED + minf(absf(vel.x), WALK_SPEED)) / (WALK_SPEED * 2) * TURN_STEPS)
		ran_memory = 0
	elif is_on_floor() and absf(vel.x) >= TURN_FROM and turn_left == 0:
		ran = int(signf(vel.x))
		ran_memory = TURN_MEMORY


func _run() -> void:
	var top := DASH_JUMP_SPEED if dash_jump else WALK_SPEED
	var target := direction * top
	var rate := AIR_ACCEL
	if is_on_floor():
		rate = GROUND_DECEL if direction == 0 else (GROUND_TURN if vel.x * target < 0 else GROUND_ACCEL)
		if turn_left > 0:
			rate = TURN_RATE
	elif wall_lock > 0:
		return
	elif dash_jump:
		rate = 0.25 if direction == 0 else 100.0  # el dash jump cambia de sentido al instante
	elif direction == 0 or vel.x * target < 0:
		rate = AIR_DECEL
	vel.x = move_toward(vel.x, target, rate)


func brake() -> void:
	if is_on_floor():
		vel.x = move_toward(vel.x, 0, GROUND_DECEL)


func try_jump() -> bool:
	if jump_buffer == 0 or coyote == 0:
		return false
	vel.y = JUMP_SPEED
	jump_buffer = 0
	coyote = 0
	jump_sync = DASH_JUMP_SYNC
	jumped_from_wall = false
	if _dash_pressed():  # Espacio y Shift en el mismo step
		_boost_jump()
	elif dash_grace > 0:
		dash_jump = true
	return true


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
	dash_cooldown = DASH_COOLDOWN
	jump_sync = 0
	if jumped_from_wall:
		vel.x = facing * WALL_DASH_JUMP.x
		vel.y += WALL_DASH_JUMP.y - WALL_JUMP.y  # misma altura aunque Shift llegue tarde
		can_air_dash = false
	else:
		vel.x = facing * DASH_SPEED


func try_dash() -> bool:
	if not Input.is_action_just_pressed("dash") or dash_cooldown > 0 or not (is_on_floor() or can_air_dash):
		return false
	can_air_dash = is_on_floor()
	dash_grace = DASH_JUMP_GRACE if is_on_floor() else 0
	dash_jump = false
	set_state(State.DASH)
	return true


func _dash() -> void:
	vel = Vector2(facing * DASH_SPEED, 0)
	if try_jump():
		dash_jump = true
		_end_dash()
	elif combat.try_start():
		dash_cooldown = DASH_COOLDOWN
	elif steps >= DASH_STEPS or is_on_wall():
		vel.x = facing * WALK_SPEED
		_end_dash()


func _end_dash() -> void:
	dash_cooldown = DASH_COOLDOWN
	set_state(State.MOVE)


func _try_roll() -> bool:
	if not Input.is_action_just_pressed("roll") or not is_on_floor() or roll_cooldown > 0:
		return false
	set_state(State.ROLL)
	_set_height(ROLL_HEIGHT)
	return true


func _roll() -> void:
	vel.x = facing * ROLL_SPEED
	if steps >= ROLL_STEPS:
		vel.x = facing * WALK_SPEED
		if _has_headroom():
			set_state(State.MOVE)
		elif is_on_wall():
			facing = -facing  # sin salida: vuelve por donde entro


func _set_height(height: float) -> void:
	shape.size.y = height
	$Shape.position.y = -height / 2


func _has_headroom() -> bool:
	var query := PhysicsShapeQueryParameters2D.new()
	var full := RectangleShape2D.new()
	full.size = BODY - Vector2(2, 4)
	query.shape = full
	query.transform = Transform2D(0, global_position - Vector2(0, BODY.y / 2))
	query.exclude = [get_rid()]
	return get_world_2d().direct_space_state.intersect_shape(query, 1).is_empty()


func _touching_wall() -> bool:
	if not is_on_wall():
		return false
	wall_side = -int(signf(get_wall_normal().x))
	return direction == wall_side


func _wall() -> void:
	facing = wall_side
	vel.x = wall_side * 2.0  # se mantiene pegado
	if jump_buffer > 0:
		facing = -wall_side
		vel = Vector2(facing * WALL_JUMP.x, WALL_JUMP.y)
		wall_lock = WALL_JUMP_LOCK
		jump_buffer = 0
		jump_sync = DASH_JUMP_SYNC
		jumped_from_wall = true
		if _dash_pressed():
			_boost_jump()
		set_state(State.MOVE)
	elif is_on_floor() or (steps > 1 and not _touching_wall()):
		set_state(State.MOVE)
