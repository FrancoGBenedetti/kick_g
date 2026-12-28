class_name ToonModel
## Pinta los modelos con los tonos de los sprites (assets/player_3d/palette.json, sale de Blender).

const PALETTE := "res://assets/player_3d/palette.json"
const TOON := preload("res://shaders/toon.gdshader")
const INK := preload("res://shaders/ink.gdshader")
const TRAIL := preload("res://shaders/trail.gdshader")


static func paint(model: Node) -> void:
	var palette: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PALETTE))
	var made := {}
	for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var is_trail := part.name.begins_with("estela-")
		for i in part.mesh.get_surface_count():
			var key: String = part.mesh.surface_get_material(i).resource_name
			if not palette.has(key):
				continue
			if is_trail:
				part.set_surface_override_material(i, _trail(_rgb(palette[key].light)))
			else:
				if not made.has(key):
					made[key] = toon(_rgb(palette[key].light), _rgb(palette[key].shade))
				part.set_surface_override_material(i, made[key])


static func toon(light: Color, shade: Color) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = TOON
	material.set_shader_parameter("light_color", light)
	material.set_shader_parameter("shade_color", shade)
	return material


## Pieza simple con contorno de tinta, para munecos y proyectiles.
static func piece(mesh: PrimitiveMesh, at: Vector3, color: Color, outline := 0.03) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	var material := toon(color, color.darkened(0.35))
	material.next_pass = ShaderMaterial.new()
	material.next_pass.shader = INK
	material.next_pass.set_shader_parameter("width", outline)
	node.material_override = material
	return node


static func set_alpha(part: MeshInstance3D, alpha: float) -> void:
	for i in part.mesh.get_surface_count():
		part.get_surface_override_material(i).set_shader_parameter("alpha", alpha)


static func _trail(color: Color) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = TRAIL
	material.set_shader_parameter("color", color)
	return material


static func _rgb(values: Array) -> Color:
	return Color8(int(values[0]), int(values[1]), int(values[2]))
