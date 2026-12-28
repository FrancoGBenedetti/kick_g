class_name Fire3D
extends Node3D
## Llama con luz que tiembla y chispas que suben. El fierro que la sostiene esta en el modelo del castillo.

const FLAME := preload("res://shaders/flame.gdshader")
const COLOR := Color(1.0, 0.56, 0.24)

@export var size := 0.75            ## alto de la llama, en metros
@export var energy := 3.2
@export var reach := 10.0
@export var shadows := false        ## cuesta caro: solo en los fuegos que mas se ven

var light := OmniLight3D.new()
var clock := randf() * 100.0


func _ready() -> void:
	add_to_group("fire")
	_add_light()
	_add_flame()
	_add_embers()


func _process(delta: float) -> void:
	clock += delta
	var shiver := sin(clock * 11.0) * 0.5 + sin(clock * 17.3 + 1.0) * 0.3 + sin(clock * 5.1) * 0.4
	light.light_energy = energy * (1.0 + shiver * 0.11)


func _add_light() -> void:
	light.light_color = COLOR
	light.omni_range = reach
	light.omni_attenuation = 1.25
	light.light_size = 0.12
	light.light_volumetric_fog_energy = 2.6
	light.shadow_enabled = shadows
	light.shadow_blur = 1.5
	light.position.y = size * 0.55
	add_child(light)


func _add_flame() -> void:
	var quad := QuadMesh.new()
	quad.size = Vector2(size * 0.85, size)
	quad.center_offset.y = size * 0.42
	quad.material = ShaderMaterial.new()
	quad.material.shader = FLAME
	quad.material.set_shader_parameter("blotch", load(CastleModel.BLOTCH))
	var flame := MeshInstance3D.new()
	flame.mesh = quad
	flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(flame)


func _add_embers() -> void:
	var motion := ParticleProcessMaterial.new()
	motion.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	motion.emission_sphere_radius = size * 0.15
	motion.direction = Vector3.UP
	motion.spread = 18.0
	motion.initial_velocity_min = 0.6
	motion.initial_velocity_max = 1.7
	motion.gravity = Vector3(0.25, 0.5, 0.0)
	motion.turbulence_enabled = true
	motion.turbulence_noise_strength = 0.6
	motion.scale_min = 0.4
	var spark := QuadMesh.new()
	spark.size = Vector2.ONE * 0.022
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color = Color(5.0, 1.7, 0.4)
	glow.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	spark.material = glow
	var embers := GPUParticles3D.new()
	embers.amount = 14
	embers.lifetime = 1.8
	embers.process_material = motion
	embers.draw_pass_1 = spark
	embers.position.y = size * 0.4
	add_child(embers)
