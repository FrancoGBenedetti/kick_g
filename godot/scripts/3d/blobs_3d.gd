class_name Blobs3D
extends Node3D
## Base de las particulas dibujadas: bolas con borde que se mueven por steps y se borran solas.
## Chispas y polvo solo cambian como se ven y como se mueven.

var blobs: Array[Dictionary] = []
var age := 0
var drag := 0.87
var gravity := 0.0            ## metros por step al cuadrado
var stretch := 0.0            ## cuanto se alargan segun su velocidad
var rim := 1.3                ## tamano del borde respecto del centro
var core_mesh := MultiMesh.new()
var rim_mesh := MultiMesh.new()


func add(at: Vector3, velocity: Vector3, radius: float, life: int) -> void:
	blobs.append({"at": at, "vel": velocity, "radius": radius, "life": life})


func _ready() -> void:
	_layer(core_mesh, BaseMaterial3D.CULL_BACK)
	_layer(rim_mesh, BaseMaterial3D.CULL_FRONT)  # solo el lado de atras: asoma como contorno


func _layer(multi: MultiMesh, cull: BaseMaterial3D.CullMode) -> void:
	var ball := SphereMesh.new()
	ball.radius = 1.0
	ball.height = 2.0
	ball.radial_segments = 12
	ball.rings = 6
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.cull_mode = cull
	ball.material = material
	multi.transform_format = MultiMesh.TRANSFORM_3D
	multi.use_colors = true
	multi.mesh = ball
	var node := MultiMeshInstance3D.new()
	node.multimesh = multi
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


func _physics_process(_delta: float) -> void:
	age += 1
	for b in blobs:
		b.at += b.vel
		b.vel = b.vel * drag - Vector3(0, gravity, 0)
	blobs = blobs.filter(func(b: Dictionary) -> bool: return age < b.life)
	if blobs.is_empty():
		queue_free()
		return
	for multi: MultiMesh in [core_mesh, rim_mesh]:
		if multi.instance_count < blobs.size():
			multi.instance_count = blobs.size()
		multi.visible_instance_count = blobs.size()
	for i in blobs.size():
		var t: float = float(age) / blobs[i].life
		var size: float = blobs[i].radius * _size(t)
		var colors := _colors(t)
		_place(core_mesh, i, blobs[i], size, colors[1])
		_place(rim_mesh, i, blobs[i], size * rim, colors[0])


func _place(multi: MultiMesh, i: int, blob: Dictionary, size: float, color: Color) -> void:
	var form := Basis.from_scale(Vector3.ONE * size)
	var speed: float = blob.vel.length()
	if stretch > 0 and speed > 0.001:
		var along := Quaternion(Vector3.UP, blob.vel / speed)
		form = Basis(along) * Basis.from_scale(Vector3(size, size + speed * stretch, size))
	multi.set_instance_transform(i, Transform3D(form, blob.at))
	multi.set_instance_color(i, color)


## Tamano segun la edad (0 a 1).
func _size(t: float) -> float:
	return 1.0 - t * t


## [borde, centro] segun la edad (0 a 1).
func _colors(_t: float) -> Array:
	return [Color.BLACK, Color.WHITE]
