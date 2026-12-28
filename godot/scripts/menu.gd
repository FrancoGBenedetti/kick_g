extends Control
## Elegir modo: 2D (como el juego) o 3D. Flechas y Enter, mouse o control.

const FRAME_STEPS := 6        ## steps por cuadro del dibujo 2D (10 fps)

var clock := 0
var frames: Array[Texture2D] = []

@onready var card_2d: Button = $Cards/Card2D
@onready var card_3d: Button = $Cards/Card3D
@onready var sprite: TextureRect = $Cards/Card2D/Preview
@onready var model: Node3D = $Cards/Card3D/Preview/World/Model


func _ready() -> void:
	Engine.time_scale = 1.0
	card_2d.pressed.connect(_play.bind("res://scenes/main.tscn"))
	card_3d.pressed.connect(_play.bind("res://scenes/main_3d.tscn"))
	for i in 9:
		frames.append(load("res://assets/player/idle/%02d.png" % i))
	_setup_model()
	card_2d.grab_focus()


func _setup_model() -> void:
	ToonModel.paint(model)
	for part: Node in model.find_children("*", "MeshInstance3D", true, false):
		part.visible = part.name in ["cuerpo_base", "manos_botas"]
	var animator: AnimationPlayer = model.find_child("AnimationPlayer", true, false)
	animator.get_animation("idle").loop_mode = Animation.LOOP_LINEAR
	animator.play("idle", -1, 1.0 / 3.0)


func _physics_process(delta: float) -> void:
	clock += 1
	@warning_ignore("integer_division")
	sprite.texture = frames[clock / FRAME_STEPS % frames.size()]
	model.rotation.y += delta * 0.8


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode in [KEY_2, KEY_3]:
		_play("res://scenes/main.tscn" if event.keycode == KEY_2 else "res://scenes/main_3d.tscn")


func _play(scene: String) -> void:
	get_tree().change_scene_to_file(scene)
