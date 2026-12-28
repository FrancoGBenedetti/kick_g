extends Node
## Polvo al despegar, aterrizar, arrancar el dash, derrapar y saltar desde la pared (como player_dust.gd).

const TAKEOFF := 10.0
const SOFT_LANDING := 6.0

var grounded := true
var fall_speed := 0.0
var last_state := Player.State.MOVE

@onready var player: Player3D = get_parent()


func _physics_process(_delta: float) -> void:
	var on_floor := player.is_on_floor()
	var takeoff := player.vel.y > TAKEOFF
	if last_state == Player.State.WALL and takeoff:
		_wall_kick()
	elif grounded and takeoff:
		_ring(6, 2.6, 0.13)
		if player.dash_jump:
			_kick_back()
	elif on_floor and not grounded and fall_speed > SOFT_LANDING:
		var force := minf(fall_speed / Player.MAX_FALL, 1.0)
		_ring(9, 3.5 + 4.5 * force, 0.10 + 0.09 * force)
	if on_floor and player.state == Player.State.DASH and last_state != Player.State.DASH:
		_kick_back()
	if player.turn_left > 0 and player.flat().length() > 1.0 and player.vel.dot(player.facing) < 0 and player.turn_left % 3 == 0:
		_skid()
	grounded = on_floor
	fall_speed = -player.vel.y
	last_state = player.state


func _dust(offset := Vector3.ZERO) -> Dust3D:
	var dust := Dust3D.new()
	player.get_parent().add_child(dust)
	dust.global_position = player.global_position - Vector3(0, maxf(player.vel.y, 0) * Player3D.PX, 0) + offset
	return dust


## Corona de polvo que se abre a ras de suelo.
func _ring(count: int, speed: float, radius: float) -> void:
	var dust := _dust()
	for i in count:
		var way := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / count + randf_range(-0.2, 0.2))
		var size := radius * randf_range(0.7, 1.15)
		dust.add(way * 0.18 + Vector3.UP * size * 0.5, (way * speed + Vector3.UP * 0.3) * Player3D.PX, size, randi_range(16, 23))


## Rafaga hacia atras: la bola mas grande cerca del pie y las chicas mas lejos.
func _kick_back() -> void:
	var dust := _dust()
	var side := player.facing.cross(Vector3.UP)
	for i in 5:
		var size := 0.20 - i * 0.03
		var at := -player.facing * (0.14 + i * 0.13) + side * randf_range(-0.12, 0.12) + Vector3.UP * size * 0.5
		dust.add(at, (-player.facing * (1.2 + i * 1.1) + Vector3.UP * 0.6) * Player3D.PX, size, 24 - i * 2)


## Derrape: polvo que sale del pie clavado, hacia donde venia corriendo.
func _skid() -> void:
	var way := -player.facing
	var side := way.cross(Vector3.UP)
	var dust := _dust()
	for i in 3:
		var size := randf_range(0.07, 0.13)
		dust.add(way * 0.38 + side * (i - 1) * 0.12 + Vector3.UP * size * 0.5, (way * randf_range(1.2, 2.6) + side * (i - 1) * 0.6 + Vector3.UP * 0.5) * Player3D.PX, size, randi_range(15, 20))


func _wall_kick() -> void:
	var dust := _dust(-player.facing * Player3D.RADIUS + Vector3.UP * 0.1)
	var side := player.facing.cross(Vector3.UP)
	for i in 6:
		var way := (side * cos(TAU * i / 6) + Vector3.UP * sin(TAU * i / 6))
		dust.add(way * 0.1, (way * 1.8 + player.facing * 1.4) * Player3D.PX, randf_range(0.09, 0.15), 20)
