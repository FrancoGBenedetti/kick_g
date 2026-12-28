class_name TrainingEnemy
extends Node2D
## Muneco de practica. Con "shoots" activo dispara para probar block y parry.

const BULLET := preload("res://scripts/bullet.gd")
const SIZE := Vector2(70, 140)
const RANGE := 1100.0
const PERIOD := 110
const WARNING := 30

@export var shoots := false

var home := 0.0
var push := 0.0
var flash := 0
var clock := 0
var facing := -1


func _ready() -> void:
	add_to_group("enemy")
	home = position.x


func body_rect() -> Rect2:
	return Rect2(global_position - Vector2(SIZE.x / 2, SIZE.y), SIZE)


func take_hit(damage: int, knockback: float) -> void:
	push = knockback
	flash = 8
	clock = 0
	_popup(str(damage))


func _physics_process(_delta: float) -> void:
	position.x += push
	push *= 0.85
	if absf(push) < 0.2:
		position.x = move_toward(position.x, home, 2.0)
	flash = maxi(flash - 1, 0)
	if shoots:
		_aim()
	queue_redraw()


func _aim() -> void:
	var player: Player = get_tree().get_first_node_in_group("player")
	var gap := player.global_position.x - global_position.x
	facing = 1 if gap > 0 else -1
	clock = clock + 1 if absf(gap) < RANGE else 0
	if clock >= PERIOD:
		clock = 0
		var bullet := BULLET.new()
		bullet.direction = facing
		bullet.shooter = self
		bullet.position = position + Vector2(facing * 50, -98)
		get_parent().add_child(bullet)


func _popup(text: String) -> void:
	var label := Label.new()
	label.text = text
	label.position = Vector2(-14, -210)
	label.add_theme_font_size_override("font_size", 44)
	add_child(label)
	var tween := create_tween()
	tween.tween_property(label, "position:y", -270.0, 0.5)
	tween.tween_callback(label.queue_free)


func _draw() -> void:
	var body := Color.WHITE if flash > 0 else (Color(0.62, 0.25, 0.25) if shoots else Color(0.72, 0.58, 0.38))
	var ink := Color(0.14, 0.11, 0.14)
	for grow: float in [4.0, 0.0]:
		var tone := ink if grow > 0 else body
		draw_rect(Rect2(-8, -40, 16, 40).grow(grow), tone.darkened(0.2))
		draw_rect(Rect2(-30, -110, 60, 74).grow(grow), tone)
		draw_circle(Vector2(0, -126), 24 + grow, tone)
	if shoots:
		draw_rect(Rect2(10 if facing > 0 else -54, -106, 44, 16), ink)
		if clock > PERIOD - WARNING:  # aviso antes del disparo
			draw_circle(Vector2(facing * 58, -98), 6.0 + (clock - PERIOD + WARNING) * 0.4, Color(1, 0.84, 0.28))
