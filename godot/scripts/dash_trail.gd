extends Node
## Estela del dash y del salto dash: copias congeladas y azuladas del jugador que se desvanecen.
## Mismos valores que afterimage_* en obj_player.

const RATE := 2           ## una copia cada 2 steps
const ALPHA := 0.85
const FADE := 0.045       ## por step, unos 19 steps de vida
const BACK := 24.0        ## px hacia atras, para que no quede tapada
const MAX_GHOSTS := 14
const TINT := Color8(160, 210, 255)

@export var visual: AnimatedSprite2D

var ghosts: Array[Sprite2D] = []

@onready var player: Player = get_parent()


func _physics_process(_delta: float) -> void:
	for ghost in ghosts.duplicate():
		ghost.modulate.a -= FADE
		if ghost.modulate.a <= 0:
			ghosts.erase(ghost)
			ghost.queue_free()
	if _active() and Engine.get_physics_frames() % RATE == 0 and ghosts.size() < MAX_GHOSTS:
		_spawn()


func _active() -> bool:
	return player.state == Player.State.DASH or (player.state == Player.State.MOVE and player.dash_jump and not player.is_on_floor())


func _spawn() -> void:
	var ghost := Sprite2D.new()
	ghost.texture = visual.sprite_frames.get_frame_texture(visual.animation, visual.frame)
	ghost.centered = false
	ghost.offset = visual.offset
	ghost.scale = visual.scale
	ghost.rotation = visual.rotation
	ghost.position = player.position + visual.position - Vector2(player.facing * BACK, 0)
	ghost.modulate = Color(TINT, ALPHA)
	ghost.z_index = -1  # siempre detras del jugador
	player.get_parent().add_child(ghost)
	ghosts.append(ghost)
