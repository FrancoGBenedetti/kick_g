shader_type spatial;
// Mismos tonos planos que los materiales de Blender: luz, sombra y sombra profunda.
// La escena le da su ambiente (mood_*, los mueve scripts/3d/mood_3d.gd): sigue siendo un dibujo, pero dentro de la noche.
render_mode unshaded, cull_back;

uniform vec3 light_color : source_color = vec3(1.0);
uniform vec3 shade_color : source_color = vec3(0.6);
uniform float flash : hint_range(0.0, 1.0) = 0.0;
global uniform vec4 mood_tint;       // color que multiplica todo
global uniform vec4 mood_rim;        // luz de contorno; a = fuerza
const vec3 SUN = vec3(0.45, 0.85, 0.35);

void fragment() {
	// El sol se inclina hacia la camara: el personaje siempre se lee, como en los sprites.
	vec3 normal = normalize(NORMAL);
	vec3 sun = normalize((VIEW_MATRIX * vec4(normalize(SUN), 0.0)).xyz + VIEW * 0.7);
	float lit = max(dot(normal, sun), 0.0) + (COLOR.r - 0.5) * 2.0;
	float soft = max(fwidth(lit), 0.004);
	vec3 tone = mix(shade_color * 0.7, shade_color, smoothstep(0.107 - soft, 0.107 + soft, lit));
	tone = mix(tone, light_color, smoothstep(0.407 - soft, 0.407 + soft, lit));
	float rim = smoothstep(0.62, 0.70, 1.0 - abs(dot(normal, VIEW))) * smoothstep(-0.2, 0.5, normal.y + 0.3);
	tone = tone * mood_tint.rgb + mood_rim.rgb * mood_rim.a * rim * (0.25 + tone);
	ALBEDO = mix(tone, vec3(1.0), flash);
}
