class_name PlayerCombat
extends Node
## Combo de lanza, boxeo, block, parry y dano recibido.

## El golpe llego en el dibujo (no solo en la hitbox): momento de la pausa y el temblor.
signal landed(force: int, targets: Array)

enum Result { MISS, HIT, BLOCKED, PARRIED }

## Duraciones de obj_player. "delay" = step en que el golpe llega en el dibujo.
const ATTACKS := {
	"attack_1": {"total": 20, "active": 6, "delay": 6, "damage": 1, "push": 1.5},
	"attack_2": {"total": 22, "active": 7, "delay": 3, "damage": 1, "push": 1.5},
	"attack_3": {"total": 28, "active": 10, "delay": 5, "damage": 2, "push": 14.0},
}
const COMBO := ["attack_1", "attack_2", "attack_3"]
const COMBO_WINDOW := 13
const PUNCHES := {
	"jab": {"total": 16, "start": 4, "delay": 4, "cancel": 8, "damage": 1, "push": 3.0, "box": Rect2(0, -118, 90, 75)},
	"recto": {"total": 20, "start": 8, "delay": 8, "cancel": 12, "damage": 1, "push": 5.0, "box": Rect2(0, -118, 90, 75)},
	"gancho": {"total": 18, "start": 4, "delay": 6, "cancel": 99, "damage": 2, "push": 6.0, "box": Rect2(0, -200, 85, 140)},
}
const SPEAR_BOX := Rect2(27, -139, 82, 82)
const AIR_BOUNCE := -5.0        ## golpear en el aire sostiene al jugador
const AIR_BOUNCE_COOLDOWN := 8
const PARRY_WINDOW := 8
const PARRY_STEPS := 18
const BLOCK_COOLDOWN := 20
const HITSTUN := 20
const GUARD_STEPS := 300

var move_name := ""       ## golpe en curso; coincide con el nombre de la animacion
var buffered := ""
var hit_list: Array = []
var contact := 0          ## fuerza de un golpe que ya conecto y espera a que llegue la lanza
var hitbox := Rect2()     ## en el mundo; vacia si no esta activa
var synced := false       ## F2: la hitbox espera al dibujo
var block_cooldown := 0
var air_bounce_cooldown := 0
var invulnerable := 0
var boxing_guard := 0     ## steps que queda en guardia de boxeo
var parries := 0
var hits_taken := 0

var down_slash := DownSlash.new(self)

@onready var player: Player = get_parent()


func _physics_process(_delta: float) -> void:
	block_cooldown = maxi(block_cooldown - 1, 0)
	air_bounce_cooldown = maxi(air_bounce_cooldown - 1, 0)
	invulnerable = maxi(invulnerable - 1, 0)
	boxing_guard = maxi(boxing_guard - 1, 0)
	if player.state not in [Player.State.ATTACK, Player.State.DOWN_SLASH, Player.State.PUNCH]:
		hitbox = Rect2()


func try_start() -> bool:
	if Input.is_action_just_pressed("attack") and Input.is_action_pressed("down") and not player.is_on_floor():
		down_slash.begin()
	elif Input.is_action_just_pressed("attack"):
		_begin(Player.State.ATTACK, "attack_1")
	elif Input.is_action_just_pressed("punch"):
		_begin(Player.State.PUNCH, "jab")
	elif Input.is_action_just_pressed("heavy"):
		_begin(Player.State.PUNCH, "gancho")
	elif Input.is_action_just_pressed("block") and block_cooldown == 0 and player.state != Player.State.DASH:
		player.set_state(Player.State.BLOCK)
	else:
		return false
	return true


func update() -> void:
	match player.state:
		Player.State.ATTACK: _attack()
		Player.State.DOWN_SLASH: down_slash.update()
		Player.State.PUNCH: _punch()
		Player.State.BLOCK: _block()
		Player.State.PARRY: _parry()
		Player.State.HURT:
			player.vel.x *= 0.8
			if player.steps >= HITSTUN:
				player.set_state(Player.State.MOVE)


## Un golpe llega al jugador. Quien ataca decide que hacer con el resultado.
func receive_hit(from_x: float) -> Result:
	if invulnerable > 0 or player.state == Player.State.ROLL or player.state == Player.State.PARRY:
		return Result.MISS
	var side := int(signf(from_x - player.global_position.x))
	if player.state == Player.State.BLOCK and side == player.facing:
		if player.steps <= PARRY_WINDOW:
			parries += 1
			player.set_state(Player.State.PARRY)
			_slow_motion()
			return Result.PARRIED
		player.vel.x = -side * 8.0
		return Result.BLOCKED
	hits_taken += 1
	invulnerable = 60
	player.set_state(Player.State.HURT)
	player.vel = Vector2(-side * 24.0, -8.0)
	return Result.HIT


func _begin(state: Player.State, next: String) -> void:
	move_name = next
	buffered = ""
	hit_list.clear()
	contact = 0
	hitbox = Rect2()
	boxing_guard = GUARD_STEPS if state == Player.State.PUNCH else 0
	if player.direction != 0:
		player.facing = player.direction
	player.set_state(state)


func _attack() -> void:
	var data: Dictionary = ATTACKS[move_name]
	var start: int = data.delay if synced else 0
	player.brake()
	if _strike(SPEAR_BOX, start, data.active, data):
		_air_bounce()
		contact = data.damage
	_land_contact(data.delay)
	buffer_input()
	var next := COMBO.find(move_name) + 1
	if buffered != "" and next < COMBO.size() and data.total - player.steps <= COMBO_WINDOW:
		_begin(Player.State.ATTACK, COMBO[next])
	elif player.steps >= data.total:
		player.set_state(Player.State.MOVE)


func _punch() -> void:
	var data: Dictionary = PUNCHES[move_name]
	player.brake()
	if _strike(data.box, data.start, 5, data):
		contact = data.damage
	_land_contact(data.delay)
	buffer_input()
	if buffered != "" and player.steps >= mini(data.cancel, data.total):
		_begin(Player.State.PUNCH, buffered)
	elif player.steps >= data.total:
		player.set_state(Player.State.MOVE)


## Avisa que el golpe llego cuando el dibujo muestra el contacto.
func _land_contact(delay: int) -> void:
	if contact > 0 and player.steps >= delay:
		landed.emit(contact, hit_list.duplicate())
		contact = 0


## Guarda el siguiente golpe del combo. Tambien se llama durante la pausa de impacto.
func buffer_input() -> void:
	if player.state == Player.State.ATTACK and Input.is_action_just_pressed("attack"):
		buffered = "attack"
	elif player.state == Player.State.PUNCH and Input.is_action_just_pressed("punch"):
		buffered = "recto" if move_name == "jab" else "jab"
	elif player.state == Player.State.PUNCH and Input.is_action_just_pressed("heavy"):
		buffered = "gancho"


func _block() -> void:
	player.brake()
	if not Input.is_action_pressed("block"):
		block_cooldown = BLOCK_COOLDOWN
		player.set_state(Player.State.MOVE)


func _parry() -> void:
	player.brake()
	if player.steps >= PARRY_STEPS or Input.is_action_just_pressed("attack"):
		if not try_start():
			player.set_state(Player.State.MOVE)


func _air_bounce() -> void:
	if not player.is_on_floor() and air_bounce_cooldown == 0:
		player.vel.y = minf(player.vel.y, AIR_BOUNCE)
		air_bounce_cooldown = AIR_BOUNCE_COOLDOWN


func _strike(box: Rect2, start: int, active: int, data: Dictionary) -> bool:
	hitbox = Rect2()
	return player.steps >= start and player.steps < start + active and hit_enemies(box, data.damage, player.facing * data.push)


## Coloca la hitbox y golpea una sola vez a cada enemigo de hit_list. Devuelve si toco a alguno nuevo.
func hit_enemies(box: Rect2, damage: int, push: float) -> bool:
	var landed := false
	var x := box.position.x if player.facing > 0 else -box.end.x
	hitbox = Rect2(player.global_position + Vector2(x, box.position.y), box.size)
	for enemy in get_tree().get_nodes_in_group("enemy"):
		if enemy not in hit_list and hitbox.intersects(enemy.body_rect()):
			hit_list.append(enemy)
			enemy.take_hit(damage, push)
			_spark(hitbox.intersection(enemy.body_rect()).get_center(), damage)
			landed = true
	return landed


## Las chispas salen hacia donde pega el golpe: adelante, arriba en el gancho y abajo en la estocada.
func _spark(at: Vector2, damage: int) -> void:
	var way := Vector2(player.facing, 0)
	if player.state == Player.State.DOWN_SLASH:
		way = Vector2.UP
	elif move_name == "gancho":
		way = Vector2(player.facing, -2).normalized()
	HitSpark.spawn(player.get_parent(), at, way, damage)


func _slow_motion() -> void:
	var before := Engine.time_scale
	Engine.time_scale = 0.25
	await get_tree().create_timer(0.17, true, false, true).timeout
	Engine.time_scale = before
