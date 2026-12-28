extends Node3D
## Lluvia alrededor de la camara: gotas que caen y salpicaduras en el piso.

const AREA := Vector3(11, 0.5, 11)
const FALL := Vector3(-1.6, -15.0, 0.8)

@export var camera: Camera3D


func _ready() -> void:
	_add_drops()
	_add_splashes()


func _process(_delta: float) -> void:
	var ahead := -camera.global_basis.z
	global_position = Vector3(camera.global_position.x + ahead.x * 7.0, 0.0, camera.global_position.z + ahead.z * 7.0)


func _add_drops() -> void:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = AREA
	motion.direction = FALL.normalized()
	motion.spread = 1.0
	motion.initial_velocity_min = FALL.length() * 0.85
	motion.initial_velocity_max = FALL.length() * 1.1
	motion.gravity = Vector3.ZERO
	var drop := QuadMesh.new()
	drop.size = Vector2(0.008, 0.42)
	drop.material = _water(Color(0.62, 0.74, 0.95, 0.20))
	var drops := _particles(1700, 0.75, motion, drop)
	drops.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	drops.position.y = 10.0


func _add_splashes() -> void:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	motion.emission_box_extents = Vector3(AREA.x, 0.0, AREA.z)
	motion.direction = Vector3.UP
	motion.spread = 38.0
	motion.initial_velocity_min = 0.5
	motion.initial_velocity_max = 1.3
	motion.gravity = Vector3(0, -9.8, 0)
	var bead := QuadMesh.new()
	bead.size = Vector2.ONE * 0.02
	bead.material = _water(Color(0.72, 0.82, 1.0, 0.45))
	bead.material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	_particles(520, 0.24, motion, bead).position.y = 0.03


func _particles(amount: int, life: float, motion: ParticleProcessMaterial, mesh: Mesh) -> GPUParticles3D:
	var node := GPUParticles3D.new()
	node.amount = amount
	node.lifetime = life
	node.preprocess = life
	node.process_material = motion
	node.draw_pass_1 = mesh
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_aabb = AABB(Vector3(-14, -12, -14), Vector3(28, 26, 28))
	add_child(node)
	return node


func _water(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.albedo_color = color
	material.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA  # pegadas a la camara se verian como barras
	material.distance_fade_min_distance = 2.0
	material.distance_fade_max_distance = 5.0
	return material
