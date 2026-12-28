class_name Fire2D
extends Node2D
## Llama, resplandor y chispas. La luz sobre los muros ya viene horneada (tools/bake_castle_2d.gd).

const FLAME := preload("res://shaders/flame_2d.gdshader")
const HALO := preload("res://shaders/halo_2d.gdshader")

@export var size := 78.0            ## alto de la llama, en px
@export var glow := 620.0           ## ancho del resplandor, en px

var clock := randf() * 100.0
var halo: ColorRect


func _ready() -> void:
	add_to_group("fire")
	halo = _sheet(HALO, Rect2(-glow / 2, -glow / 2 - size * 0.4, glow, glow))
	var flame := _sheet(FLAME, Rect2(-size * 0.42, -size, size * 0.84, size))
	flame.material.set_shader_parameter("blotch", load(CastleModel.BLOTCH))
	flame.material.set_shader_parameter("seed", fposmod(position.x * 0.0037, 1.0))
	_add_embers()


func _process(delta: float) -> void:
	clock += delta
	var shiver := sin(clock * 11.0) * 0.5 + sin(clock * 17.3 + 1.0) * 0.3 + sin(clock * 5.1) * 0.4
	halo.material.set_shader_parameter("strength", 0.30 * (1.0 + shiver * 0.16))


func _sheet(shader: Shader, area: Rect2) -> ColorRect:
	var sheet := ColorRect.new()
	sheet.position = area.position
	sheet.size = area.size
	sheet.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sheet.material = ShaderMaterial.new()
	sheet.material.shader = shader
	add_child(sheet)
	return sheet


func _add_embers() -> void:
	var embers := CPUParticles2D.new()
	embers.amount = 10
	embers.lifetime = 1.6
	embers.position.y = -size * 0.4
	embers.emission_shape = CPUParticles2D.EMISSION_SHAPE_SPHERE
	embers.emission_sphere_radius = 10.0
	embers.direction = Vector2.UP
	embers.spread = 22.0
	embers.gravity = Vector2(18, -40)
	embers.initial_velocity_min = 50.0
	embers.initial_velocity_max = 150.0
	embers.scale_amount_min = 1.5
	embers.scale_amount_max = 3.0
	embers.color = Color(3.0, 1.1, 0.3)
	add_child(embers)
