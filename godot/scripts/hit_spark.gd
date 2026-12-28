class_name HitSpark
extends Node2D
## Estallido de particulas: chispas que salen hacia donde va el golpe, frenan, caen y se apagan.

const DRAG := 0.87
const GRAVITY := 0.4
const FLASH_STEPS := 5
## Color segun la edad: de recien encendida a casi apagada. [borde, centro]
const FIRE := [
	[Color(1, 0.72, 0.15), Color(1, 1, 0.92)], [Color(1, 0.5, 0.08), Color(1, 0.93, 0.5)],
	[Color(0.93, 0.26, 0.08), Color(1, 0.66, 0.2)], [Color(0.55, 0.1, 0.12), Color(0.9, 0.3, 0.1)]]
const ICE := [
	[Color(0.3, 0.7, 1), Color(1, 1, 1)], [Color(0.2, 0.55, 1), Color(0.75, 0.95, 1)],
	[Color(0.15, 0.35, 0.85), Color(0.45, 0.8, 1)], [Color(0.15, 0.2, 0.5), Color(0.3, 0.5, 0.9)]]

var sparks: Array[Dictionary] = []
var palette := FIRE
var power := 1.0
var push := Vector2.RIGHT
var age := 0


## "force": 1 golpe normal, 2 golpe fuerte, 3 disparo devuelto.
static func spawn(world: Node, at: Vector2, direction: Vector2, force: float, colors := FIRE) -> void:
	var burst := HitSpark.new()
	burst.palette = colors
	burst.power = 0.7 + 0.3 * force
	burst.push = direction
	burst.z_index = 2
	burst._fill(int(18 + 10 * force))
	world.add_child(burst)
	burst.global_position = at


func _fill(count: int) -> void:
	for i in count:
		var forward := i % 4 != 0  # una de cada cuatro salta hacia cualquier lado
		var angle := randfn(0.0, 0.5) if forward else randf_range(-PI, PI)
		var speed := randf_range(6.0, 30.0) if forward else randf_range(4.0, 12.0)
		sparks.append({
			"at": Vector2.ZERO, "vel": push.rotated(angle) * speed * power,
			"width": lerpf(1.2, 5.0, pow(randf(), 2)) * power, "life": randi_range(12, 30)})


func _physics_process(_delta: float) -> void:
	age += 1
	for s in sparks:
		s.at += s.vel
		s.vel = s.vel * DRAG + Vector2(0, GRAVITY)
	sparks = sparks.filter(func(s: Dictionary) -> bool: return age < s.life)
	queue_redraw()
	if sparks.is_empty():
		queue_free()


func _draw() -> void:
	if age < FLASH_STEPS:
		_draw_flash(1.0 - float(age) / FLASH_STEPS)
	for s in sparks:
		var t: float = float(age) / s.life
		var colors: Array = palette[mini(int(t * palette.size()), palette.size() - 1)]
		var width: float = s.width * (1.0 - t * t)
		_draw_streak(s.at, s.vel, width + 1.8, colors[0])
		_draw_streak(s.at, s.vel * 0.7, width * 0.6, colors[1])


## Destello breve: un nucleo claro con halo que se cierra en pocos steps.
func _draw_flash(strength: float) -> void:
	draw_circle(Vector2.ZERO, 40.0 * power * strength, Color(palette[0][0], 0.35))
	draw_circle(Vector2.ZERO, 24.0 * power * strength, Color(palette[0][0], 0.7))
	draw_circle(Vector2.ZERO, 14.0 * power * strength, palette[0][1])


## Cabeza redonda y cola que se afina; mientras mas rapida, mas larga, sin pasar del punto de impacto.
func _draw_streak(at: Vector2, vel: Vector2, width: float, color: Color) -> void:
	draw_circle(at, width, color)
	var tail := vel.normalized() * minf(vel.length() * 1.6, at.length() * 0.6)
	if tail.length() > width + 0.5:
		var side := tail.orthogonal().normalized() * width
		draw_colored_polygon(PackedVector2Array([at + side, at - side, at - tail]), color)
