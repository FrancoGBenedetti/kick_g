class_name DownThrust3D
extends RefCounted
## Estocada hacia abajo en 3D, con su propio boton. No hay que apuntar: se corrige sola hacia el enemigo.
## Un toque da un golpe y un rebote; mantener el boton encadena rebotes.

const REACH := 0.9            ## cuanto baja la lanza, en metros
const WIDTH := 0.32
const AIM_RADIUS := 1.3       ## distancia horizontal a la que un enemigo cuenta como "debajo"
const HOMING_RADIUS := 2.4    ## una vez lanzada, busca enemigos hasta aqui
const AIM_DEPTH := 6.0
const CLEARANCE := 0.3        ## la cabeza del enemigo queda a lo mas asi de alta sobre los pies
const WINDUP := 5             ## steps hasta que la lanza apunta hacia abajo en el dibujo
const HOMING := 12.0          ## px por step con que se corrige hacia el enemigo
const DIVE := 0.8             ## gravedad extra al caer
const MAX_RISE := 4.0         ## con un enemigo ya debajo corta la subida, para que responda enseguida

var combat: PlayerCombat3D
var bounces := 0              ## rebotes encadenados
var rearm := 0


func _init(owner: PlayerCombat3D) -> void:
	combat = owner


func begin() -> void:
	bounces = 0
	rearm = 0
	combat.buffered = ""
	combat.hit_list.clear()
	if target() != null:
		combat.player.vel.y = minf(combat.player.vel.y, MAX_RISE)
	combat.player.set_state(Player.State.DOWN_SLASH)


func update() -> void:
	var player := combat.player
	combat.buffer_input()
	_steer()
	if player.is_on_floor():
		player.set_state(Player.State.MOVE)
	elif rearm > 0:
		rearm -= 1
	elif bounces > 0 and combat.buffered == "" and not Input.is_action_pressed("thrust"):
		player.set_state(Player.State.MOVE)
	elif (bounces > 0 or player.steps >= WINDUP) and combat.hit(DownSlash.DAMAGE, 0.0, _below):
		combat.landed.emit(1, combat.hit_list.duplicate())
		player.vel.y = -DownSlash.BOUNCE
		player.steps = 0  # reinicia la animacion de rebote
		bounces += 1
		rearm = DownSlash.REARM
		combat.buffered = ""
		combat.hit_list.clear()
	elif player.vel.y < 0:
		player.vel.y -= DIVE


## Enemigo sobre el que caeria la estocada ahora mismo, o null.
func target(radius := AIM_RADIUS) -> TrainingEnemy3D:
	var player := combat.player
	if player.is_on_floor():
		return null
	var best := radius
	var found: TrainingEnemy3D = null
	for enemy: TrainingEnemy3D in player.get_tree().get_nodes_in_group("enemy"):
		var gap := enemy.global_position - player.global_position
		var head := gap.y + TrainingEnemy3D.HEIGHT
		var away := Vector2(gap.x, gap.z).length()
		if head < CLEARANCE and head > -AIM_DEPTH and away < best:
			best = away
			found = enemy
	return found


## Cae hacia el enemigo. Tras el primer rebote manda la direccion que elija el jugador.
func _steer() -> void:
	var player := combat.player
	var enemy := target(HOMING_RADIUS)
	if enemy == null or (bounces > 0 and player.direction != Vector3.ZERO):
		player.run()
		return
	var gap := (enemy.global_position - player.global_position) / Player3D.PX
	gap.y = 0
	player.set_flat((gap / 4.0).limit_length(HOMING))


func _below(gap: Vector3) -> bool:
	return Vector2(gap.x, gap.z).length() < WIDTH + TrainingEnemy3D.RADIUS \
		and gap.y < 0.2 and gap.y + TrainingEnemy3D.HEIGHT > -REACH
