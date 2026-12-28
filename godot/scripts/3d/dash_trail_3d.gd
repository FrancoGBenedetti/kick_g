extends Node
## Estela del dash y del salto dash: siluetas congeladas del personaje que se desvanecen.

const RATE := 3
const ALPHA := 0.7
const FADE := 0.045           ## por step
const COUNT := 8              ## copias que se reutilizan
const GHOST := preload("res://shaders/ghost.gdshader")

@export var visual: PlayerVisual3D

var ghosts: Array[Dictionary] = []
var next := 0

@onready var player: Player3D = get_parent()


func _ready() -> void:
	await get_tree().process_frame  # el modelo tiene que estar listo antes de copiarlo
	for i in COUNT:
		ghosts.append(_make())


func _physics_process(_delta: float) -> void:
	for ghost in ghosts:
		ghost.alpha = maxf(ghost.alpha - FADE, 0.0)
		ghost.skeleton.visible = ghost.alpha > 0
		ghost.material.set_shader_parameter("alpha", ghost.alpha)
	if _active() and Engine.get_physics_frames() % RATE == 0 and not ghosts.is_empty():
		_leave(ghosts[next])
		next = (next + 1) % COUNT


func _active() -> bool:
	return player.state == Player.State.DASH or (player.state == Player.State.MOVE and player.dash_jump and not player.is_on_floor())


func _leave(ghost: Dictionary) -> void:
	var from := visual.skeleton
	var to: Skeleton3D = ghost.skeleton
	to.global_transform = from.global_transform
	for bone in from.get_bone_count():
		to.set_bone_pose_position(bone, from.get_bone_pose_position(bone))
		to.set_bone_pose_rotation(bone, from.get_bone_pose_rotation(bone))
	ghost.alpha = ALPHA


func _make() -> Dictionary:
	var skeleton: Skeleton3D = visual.skeleton.duplicate()
	for child in skeleton.get_children():
		if child.name != "silueta":
			skeleton.remove_child(child)
			child.free()
	var material := ShaderMaterial.new()
	material.shader = GHOST
	var body: MeshInstance3D = skeleton.get_node("silueta")
	body.material_override = material
	body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.show()
	skeleton.hide()
	skeleton.top_level = true
	add_child(skeleton)
	return {"skeleton": skeleton, "material": material, "alpha": 0.0}
