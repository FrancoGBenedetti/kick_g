shader_type spatial;
// Ventana con fuego adentro: brilla sobre 1 para que el bloom la tome.
render_mode unshaded, fog_disabled;

uniform float power = 2.6;
uniform float shear = 0.0;

void vertex() {
	VERTEX.y -= (MODEL_MATRIX * vec4(VERTEX, 1.0)).z * shear;
}

void fragment() {
	ALBEDO = COLOR.rgb * power * mix(1.0, 0.45, UV.y);
}
