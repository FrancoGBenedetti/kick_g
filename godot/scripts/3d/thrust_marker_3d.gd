extends Label3D
## Flecha sobre el enemigo que recibiria la estocada si se pulsa ahora.

@export var player: Player3D

var clock := 0


func _physics_process(_delta: float) -> void:
	clock += 1
	var enemy := player.combat.thrust.target()
	visible = enemy != null
	if visible:
		global_position = enemy.global_position + Vector3.UP * (TrainingEnemy3D.HEIGHT + 0.35 + 0.06 * sin(clock * 0.3))
