class_name CastleModel
extends Node3D
## Modelo del castillo (blender/castle) con sus shaders. Solo es dibujo: la colision esta en los bloques de la escena.

const STONE := preload("res://shaders/castle.gdshader")
const GLOW := preload("res://shaders/glow.gdshader")
const LEAF := preload("res://shaders/leaf.gdshader")
const BLOTCH := "res://assets/castle/tex/mancha.png"
## material de Blender: valores del shader castle.gdshader
const SKINS := {
	"piedra": {},
	"tierra": {"ink_width": 0.0, "moss": 0.8},
	"madera": {"ink_width": 0.008, "moss": 0.0, "puddles": 0.0, "grain": true},
	"metal": {"ink_width": 0.006, "moss": 0.0, "puddles": 0.0},
}


func _ready() -> void:
	paint(self)
	for part: MeshInstance3D in find_children("castillo*", "MeshInstance3D", true, false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # tan alto que taparia la luna de todo el patio


static func paint(root: Node, tilt := 0.0, haze := 0.0, air := Color.WHITE) -> void:
	var made := {}
	for part: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var key: String = part.mesh.surface_get_material(i).resource_name
			if not made.has(key):
				made[key] = _material(key)
				made[key].set_shader_parameter("shear", tilt)
				made[key].set_shader_parameter("haze", haze)
				made[key].set_shader_parameter("haze_color", air)
			part.set_surface_override_material(i, made[key])


static func _material(key: String) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	if key == "luz":  # ventanas prendidas
		material.shader = GLOW
		return material
	if not SKINS.has(key):
		material.shader = LEAF
		return material
	material.shader = STONE
	material.set_shader_parameter("blotch", load(BLOTCH))
	for value: String in SKINS[key]:
		material.set_shader_parameter(value, SKINS[key][value])
	return material
