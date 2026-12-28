class_name DownSlash
extends RefCounted
## Estocada hacia abajo (DOWN_SLASH de obj_player): dura mientras se mantengan Abajo + ataque
## y rebota en cada enemigo que toca.

const BOX := Rect2(-30, -1, 60, 90)
const DAMAGE := 2
const BOUNCE := -16.0
const REARM := 6      ## steps sin hitbox despues de cada rebote
const TIMEOUT := 30   ## steps con hitbox activa y sin tocar nada

var combat: PlayerCombat
var bounces := 0      ## rebotes encadenados en esta estocada
var rearm := 0
var left := 0


func _init(owner: PlayerCombat) -> void:
	combat = owner


func begin() -> void:
	bounces = 0
	rearm = 0
	_arm()
	combat.player.set_state(Player.State.DOWN_SLASH)


func update() -> void:
	var player := combat.player
	combat.hitbox = Rect2()
	var held := Input.is_action_pressed("down") and Input.is_action_pressed("attack")
	if player.is_on_floor() or not held or left == 0:
		player.set_state(Player.State.MOVE)
	elif rearm > 0:
		rearm -= 1
	elif combat.hit_enemies(BOX, DAMAGE, 0.0):
		combat.landed.emit(1, combat.hit_list.duplicate())  # pausa corta, para no frenar la cadena
		player.vel.y = BOUNCE
		player.steps = 0  # reinicia la animacion de rebote
		bounces += 1
		rearm = REARM
		_arm()
	else:
		left -= 1


func _arm() -> void:
	left = TIMEOUT
	combat.hit_list.clear()
