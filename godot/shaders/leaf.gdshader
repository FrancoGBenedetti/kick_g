shader_type spatial;
// Hiedra, pasto y telas: tono plano a dos caras, mecidas por el viento.
render_mode cull_disabled;

uniform vec3 haze_color : source_color = vec3(0.7, 0.72, 0.76);
uniform float haze : hint_range(0.0, 1.0) = 0.0;
uniform float shear = 0.0;
uniform float sway = 0.035;

void vertex() {
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float loose = clamp(world.y * 1.5, 0.0, 1.0);  // lo que toca el suelo no se mueve
	VERTEX.xz += vec2(sin(TIME * 2.1 + world.x * 1.3 + world.y), cos(TIME * 1.7 + world.z * 1.1)) * sway * loose;
	VERTEX.y -= world.z * shear;
}

void fragment() {
	ALBEDO = COLOR.rgb * (1.0 - haze);
	EMISSION = haze_color * haze;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}

void light() {
	// Tono plano: la hoja no se modela, solo recibe mas o menos luz en escalones.
	float bright = sqrt(ATTENUATION * mix(0.45, 0.9, step(0.0, dot(NORMAL, LIGHT)))) * 4.0;
	float step_ = (floor(bright) + smoothstep(0.42, 0.58, fract(bright))) / 4.0;
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * step_ * step_;
}
