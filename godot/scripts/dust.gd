class_name Dust
extends Node2D
## Nube de polvo dibujada: varias bolas con un solo borde de tinta que se abren y se achican.

const FILL := Color(0.93, 0.9, 0.84)
const SHADE := Color(0.78, 0.74, 0.7)
const INK := Color(0.3, 0.26, 0.28)
const DRAG := 0.86

var puffs: Array[Dictionary] = []
var age := 0


static func spawn(world: Node, at: Vector2) -> Dust:
	var dust := Dust.new()
	dust.z_index = -1  # detras del jugador; el suelo le recorta la base
	world.add_child(dust)
	dust.global_position = at
	return dust


## Agrega una bola apoyada en "at". "life" en steps; velocidad en px por step.
func puff(at: Vector2, velocity: Vector2, radius: float, life: int) -> void:
	puffs.append({"at": at, "vel": velocity, "radius": radius, "life": life})


func _physics_process(_delta: float) -> void:
	age += 1
	for p in puffs:
		p.at += p.vel
		p.vel *= DRAG
	puffs = puffs.filter(func(p: Dictionary) -> bool: return age < p.life)
	if puffs.is_empty():
		queue_free()
	elif age % 2 == 0:
		queue_redraw()


func _draw() -> void:
	for p in puffs:
		draw_circle(_center(p), _radius(p) + 3.0, INK)
	for p in puffs:
		draw_circle(_center(p), _radius(p), SHADE)
	for p in puffs:  # luz arriba a la izquierda
		var r := _radius(p)
		draw_circle(_center(p) - Vector2(0.14, 0.2) * r, r * 0.8, FILL)


## La bola se apoya en su punto, asi al achicarse baja y no queda flotando.
func _center(p: Dictionary) -> Vector2:
	return p.at - Vector2(0, _radius(p) * 0.6)


func _radius(p: Dictionary) -> float:
	var t: float = float(age) / p.life
	return p.radius * minf(0.6 + t * 2.4, 1.0) * sqrt(maxf(1.0 - t, 0.0))
