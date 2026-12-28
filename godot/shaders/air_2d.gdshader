shader_type canvas_item;
// Rayos de luna que bajan en diagonal y neblina pegada al piso.
render_mode blend_add, unshaded;

uniform sampler2D blotch : filter_linear, repeat_enable;
uniform vec2 area = vec2(5640.0, 1800.0);   // px que cubre
uniform float beams = 0.13;
uniform float mist = 0.10;

void fragment() {
	vec2 p = UV * area / 1000.0;
	float across = p.x - p.y * 0.62;
	float ray = texture(blotch, vec2(across * 0.45, TIME * 0.004)).r * texture(blotch, vec2(across * 1.3 + 0.4, TIME * 0.007)).g;
	ray = smoothstep(0.24, 0.55, ray) * smoothstep(1.0, 0.25, UV.y);
	float drift = texture(blotch, vec2(p.x * 0.22 - TIME * 0.012, p.y * 0.6)).r * texture(blotch, vec2(p.x * 0.5 + TIME * 0.009, p.y * 1.1)).g;
	float low = smoothstep(area.y - 620.0, area.y - 190.0, UV.y * area.y);
	COLOR = vec4(vec3(0.55, 0.70, 1.0) * (ray * beams + drift * low * mist * 2.0), 1.0);
}
