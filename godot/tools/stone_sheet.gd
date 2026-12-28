extends SceneTree
## Dibuja las piedras de hoy, sin luces, para las hojas de blender/a_mano.
## Uso, desde la carpeta godot: godot --path . --script tools/stone_sheet.gd -- <carpeta de salida>

const MEASURES := "../blender/a_mano/medidas.json"
const TONES := [Color8(134, 128, 126), Color8(118, 114, 116), Color8(146, 138, 130), Color8(126, 122, 128)]


func _initialize() -> void:
	_draw.call_deferred()


func _draw() -> void:
	var file := ProjectSettings.globalize_path("res://").path_join(MEASURES)
	var measures: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))
	for sheet: String in ["1_muros", "2_piso"]:
		var view := _stage(measures.hojas[sheet], Vector2(measures.hoja[0], measures.hoja[1]), sheet == "2_piso")
		for i in 6:
			await process_frame
		view.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0].path_join(sheet + ".png"))
		view.queue_free()
	quit()


func _stage(sheet: Dictionary, page: Vector2, flat: bool) -> SubViewport:
	var view := SubViewport.new()
	view.size = Vector2i(page)
	view.own_world_3d = true
	view.transparent_bg = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var scale: float = sheet.px_por_metro
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = page.y / scale
	var plane := page / scale
	camera.position = Vector3(plane.x / 2, 5, plane.y / 2) if flat else Vector3(plane.x / 2, 3 - plane.y / 2, 5)
	if flat:
		camera.rotation.x = -PI / 2
	camera.environment = Environment.new()
	camera.environment.background_mode = Environment.BG_CLEAR_COLOR
	camera.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	camera.environment.ambient_light_color = Color.WHITE
	view.add_child(camera)
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 0
	for kind: String in sheet.piezas:
		for box: Array in sheet.piezas[kind]:
			var size := Vector2(box[2], box[3]) / scale
			for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				var at := Vector2(box[0], box[1]) / scale + corner * size
				tool.set_color(TONES[n % TONES.size()].srgb_to_linear())
				tool.set_normal(Vector3.UP if flat else Vector3.BACK)
				tool.set_uv(Vector2(corner.x * size.x, 1.0 - (1.0 - corner.y) * size.y))
				tool.set_uv2(Vector2(size.x, 1.0 - size.y))
				tool.add_vertex(Vector3(at.x, 0.2, at.y) if flat else Vector3(at.x, 3 - at.y, 0))
			n += 1
	var mesh := MeshInstance3D.new()
	mesh.mesh = tool.commit()
	mesh.material_override = CastleModel._material("piedra")
	mesh.material_override.set_shader_parameter("puddles", 0.0)
	mesh.material_override.set_shader_parameter("moss", 0.25)
	view.add_child(mesh)
	return view
