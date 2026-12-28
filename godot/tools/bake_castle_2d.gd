extends SceneTree
## Convierte blender/castle/fachada.glb en los fondos del modo 2D (assets/castle/2d/<capa>.png), con los shaders del 3D.
## Uso, desde la carpeta godot: godot --path . --script tools/bake_castle_2d.gd

const SOURCE := "../blender/castle/fachada.glb"
const OUT := "res://assets/castle/2d/"
const TILE := 1000           ## ancho de cada toma, en px
const SHEAR := 0.25           ## vista oblicua: 1 m hacia atras sube 25 px
const HAZE := Color(0.15, 0.20, 0.30)   ## aire de noche
## Fuegos de blender/castle/src/front_2d.py (y de scenes/main.tscn): los hornea sobre los muros.
const FIRES := [Vector3(6.4, 3.3, -0.7), Vector3(19.35, 2.2, -0.7), Vector3(43.85, 3.3, -0.7), Vector3(49.35, 3.3, -0.7),
	Vector3(15.2, 1.3, -0.5), Vector3(24.6, 1.3, -0.5), Vector3(36.9, 1.3, -0.5)]
## capa: [x inicial, ancho, y superior, alto, aire]; metros, 100 px cada uno.
const LAYERS := {
	"lejos": [-0.6, 29.6, 18.2, 20.0, 0.52], "medio": [-1.0, 40.5, 10.0, 13.0, 0.40],
	"fondo": [-1.5, 55.0, 16.0, 17.8, 0.07], "juego": [-1.5, 55.0, 16.0, 17.8, 0.0], "frente": [-1.5, 55.0, 1.0, 2.0, 0.0],
}


func _initialize() -> void:
	_bake.call_deferred()


func _bake() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	for layer: String in LAYERS:
		var box: Array = LAYERS[layer]
		var whole := Image.create_empty(roundi(box[1] * 100), roundi(box[3] * 100), false, Image.FORMAT_RGBA8)
		var view := _stage(layer, box)
		var camera: Camera3D = view.get_node("Camera")
		# Por tramos: en una sola toma tan ancha las sombras pierden precision.
		for left in range(0, whole.get_width(), TILE):
			camera.position.x = box[0] + (left + TILE / 2.0) / 100.0
			for i in 3:
				await process_frame
			var part := view.get_texture().get_image()
			part.convert(Image.FORMAT_RGBA8)
			whole.blit_rect(part, Rect2i(0, 0, TILE, part.get_height()), Vector2i(left, 0))
		whole.save_png(OUT + layer + ".png")
		print(layer, " ", whole.get_size())
		view.queue_free()
	quit()


func _stage(layer: String, box: Array) -> SubViewport:
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	document.append_from_file(ProjectSettings.globalize_path("res://").path_join(SOURCE), state)
	var model := document.generate_scene(state)
	for part: Node in model.find_children("*", "MeshInstance3D", true, false):
		part.visible = part.name.begins_with(layer)
	CastleModel.paint(model, SHEAR, box[4], HAZE)
	var view := SubViewport.new()
	view.size = Vector2i(TILE, roundi(box[3] * 100))
	view.transparent_bg = true
	view.own_world_3d = true
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	view.add_child(model)
	var camera := Camera3D.new()
	camera.name = "Camera"
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = box[3]
	camera.near = 0.5
	camera.far = 24
	camera.position = Vector3(0, box[2] - box[3] / 2.0, 14)
	view.add_child(camera)
	camera.environment = _night()
	var moon := DirectionalLight3D.new()
	moon.light_color = Color(0.70, 0.81, 1.0)
	moon.light_energy = 0.30 if layer == "fondo" else 1.05
	moon.light_specular = 0.4
	moon.shadow_enabled = true
	moon.shadow_bias = 0.06
	moon.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	moon.directional_shadow_max_distance = 24
	view.add_child(moon)
	moon.look_at_from_position(Vector3(-5, 7, 5), Vector3.ZERO)
	if layer in ["fondo", "juego", "frente"]:
		for at: Vector3 in FIRES:
			_add_fire(view, at, layer != "fondo")
	return view


func _add_fire(view: SubViewport, at: Vector3, in_front: bool) -> void:
	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.56, 0.24)
	light.light_energy = 1.1 if in_front else 3.0
	light.omni_range = 6.5
	light.omni_attenuation = 1.2
	light.light_size = 0.1
	light.shadow_enabled = not in_front
	light.position = at + (Vector3(0, 0, 2.2) if in_front else Vector3.ZERO)
	view.add_child(light)


func _night() -> Environment:
	var night := Environment.new()
	night.background_mode = Environment.BG_CLEAR_COLOR
	night.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	night.ambient_light_color = Color(0.42, 0.50, 0.64)
	night.ambient_light_energy = 0.42
	night.tonemap_mode = Environment.TONE_MAPPER_ACES
	night.tonemap_exposure = 1.15
	night.tonemap_white = 6.0
	night.ssao_enabled = true
	night.ssao_radius = 0.6
	night.ssao_intensity = 2.4
	return night
