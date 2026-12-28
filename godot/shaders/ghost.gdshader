shader_type spatial;
// Estela del dash: silueta azulada, mas opaca en el borde.
render_mode unshaded, cull_back, shadows_disabled, depth_prepass_alpha;

uniform vec3 color : source_color = vec3(0.30, 0.58, 1.0);
uniform float alpha = 0.85;

void fragment() {
	float rim = 1.0 - max(dot(normalize(NORMAL), VIEW), 0.0);
	ALBEDO = mix(color, vec3(1.0), rim * 0.35);
	ALPHA = alpha * (0.55 + 0.45 * rim);
}
