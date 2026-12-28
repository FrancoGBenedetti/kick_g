class_name Controls
## Mismos controles que el juego en GameMaker (scr_input_ensure_globals).
## El modo 3D agrega WASD y mouse; como A pasa a mover, ahi el roll es Q.
## "thrust" (estocada) solo existe en 3D; en 2D es Abajo + ataque.

const KEYS := {
	"left": [KEY_LEFT], "right": [KEY_RIGHT], "up": [KEY_UP], "down": [KEY_DOWN], "jump": [KEY_SPACE], "dash": [KEY_SHIFT], "roll": [KEY_A],
	"attack": [KEY_Z], "block": [KEY_C], "punch": [KEY_B], "heavy": [KEY_X], "thrust": [],
	"restart": [KEY_R], "menu": [KEY_ESCAPE], "toggle_sync": [KEY_F2], "toggle_boxes": [KEY_F3], "toggle_slow": [KEY_F4],
}
const KEYS_3D := {
	"left": [KEY_LEFT, KEY_A], "right": [KEY_RIGHT, KEY_D], "up": [KEY_UP, KEY_W], "down": [KEY_DOWN, KEY_S],
	"roll": [KEY_Q], "punch": [KEY_B, KEY_F], "heavy": [KEY_X], "thrust": [KEY_E],
}
const MOUSE_3D := {"attack": MOUSE_BUTTON_LEFT, "block": MOUSE_BUTTON_RIGHT}
const BUTTONS := {
	"left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "jump": JOY_BUTTON_B, "roll": JOY_BUTTON_A,
	"attack": JOY_BUTTON_Y, "block": JOY_BUTTON_LEFT_SHOULDER, "punch": JOY_BUTTON_DPAD_DOWN, "heavy": JOY_BUTTON_X, "thrust": JOY_BUTTON_RIGHT_SHOULDER,
	"menu": JOY_BUTTON_START,
}
const AXES := {
	"left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0], "up": [JOY_AXIS_LEFT_Y, -1.0], "down": [JOY_AXIS_LEFT_Y, 1.0],
	"dash": [JOY_AXIS_TRIGGER_RIGHT, 1.0],
}


## Se llama al entrar a cada modo: reemplaza las teclas del anterior.
static func register(three_d := false) -> void:
	for action: String in KEYS:
		if InputMap.has_action(action):
			InputMap.erase_action(action)
		InputMap.add_action(action, 0.25)
		for code: Key in (KEYS_3D.get(action, KEYS[action]) if three_d else KEYS[action]):
			var key := InputEventKey.new()
			key.keycode = code
			InputMap.action_add_event(action, key)
		if three_d and MOUSE_3D.has(action):
			var click := InputEventMouseButton.new()
			click.button_index = MOUSE_3D[action]
			InputMap.action_add_event(action, click)
		if BUTTONS.has(action):
			var button := InputEventJoypadButton.new()
			button.button_index = BUTTONS[action]
			InputMap.action_add_event(action, button)
		if AXES.has(action):
			var motion := InputEventJoypadMotion.new()
			motion.axis = AXES[action][0]
			motion.axis_value = AXES[action][1]
			InputMap.action_add_event(action, motion)
