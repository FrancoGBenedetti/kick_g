shader_type canvas_item;
// Resplandor del fuego en el aire humedo.
render_mode blend_add, unshaded;

uniform float strength = 0.3;

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float soft = pow(max(1.0 - d, 0.0), 2.2);
	COLOR = vec4(vec3(1.0, 0.42, 0.14) * strength * soft, 1.0);
}
