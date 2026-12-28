@tool
extends StaticBody3D
## Bloque solido: cambia "size" en el inspector. La posicion es el centro de la base.

@export var size := Vector3(2, 1, 2):
	set(value):
		size = value
		_apply()
@export var color := Color(0.62, 0.64, 0.70):
	set(value):
		color = value
		_apply()
## Apagado, solo queda la colision (el dibujo lo pone el modelo del castillo).
@export var shown := true:
	set(value):
		shown = value
		_apply()


func _ready() -> void:
	_apply()


func _apply() -> void:
	if not is_node_ready():
		return
	var box := BoxShape3D.new()
	box.size = size
	$Shape.shape = box
	$Shape.position.y = size.y / 2
	$Mesh.visible = shown
	if not shown:
		return
	var mesh := BoxMesh.new()
	mesh.size = size
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/block.gdshader")
	material.set_shader_parameter("base", color)
	material.set_shader_parameter("half_size", size / 2)
	mesh.material = material
	$Mesh.mesh = mesh
	$Mesh.position.y = size.y / 2
