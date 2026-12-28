class_name Bullet3D
extends Node3D
## Proyectil: se puede esquivar, bloquear o devolver con un parry.

const RADIUS := 0.13
const SPEED := 14.0           ## px por step, como en 2D
const ICE := Color(0.55, 0.9, 1)

var direction := Vector3.FORWARD
var speed := SPEED
var shooter: TrainingEnemy3D
var reflected := false
var life := 180
var ball: MeshInstance3D


func _ready() -> void:
	var mesh := SphereMesh.new()
	mesh.radius = RADIUS
	mesh.height = RADIUS * 2
	ball = ToonModel.piece(mesh, Vector3.ZERO, Color(1, 0.84, 0.28))
	add_child(ball)


func _physics_process(_delta: float) -> void:
	var before := global_position
	global_position += direction * speed * Player3D.PX
	life -= 1
	if life <= 0 or _hits_level(before):
		queue_free()
	elif reflected:
		if _touches(shooter.global_position, TrainingEnemy3D.RADIUS, TrainingEnemy3D.HEIGHT):
			shooter.take_hit(3, direction * 16.0)
			Spark3D.spawn(get_parent(), global_position, direction, 3.0)
			queue_free()
	else:
		_check_player()


func _touches(base: Vector3, radius: float, height: float) -> bool:
	var gap := global_position - base
	return Vector2(gap.x, gap.z).length() < radius + RADIUS and gap.y > -RADIUS and gap.y < height + RADIUS


func _hits_level(before: Vector3) -> bool:
	var query := PhysicsRayQueryParameters3D.create(before, global_position, 1)
	return not get_world_3d().direct_space_state.intersect_ray(query).is_empty()


func _check_player() -> void:
	var player: Player3D = get_tree().get_first_node_in_group("player")
	if not _touches(player.global_position, Player3D.RADIUS, player.height()):
		return
	match player.combat.receive_hit(global_position - direction * 0.6):
		PlayerCombat.Result.PARRIED:
			reflected = true
			direction = (shooter.global_position - player.global_position).normalized()
			direction.y = 0
			speed *= 1.8
			life = 180
			ball.material_override.set_shader_parameter("light_color", ICE)
			ball.material_override.set_shader_parameter("shade_color", ICE.darkened(0.3))
			Spark3D.spawn(get_parent(), global_position, direction, 1.5, HitSpark.ICE)
		PlayerCombat.Result.BLOCKED:
			Spark3D.spawn(get_parent(), global_position, -direction, 1.0, HitSpark.ICE)
			queue_free()
		PlayerCombat.Result.HIT:
			Spark3D.spawn(get_parent(), global_position, direction, 1.5)
			queue_free()
