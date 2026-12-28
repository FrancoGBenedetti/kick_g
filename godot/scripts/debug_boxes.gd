extends Node2D
## F3: muestra colision del jugador, hitbox activa y cuerpos enemigos.

@export var player: Player


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	draw_rect(player.body_rect(), Color(0.2, 0.9, 0.4), false, 3)
	for enemy in get_tree().get_nodes_in_group("enemy"):
		draw_rect(enemy.body_rect(), Color(0.3, 0.6, 1), false, 3)
	if player.combat.hitbox.has_area():
		draw_rect(player.combat.hitbox, Color(1, 0.15, 0.15, 0.4))
