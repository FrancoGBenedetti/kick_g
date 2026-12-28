shader_type spatial;
// Contorno de tinta para piezas simples (munecos, proyectiles): casco invertido.
render_mode unshaded, cull_front, shadows_disabled;

uniform vec3 ink_color : source_color = vec3(0.14, 0.11, 0.14);
uniform float width = 0.03;

void vertex() {
	VERTEX += NORMAL * width;
}

void fragment() {
	ALBEDO = ink_color;
}
