shader_type canvas_item;
// Piso mojado: refleja lo que hay sobre la linea del piso, aplastado, con ondas de gotas.
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D blotch : filter_linear, repeat_enable;
uniform vec2 area = vec2(5200.0, 47.0);     // px que cubre
uniform float squash = 7.0;                 // cuantos px de mundo entran en uno de piso

void fragment() {
	vec2 p = UV * area;
	float px = SCREEN_PIXEL_SIZE.y / max(fwidth(p.y), 0.0001);
	float n = texture(blotch, vec2(p.x * 0.0011, p.y * 0.006)).r;
	float ripple = texture(blotch, vec2(p.x * 0.004, p.y * 0.03 + TIME * 0.22)).b - 0.5;
	vec2 at = SCREEN_UV;
	at.y -= (p.y + 3.0) * (1.0 + squash) * px * 0.5 + p.y * squash * px * 0.5;
	at.x += ripple * 0.006;
	vec3 seen = textureLod(screen, at, 1.6).rgb;
	float water = smoothstep(0.42, 0.52, n) * smoothstep(0.0, 6.0, p.y) * smoothstep(area.y, area.y - 6.0, p.y);
	COLOR = vec4(seen * 1.15, water * 0.72 * step(0.0, at.y));
}
