shader_type canvas_item;
// Llama del modo 3D (flame.gdshader) para el 2D.
render_mode blend_add, unshaded;

uniform sampler2D blotch : filter_linear, repeat_enable;
uniform float seed = 0.0;
uniform float power = 3.2;

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float n = texture(blotch, vec2(UV.x * 0.30 + seed, UV.y * 0.32 + TIME * 0.75 + seed)).b - 0.5;
	float n2 = texture(blotch, vec2(UV.x * 0.7 - seed, UV.y * 0.6 + TIME * 1.3)).b - 0.5;
	p.x += (n * 1.5 + n2 * 0.5) * p.y;
	float body = 1.0 - abs(p.x) / max(0.62 * sqrt(max(p.y + 0.06, 0.0)) * (1.05 - p.y), 0.001);
	float heat = clamp(body, 0.0, 1.0) * smoothstep(1.0, 0.55, p.y + n * 0.7) * smoothstep(0.0, 0.10, p.y);
	COLOR = vec4(mix(vec3(1.0, 0.16, 0.02), vec3(1.0, 0.72, 0.28), smoothstep(0.15, 0.7, heat)) * power, smoothstep(0.03, 0.35, heat));
}
