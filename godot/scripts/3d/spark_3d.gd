class_name Spark3D
extends Blobs3D
## Estallido de impacto con los colores y velocidades de hit_spark.gd.

var palette := HitSpark.FIRE


static func spawn(world: Node, at: Vector3, direction: Vector3, force: float, colors := HitSpark.FIRE) -> void:
	var burst := Spark3D.new()
	burst.palette = colors
	burst.gravity = HitSpark.GRAVITY * Player3D.PX
	burst.stretch = 0.9
	burst.rim = 1.5
	var power := 0.7 + 0.3 * force
	for i in int(18 + 10 * force):
		var forward := i % 4 != 0  # una de cada cuatro salta hacia cualquier lado
		var way := _random_way()
		if forward:
			way = (direction + way * randf_range(0.0, 0.75)).normalized()
		var speed := randf_range(6.0, 30.0) if forward else randf_range(4.0, 12.0)
		burst.add(Vector3.ZERO, way * speed * power * Player3D.PX, lerpf(0.012, 0.045, pow(randf(), 2)) * power, randi_range(12, 30))
	burst.add(Vector3.ZERO, Vector3.ZERO, 0.085 * power, 4)  # destello breve
	world.add_child(burst)
	burst.global_position = at


static func _random_way() -> Vector3:
	return Vector3(randfn(0, 1), randfn(0, 1), randfn(0, 1)).normalized()


func _colors(t: float) -> Array:
	return palette[mini(int(t * palette.size()), palette.size() - 1)]
