extends Node2D
## Lluvia que sigue a la camara, con salpicaduras en el piso.

const FALL := Vector2(170, 1500)
const FLOOR_Y := 902.0

@export var camera: Camera2D

var splashes: GPUParticles2D


func _ready() -> void:
	var drops := _particles(420, 0.95, Vector3(1250, 20, 0), Color(0.62, 0.74, 0.95, 0.22), Vector2(2, 46))
	drops.position.y = -640
	var fall: ParticleProcessMaterial = drops.process_material
	fall.direction = Vector3(FALL.x, FALL.y, 0).normalized()
	fall.spread = 0.6
	fall.initial_velocity_min = FALL.length() * 0.85
	fall.initial_velocity_max = FALL.length() * 1.15
	fall.particle_flag_align_y = true
	splashes = _particles(130, 0.24, Vector3(1100, 16, 0), Color(0.72, 0.82, 1.0, 0.5), Vector2(3, 3))
	var jump: ParticleProcessMaterial = splashes.process_material
	jump.direction = Vector3(0, -1, 0)
	jump.spread = 40.0
	jump.initial_velocity_min = 50.0
	jump.initial_velocity_max = 130.0
	jump.gravity = Vector3(0, 980, 0)


func _process(_delta: float) -> void:
	global_position = camera.get_screen_center_position()
	splashes.global_position.y = FLOOR_Y - 14.0


func _particles(amount: int, life: float, box: Vector3, color: Color, drop: Vector2) -> GPUParticles2D:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = box
	motion.particle_flag_disable_z = true
	motion.gravity = Vector3.ZERO
	var picture := Image.create_empty(int(drop.x), int(drop.y), false, Image.FORMAT_RGBA8)
	picture.fill(color)
	var node := GPUParticles2D.new()
	node.amount = amount
	node.lifetime = life
	node.preprocess = life
	node.texture = ImageTexture.create_from_image(picture)
	node.process_material = motion
	node.visibility_rect = Rect2(-1500, -900, 3000, 2400)
	add_child(node)
	return node
