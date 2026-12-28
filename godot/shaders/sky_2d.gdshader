shader_type canvas_item;
// El mismo cielo de tormenta del modo 3D (sky.gdshader), visto de frente y con las nubes avanzando.
uniform vec3 top : source_color = vec3(0.045, 0.065, 0.12);
uniform vec3 horizon : source_color = vec3(0.22, 0.29, 0.40);
uniform vec3 cloud : source_color = vec3(0.13, 0.17, 0.25);
uniform vec2 moon = vec2(0.24, 0.20);
uniform sampler2D blotch : filter_linear, repeat_enable;

void fragment() {
	float up = 1.0 - UV.y;
	vec3 tone = mix(horizon, top, smoothstep(0.1, 1.0, up));
	vec2 p = vec2(UV.x * 0.55 + TIME * 0.003, UV.y * 0.8);
	float n = texture(blotch, p).r * 0.6 + texture(blotch, p * 2.3 + 0.3).g * 0.4;
	float d = length((UV - moon) * vec2(1.78, 1.0));
	vec3 glow = vec3(0.55, 0.68, 0.95);
	tone += glow * (exp(-d * 7.0) * 0.7 + smoothstep(0.045, 0.042, d) * 2.0);
	vec3 lit = cloud * (0.45 + n) + glow * exp(-d * 4.0) * n * 0.9;
	COLOR = vec4(mix(tone, lit, smoothstep(0.36, 0.66, n) * 0.85), 1.0);
}
