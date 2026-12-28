class_name Impact
extends Node
## Peso de los golpes: congela unos steps al jugador y a quien recibe, y sacude la camara.
## Debe ir despues del jugador y los enemigos en la escena, asi todos terminan su step antes de la pausa.

const FREEZE := 3         ## steps de pausa por punto de fuerza
const SHAKE := 4.0        ## px de temblor por punto de fuerza
const SHAKE_STEPS := 6

@export var player: PhysicsBody2D
@export var player_3d: PhysicsBody3D  ## en el modo 3D se usa este
@export var camera: Node              ## FollowCamera o FollowCamera3D: ambas tienen shake()

var fighter: Node  ## Player o Player3D
var left := 0
var frozen: Array[Node] = []


func _ready() -> void:
	if player_3d:
		player_3d.disable_mode = CollisionObject3D.DISABLE_MODE_KEEP_ACTIVE
		fighter = player_3d
	else:
		player.disable_mode = CollisionObject2D.DISABLE_MODE_KEEP_ACTIVE
		fighter = player
	fighter.combat.landed.connect(_on_landed)


func _physics_process(_delta: float) -> void:
	if left > 0:
		for node in frozen:
			node.process_mode = Node.PROCESS_MODE_DISABLED
		fighter.queue_input()
		left -= 1
	elif not frozen.is_empty():
		fighter.queue_input()
		for node in frozen:
			node.process_mode = Node.PROCESS_MODE_INHERIT
		frozen.clear()


func _on_landed(force: int, targets: Array) -> void:
	left = FREEZE * force
	frozen.assign([fighter] + targets)
	camera.shake(SHAKE * force, SHAKE_STEPS + 2 * force)
