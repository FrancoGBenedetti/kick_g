shader_type spatial;
// Llama: lamina que mira a la camara, con lenguas que suben. Brilla sobre 1 para que el bloom la tome.
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform sampler2D blotch : filter_linear, repeat_enable;
uniform float power = 5.0;
varying float seed;

void vertex() {
	seed = fract(dot(MODEL_MATRIX[3].xz, vec2(0.37, 0.73)));
	vec3 side = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(side, 0.0), vec4(0.0, 1.0, 0.0, 0.0), vec4(cross(side, vec3(0.0, 1.0, 0.0)), 0.0), MODEL_MATRIX[3]);
}

void fragment() {
	vec2 p = vec2(UV.x * 2.0 - 1.0, 1.0 - UV.y);
	float n = texture(blotch, vec2(UV.x * 0.30 + seed, UV.y * 0.32 + TIME * 0.75 + seed)).b - 0.5;
	float n2 = texture(blotch, vec2(UV.x * 0.7 - seed, UV.y * 0.6 + TIME * 1.3)).b - 0.5;
	p.x += (n * 1.5 + n2 * 0.5) * p.y;
	float body = 1.0 - abs(p.x) / max(0.62 * sqrt(max(p.y + 0.06, 0.0)) * (1.05 - p.y), 0.001);
	float heat = clamp(body, 0.0, 1.0) * smoothstep(1.0, 0.55, p.y + n * 0.7) * smoothstep(0.0, 0.10, p.y);
	ALBEDO = mix(vec3(1.0, 0.16, 0.02), vec3(1.0, 0.72, 0.28), smoothstep(0.15, 0.7, heat)) * power;
	ALPHA = smoothstep(0.03, 0.35, heat);
}
