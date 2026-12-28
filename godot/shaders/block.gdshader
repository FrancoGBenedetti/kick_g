shader_type spatial;
// Escenario: color plano con borde de tinta, cuadricula de 1 m y sombra en un solo tono.
render_mode ambient_light_disabled, specular_disabled;

uniform vec3 base : source_color = vec3(0.6);
uniform vec3 half_size = vec3(1.0);
uniform float grid = 0.10;
varying vec3 local;
varying vec3 local_normal;
varying vec3 world;

void vertex() {
	local = VERTEX;
	local_normal = NORMAL;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float line(float d, float w) {
	float f = max(fwidth(d), 0.0005);
	return 1.0 - smoothstep(w - f, w + f, d);
}

void fragment() {
	vec3 across = 1.0 - step(0.5, abs(local_normal));  // ejes contenidos en la cara
	vec3 edge = half_size - abs(local) + (1.0 - across) * 100.0;
	// La cuadricula se apaga a lo lejos, antes de que las lineas se mezclen entre si.
	vec3 pixel = max(fwidth(world), vec3(0.0005));
	vec3 cell = abs(fract(world + 0.5) - 0.5);
	vec3 lines = (1.0 - smoothstep(vec3(0.012), vec3(0.012) + pixel * 1.5, cell)) * (1.0 - smoothstep(0.02, 0.10, pixel)) * across;
	float ink = line(min(edge.x, min(edge.y, edge.z)), 0.035);
	float grid_line = max(lines.x, max(lines.y, lines.z)) * grid;
	float side = local_normal.y > 0.5 ? 1.0 : (abs(local_normal.x) > 0.5 ? 0.80 : 0.88);
	ALBEDO = mix(base * side * (1.0 - grid_line), vec3(0.016, 0.010, 0.016), ink);
}

void light() {
	float lit = mix(0.62, 1.0, smoothstep(0.35, 0.65, ATTENUATION));
	DIFFUSE_LIGHT += vec3(lit) * LIGHT_COLOR / PI;
}
