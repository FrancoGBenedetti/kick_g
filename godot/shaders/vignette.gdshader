shader_type canvas_item;
// Bordes apenas mas oscuros: lleva la vista al centro.
uniform float amount = 0.42;

void fragment() {
	vec2 p = (UV - 0.5) * vec2(1.25, 1.1);
	COLOR = vec4(0.01, 0.015, 0.03, smoothstep(0.30, 0.85, length(p)) * amount);
}
