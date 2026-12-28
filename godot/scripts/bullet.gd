extends Node2D
## Proyectil: se puede esquivar, bloquear o devolver con un parry.

const RADIUS := 12.0

var direction := -1
var speed := 14.0
var shooter: TrainingEnemy
var reflected := false
var life := 180


func _physics_process(_delta: float) -> void:
	position.x += direction * speed
	life -= 1
	var box := Rect2(global_position - Vector2.ONE * RADIUS, Vector2.ONE * RADIUS * 2)
	if life <= 0:
		queue_free()
	elif reflected:
		if box.intersects(shooter.body_rect()):
			shooter.take_hit(3, direction * 16.0)
			HitSpark.spawn(get_parent(), global_position, Vector2(direction, 0), 3.0)
			queue_free()
	else:
		_check_player(box)


func _check_player(box: Rect2) -> void:
	var player: Player = get_tree().get_first_node_in_group("player")
	if not box.intersects(player.body_rect()):
		return
	match player.combat.receive_hit(global_position.x - direction * 60):
		PlayerCombat.Result.PARRIED:
			reflected = true
			direction = -direction
			speed *= 1.8
			life = 180
			queue_redraw()
		PlayerCombat.Result.BLOCKED:
			HitSpark.spawn(get_parent(), global_position, Vector2(-direction, 0), 1.0, HitSpark.ICE)
			queue_free()
		PlayerCombat.Result.HIT:
			HitSpark.spawn(get_parent(), global_position, Vector2(direction, 0), 1.5)
			queue_free()


func _draw() -> void:
	draw_circle(Vector2.ZERO, RADIUS + 3, Color(0.14, 0.11, 0.14))
	draw_circle(Vector2.ZERO, RADIUS, Color(0.55, 0.9, 1) if reflected else Color(1, 0.84, 0.28))
