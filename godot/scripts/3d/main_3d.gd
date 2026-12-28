extends Node3D
## Sala de prueba en 3D: controles, mouse, ayuda y opciones.

const HELP := "WASD o flechas mover   Mouse camara   Espacio saltar   Shift dash   Espacio+Shift salto dash   Q roll\nClic izq o Z lanza (x3)   E en el aire: estocada, mantener rebota   X gancho   Clic der o C block / parry   F o B jab-recto"

var slow := false

@onready var player: Player3D = $Player


func _enter_tree() -> void:
	Controls.register(true)
	Engine.time_scale = 1.0
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _exit_tree() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Engine.time_scale = 1.0


func _process(_delta: float) -> void:
	if Input.is_action_just_pressed("menu"):
		get_tree().change_scene_to_file("res://scenes/menu.tscn")
		return
	if Input.is_action_just_pressed("restart"):
		get_tree().reload_current_scene()
		return
	if Input.is_action_just_pressed("toggle_slow"):
		slow = not slow
		Engine.time_scale = 0.25 if slow else 1.0
	$Hud/Help.text = "%s\nR reiniciar   F4 camara lenta: %s   Esc menu   |   Parries %d   Golpes recibidos %d" % [
		HELP, "si" if slow else "no", player.combat.parries, player.combat.hits_taken]
