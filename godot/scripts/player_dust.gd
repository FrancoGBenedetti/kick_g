extends Node
## Observa al jugador y levanta polvo al despegar, aterrizar, arrancar el dash, derrapar y saltar desde la pared.

const TAKEOFF := -10.0     ## velocidad vertical que cuenta como salto
const SOFT_LANDING := 6.0  ## por debajo de esta caida no levanta polvo

var grounded := true
var fall_speed := 0.0
var last_state := Player.State.MOVE

@onready var player: Player = get_parent()


func _physics_process(_delta: float) -> void:
	var on_floor := player.is_on_floor()
	var takeoff := player.vel.y < TAKEOFF
	if last_state == Player.State.WALL and takeoff:
		_wall_kick()
	elif grounded and takeoff:
		_jump()
	elif on_floor and not grounded and fall_speed > SOFT_LANDING:
		_land(minf(fall_speed / Player.MAX_FALL, 1.0))
	if on_floor and player.state == Player.State.DASH and last_state != Player.State.DASH:
		_dash()
	if player.turn_left > 0 and absf(player.vel.x) > 1.0 and player.vel.x * player.facing < 0 and player.turn_left % 3 == 0:
		_skid()
	grounded = on_floor
	fall_speed = player.vel.y
	last_state = player.state


## Nace donde estaba el jugador antes de moverse en este step, pegado al suelo o la pared.
func _dust(offset := Vector2.ZERO) -> Dust:
	return Dust.spawn(player.get_parent(), player.global_position - Vector2(0, minf(player.vel.y, 0.0)) + offset)


## Salto recto: a ambos lados. Con velocidad, el polvo queda atras.
func _jump() -> void:
	var dust := _dust()
	var back := -player.vel.x * 0.2
	for side: int in [-1, 1]:
		dust.puff(Vector2(side * 20, 0), Vector2(side * 2.6 + back, 0), 13, 17)
		dust.puff(Vector2(side * 7, 0), Vector2(side * 1.2 + back * 0.7, -0.3), 18, 21)
	if player.dash_jump:
		_kick_back(dust, 1.0)


func _land(force: float) -> void:
	var dust := _dust()
	for side: int in [-1, 1]:
		dust.puff(Vector2(side * 30, 0), Vector2(side * (4.0 + 5.0 * force), 0), 9 + 7 * force, 18)
		dust.puff(Vector2(side * 20, 0), Vector2(side * (3.0 + 4.0 * force), -0.3), 14 + 10 * force, 23)
		dust.puff(Vector2(side * 10, 0), Vector2(side * (1.6 + 2.4 * force), -0.5), 11 + 8 * force, 20)


func _dash() -> void:
	_kick_back(_dust(), 1.0)


## Rafaga hacia atras: la bola mas grande cerca del pie y las chicas mas lejos.
func _kick_back(dust: Dust, force: float) -> void:
	for i in 4:
		dust.puff(Vector2(-player.facing * (14 + i * 13), 0), Vector2(-player.facing * (1.2 + i * 1.1) * force, -0.7 + i * 0.2), 22 - i * 4, 24 - i * 2)


## Derrape: polvo que sale del pie clavado, hacia donde venia corriendo.
func _skid() -> void:
	var way := -player.facing
	var dust := _dust()
	dust.puff(Vector2(way * 40, 0), Vector2(way * 2.4, -0.5), 13, 20)
	dust.puff(Vector2(way * 26, 0), Vector2(way * 1.0, -0.2), 9, 16)


func _wall_kick() -> void:
	var dust := _dust(Vector2(-player.facing * Player.BODY.x / 2, -10))
	for i: int in [-1, 0, 1]:
		dust.puff(Vector2(player.facing * 4, i * 14), Vector2(player.facing * 1.8, i * 1.8), 17 - absi(i) * 4, 20)
