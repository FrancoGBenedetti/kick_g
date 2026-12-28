class_name TrainingEnemy3D
extends Node3D
## Muneco de practica en 3D. Con "shoots" activo dispara para probar block y parry.

const RADIUS := 0.35
const HEIGHT := 1.5
const RANGE := 13.0
const PERIOD := 110
const WARNING := 30

@export var shoots := false

var home := Vector3.ZERO
var push := Vector3.ZERO      ## px por step
var flash := 0
var clock := 0
var wobble := 0.0             ## el muneco se cimbra al recibir
var tilt_axis := Vector3.RIGHT
var body := Node3D.new()
var paints: Array[ShaderMaterial] = []
var warning: MeshInstance3D


func _ready() -> void:
	add_to_group("enemy")
	home = global_position
	add_child(body)
	_build()


func take_hit(damage: int, knockback: Vector3) -> void:
	push = knockback
	flash = 8
	_paint_flash()  # ya mismo: durante la pausa de impacto no hay mas steps
	clock = 0
	wobble = 0.3 + 0.1 * damage
	var side := Vector3.UP.cross(knockback)
	tilt_axis = side.normalized() if side.length() > 0.1 else Vector3.RIGHT
	_popup(str(damage))


func _physics_process(_delta: float) -> void:
	global_position += push * Player3D.PX
	push *= 0.85
	if push.length() < 0.2:
		global_position = global_position.move_toward(home, 0.02)
	flash = maxi(flash - 1, 0)
	_paint_flash()
	wobble *= 0.9
	body.basis = Basis(tilt_axis, wobble * cos(clock * 0.45)) if not shoots else Basis(tilt_axis, wobble)
	clock += 1
	var player: Player3D = get_tree().get_first_node_in_group("player")
	_keep_apart(player)
	if shoots:
		_aim(player)


func _paint_flash() -> void:
	for paint in paints:
		paint.set_shader_parameter("flash", 1.0 if flash > 4 else 0.0)


## El cuerpo ocupa lugar, pero se puede atravesar con dash o roll.
func _keep_apart(player: Player3D) -> void:
	if player.state in [Player.State.DASH, Player.State.ROLL]:
		return
	var gap := player.global_position - global_position
	if gap.y > HEIGHT - 0.1 or gap.y < -1.3:
		return
	gap.y = 0
	var overlap := RADIUS + Player3D.RADIUS - gap.length()
	if overlap > 0:
		player.move_and_collide((gap.normalized() if gap.length() > 0.01 else Vector3.BACK) * minf(overlap, 0.08))


func _aim(player: Player3D) -> void:
	var gap := player.global_position - global_position
	gap.y = 0
	if gap.length() > RANGE or gap.length() < 0.1:
		clock = 0
	else:
		rotation.y = atan2(gap.x, gap.z)
	warning.visible = clock > PERIOD - WARNING
	warning.scale = Vector3.ONE * (0.4 + maxf(clock - PERIOD + WARNING, 0) * 0.03)
	if clock >= PERIOD:
		clock = 0
		var bullet := Bullet3D.new()
		bullet.direction = gap.normalized()
		bullet.shooter = self
		get_parent().add_child(bullet)
		bullet.global_position = global_position + gap.normalized() * 0.6 + Vector3.UP * 0.98


func _popup(text: String) -> void:
	var label := Label3D.new()
	label.text = text
	label.font_size = 96
	label.outline_size = 28
	label.pixel_size = 0.005
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.no_depth_test = true
	label.position.y = 1.9
	add_child(label)
	var tween := create_tween()
	tween.tween_property(label, "position:y", 2.5, 0.5)
	tween.tween_callback(label.queue_free)


func _build() -> void:
	var skin := Color(0.62, 0.25, 0.25) if shoots else Color(0.72, 0.58, 0.38)
	_part(_cylinder(0.08, 0.5), Vector3(0, 0.25, 0), skin.darkened(0.4))
	_part(_capsule(0.30, 0.85), Vector3(0, 0.72, 0), skin)
	var head := SphereMesh.new()
	head.radius = 0.23
	head.height = 0.46
	_part(head, Vector3(0, 1.30, 0), skin.lightened(0.1))
	if not shoots:
		var arms := _part(_cylinder(0.06, 1.1), Vector3(0, 0.88, 0), skin.darkened(0.4))
		arms.rotation.z = PI / 2
		return
	var barrel := _part(_cylinder(0.10, 0.5), Vector3(0, 0.98, 0.35), Color(0.25, 0.22, 0.26))
	barrel.rotation.x = PI / 2
	var glow := SphereMesh.new()
	glow.radius = 0.2
	glow.height = 0.4
	warning = ToonModel.piece(glow, Vector3(0, 0.98, 0.66), Color(1, 0.84, 0.28), 0.02)
	body.add_child(warning)


func _part(mesh: PrimitiveMesh, at: Vector3, color: Color) -> MeshInstance3D:
	var node := ToonModel.piece(mesh, at, color)
	paints.append(node.material_override)
	body.add_child(node)
	return node


func _cylinder(radius: float, height: float) -> CylinderMesh:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	return mesh


func _capsule(radius: float, height: float) -> CapsuleMesh:
	var mesh := CapsuleMesh.new()
	mesh.radius = radius
	mesh.height = height
	return mesh
