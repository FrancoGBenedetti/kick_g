extends Node2D
## Sala de prueba: controles, ayuda en pantalla y opciones de depuracion.

const HELP := "Flechas mover   Espacio saltar   Shift dash   Espacio+Shift salto dash   A roll\nZ lanza (x3, tambien en el aire)   Abajo+Z en el aire estocada con rebote   C block / parry   B jab-recto   X gancho   R reiniciar   Esc menu"

var slow := false

@onready var player: Player = $Player


func _enter_tree() -> void:
	Controls.register()
	Engine.time_scale = 1.0


func _process(_delta: float) -> void:
	if Input.is_action_just_pressed("restart"):
		get_tree().reload_current_scene()
		return
	if Input.is_action_just_pressed("menu"):
		get_tree().change_scene_to_file("res://scenes/menu.tscn")
		return
	if Input.is_action_just_pressed("toggle_boxes"):
		$DebugBoxes.visible = not $DebugBoxes.visible
	if Input.is_action_just_pressed("toggle_sync"):
		player.combat.synced = not player.combat.synced
	if Input.is_action_just_pressed("toggle_slow"):
		slow = not slow
		Engine.time_scale = 0.25 if slow else 1.0
	$Hud/Help.text = "%s\nF2 golpe: %s   F3 cajas: %s   F4 camara lenta: %s   |   Parries %d   Golpes recibidos %d" % [
		HELP, "sincronizado con el dibujo" if player.combat.synced else "igual al juego (primer step)",
		"si" if $DebugBoxes.visible else "no", "si" if slow else "no", player.combat.parries, player.combat.hits_taken]
