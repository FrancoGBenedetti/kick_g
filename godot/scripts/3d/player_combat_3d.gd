class_name PlayerCombat3D
extends Node
## Combo de lanza, boxeo, estocada, block y parry en 3D. Tiempos y danos de player_combat.gd;
## la hitbox siempre espera al dibujo (lo que en 2D hace F2).

signal landed(force: int, targets: Array)

## Alcance desde el centro del jugador: [adelante, medio ancho, desde, hasta] en metros.
const REACH := {
	"attack_1": [1.35, 0.95, 0.3, 1.5], "attack_2": [1.35, 0.5, 0.2, 1.9], "attack_3": [1.4, 0.5, 0.0, 1.8],
	"jab": [0.95, 0.4, 0.4, 1.5], "recto": [1.0, 0.4, 0.4, 1.5], "gancho": [0.9, 0.45, 0.4, 2.1],
}
const PUNCH_ACTIVE := 5
const AIR_LOWER := 0.9        ## en el aire la lanza tambien alcanza a quien esta mas abajo
const AIM_RANGE := 2.6        ## al atacar gira solo hacia un enemigo cercano...
const AIM_ANGLE := 0.35       ## ...si esta mas o menos al frente (coseno minimo)

var move_name := ""
var buffered := ""
var hit_list: Array = []
var block_cooldown := 0
var air_bounce_cooldown := 0
var invulnerable := 0
var boxing_guard := 0
var parries := 0
var hits_taken := 0

var thrust := DownThrust3D.new(self)

@onready var player: Player3D = get_parent()


func _physics_process(_delta: float) -> void:
	block_cooldown = maxi(block_cooldown - 1, 0)
	air_bounce_cooldown = maxi(air_bounce_cooldown - 1, 0)
	invulnerable = maxi(invulnerable - 1, 0)
	boxing_guard = maxi(boxing_guard - 1, 0)


func try_start() -> bool:
	if Input.is_action_just_pressed("thrust") and not player.is_on_floor():
		thrust.begin()
	elif Input.is_action_just_pressed("attack"):
		_begin(Player.State.ATTACK, "attack_1")
	elif Input.is_action_just_pressed("punch"):
		_begin(Player.State.PUNCH, "jab")
	elif Input.is_action_just_pressed("heavy"):
		_begin(Player.State.PUNCH, "gancho")
	elif Input.is_action_just_pressed("block") and block_cooldown == 0 and player.state != Player.State.DASH:
		_aim()
		player.set_state(Player.State.BLOCK)
	else:
		return false
	return true


func update() -> void:
	match player.state:
		Player.State.ATTACK: _attack()
		Player.State.DOWN_SLASH: thrust.update()
		Player.State.PUNCH: _punch()
		Player.State.BLOCK: _block()
		Player.State.PARRY: _parry()
		Player.State.HURT:
			player.set_flat(player.flat() * 0.8)
			if player.steps >= PlayerCombat.HITSTUN:
				player.set_state(Player.State.MOVE)


## Un golpe llega desde "from". Quien ataca decide que hacer con el resultado.
func receive_hit(from: Vector3) -> PlayerCombat.Result:
	if invulnerable > 0 or player.state in [Player.State.ROLL, Player.State.PARRY]:
		return PlayerCombat.Result.MISS
	var side := from - player.global_position
	side.y = 0
	side = side.normalized()
	if player.state == Player.State.BLOCK and side.dot(player.facing) > 0.2:
		if player.steps <= PlayerCombat.PARRY_WINDOW:
			parries += 1
			player.facing = side
			player.set_state(Player.State.PARRY)
			_slow_motion()
			return PlayerCombat.Result.PARRIED
		player.set_flat(-side * 8.0)
		return PlayerCombat.Result.BLOCKED
	hits_taken += 1
	invulnerable = 60
	player.set_state(Player.State.HURT)
	player.facing = side
	player.vel = -side * 24.0 + Vector3.UP * 8.0
	return PlayerCombat.Result.HIT


## Guarda el siguiente golpe del combo. Tambien se llama durante la pausa de impacto.
func buffer_input() -> void:
	if Input.is_action_just_pressed("thrust") and not player.is_on_floor():
		buffered = "thrust"
	elif player.state == Player.State.ATTACK and Input.is_action_just_pressed("attack"):
		buffered = "attack"
	elif player.state == Player.State.PUNCH and Input.is_action_just_pressed("punch"):
		buffered = "recto" if move_name == "jab" else "jab"
	elif player.state == Player.State.PUNCH and Input.is_action_just_pressed("heavy"):
		buffered = "gancho"


## La estocada corta cualquier golpe aereo: nunca hay que esperar a que termine.
func _cancel_into_thrust() -> bool:
	if buffered != "thrust":
		return false
	buffered = ""
	if player.is_on_floor():
		return false
	thrust.begin()
	return true


func _begin(state: Player.State, next: String) -> void:
	move_name = next
	buffered = ""
	hit_list.clear()
	boxing_guard = PlayerCombat.GUARD_STEPS if state == Player.State.PUNCH else 0
	_aim()
	player.set_state(state)


## Mira hacia donde apunta el jugador y corrige hacia el enemigo mas cercano en esa direccion.
func _aim() -> void:
	if player.direction != Vector3.ZERO:
		player.facing = player.direction
	var best := AIM_RANGE
	var toward := player.facing
	for enemy: Node3D in get_tree().get_nodes_in_group("enemy"):
		var gap := enemy.global_position - player.global_position
		if gap.y > 1.5 or gap.y < -1.5 - AIR_LOWER:
			continue
		gap.y = 0
		if gap.length() > 0.05 and gap.length() < best and gap.normalized().dot(player.facing) > AIM_ANGLE:
			best = gap.length()
			toward = gap.normalized()
	player.facing = toward


func _attack() -> void:
	var data: Dictionary = PlayerCombat.ATTACKS[move_name]
	player.brake()
	if _strike(data.delay, data.active, data) and not player.is_on_floor() and air_bounce_cooldown == 0:
		player.vel.y = maxf(player.vel.y, -PlayerCombat.AIR_BOUNCE)
		air_bounce_cooldown = PlayerCombat.AIR_BOUNCE_COOLDOWN
	buffer_input()
	if _cancel_into_thrust():
		return
	var next := PlayerCombat.COMBO.find(move_name) + 1
	if buffered != "" and next < PlayerCombat.COMBO.size() and data.total - player.steps <= PlayerCombat.COMBO_WINDOW:
		_begin(Player.State.ATTACK, PlayerCombat.COMBO[next])
	elif player.steps >= data.total:
		player.set_state(Player.State.MOVE)


func _punch() -> void:
	var data: Dictionary = PlayerCombat.PUNCHES[move_name]
	player.brake()
	_strike(data.delay, PUNCH_ACTIVE, data)
	buffer_input()
	if _cancel_into_thrust():
		return
	if buffered != "" and player.steps >= mini(data.cancel, data.total):
		_begin(Player.State.PUNCH, buffered)
	elif player.steps >= data.total:
		player.set_state(Player.State.MOVE)


func _block() -> void:
	player.brake()
	if not Input.is_action_pressed("block"):
		block_cooldown = PlayerCombat.BLOCK_COOLDOWN
		player.set_state(Player.State.MOVE)


func _parry() -> void:
	player.brake()
	if player.steps >= PlayerCombat.PARRY_STEPS or Input.is_action_just_pressed("attack"):
		if not try_start():
			player.set_state(Player.State.MOVE)


func _strike(start: int, active: int, data: Dictionary) -> bool:
	if player.steps < start or player.steps >= start + active or not hit(data.damage, data.push, _in_front):
		return false
	landed.emit(data.damage, hit_list.duplicate())
	return true


func _in_front(gap: Vector3) -> bool:
	var reach: Array = REACH[move_name]
	var bottom: float = reach[2] - (0.0 if player.is_on_floor() else AIR_LOWER)
	var ahead := gap.dot(player.facing)
	var aside := absf(gap.dot(player.facing.cross(Vector3.UP)))
	return ahead > -0.1 and ahead < reach[0] + TrainingEnemy3D.RADIUS and aside < reach[1] + TrainingEnemy3D.RADIUS \
		and gap.y < reach[3] and gap.y + TrainingEnemy3D.HEIGHT > bottom


## Golpea una sola vez a cada enemigo dentro de "area". Devuelve si toco a alguno nuevo.
func hit(damage: int, push: float, area: Callable) -> bool:
	var touched := false
	for enemy: TrainingEnemy3D in get_tree().get_nodes_in_group("enemy"):
		var gap := enemy.global_position - player.global_position
		if enemy in hit_list or not area.call(gap):
			continue
		hit_list.append(enemy)
		enemy.take_hit(damage, player.facing * push)
		_spark(enemy, damage)
		touched = true
	return touched


## Las chispas nacen en el borde del enemigo que mira al jugador y siguen el golpe.
func _spark(enemy: TrainingEnemy3D, damage: int) -> void:
	var way := player.facing
	var at := enemy.global_position - way * TrainingEnemy3D.RADIUS
	at.y = clampf(player.global_position.y + 0.95, enemy.global_position.y + 0.2, enemy.global_position.y + TrainingEnemy3D.HEIGHT)
	if player.state == Player.State.DOWN_SLASH:
		way = Vector3.UP
		at = enemy.global_position + Vector3.UP * TrainingEnemy3D.HEIGHT
	elif move_name == "gancho":
		way = (way + Vector3.UP * 2).normalized()
	Spark3D.spawn(player.get_parent(), at, way, damage)


func _slow_motion() -> void:
	var before := Engine.time_scale
	Engine.time_scale = 0.25
	await get_tree().create_timer(0.17, true, false, true).timeout
	Engine.time_scale = before
