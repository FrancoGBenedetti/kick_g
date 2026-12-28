shader_type spatial;
// Castillo dibujado, como el personaje: color plano por piedra, borde de tinta y luz en tonos marcados.
// Lo unico realista es el agua del piso, que refleja (SSR del Environment).
// UV = lugar en la cara y UV2 = tamano de la cara, en metros (blender/castle/src/kit.py).
uniform sampler2D blotch : filter_linear_mipmap, repeat_enable;   // manchas suaves (blender/castle/src/textures.py)
uniform float ink_width = 0.016;       // metros
uniform bool grain = false;            // madera: vetas de tinta por el lado largo
uniform float moss : hint_range(0.0, 1.0) = 0.6;
uniform float puddles : hint_range(0.0, 1.0) = 1.0;
uniform vec3 haze_color : source_color = vec3(0.7, 0.72, 0.76);
uniform float haze : hint_range(0.0, 1.0) = 0.0;   // aire de las capas lejanas del 2D
uniform float shear = 0.0;                         // vista oblicua del 2D: lo de atras se dibuja mas arriba
const vec3 INK = vec3(0.012, 0.009, 0.016);
const float TONES = 4.0;               // escalones de luz
varying vec3 world;
varying flat vec3 world_normal;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = NORMAL;
	VERTEX.y -= world.z * shear;
}

// Ondas de gotas: un anillo por celda, cada uno a su tiempo.
vec2 drops(vec2 p) {
	vec2 push = vec2(0.0);
	for (int i = 0; i < 2; i++) {
		vec2 q = p * (i == 0 ? 2.6 : 4.1) + float(i) * 7.3;
		vec2 cell = floor(q);
		float seed = fract(sin(dot(cell, vec2(127.1, 311.7))) * 43758.5453);
		float t = fract(TIME * 1.1 + seed);
		vec2 to = fract(q) - 0.5 - (vec2(seed, fract(seed * 17.0)) - 0.5) * 0.4;
		float d = length(to);
		float wave = sin((d - t * 0.45) * 55.0) * smoothstep(0.07, 0.0, abs(d - t * 0.45)) * (1.0 - t);
		push += to / max(d, 0.01) * wave;
	}
	return push;
}

void fragment() {
	vec2 at = vec2(UV.x, 1.0 - UV.y);
	vec2 size = vec2(UV2.x, 1.0 - UV2.y);
	float has_edge = step(0.001, size.x);
	float pixel = max(max(fwidth(at.x), fwidth(at.y)), 0.0005);
	float near = 1.0 - smoothstep(0.02, 0.10, pixel);  // de lejos las lineas se apagan en vez de vibrar
	float top = step(0.6, world_normal.y);
	vec2 ground = top > 0.5 ? world.xz : vec2(world.x + world.z, world.y);
	vec4 wide = texture(blotch, ground * 0.055);
	vec4 mid = texture(blotch, ground * 0.21 + 0.37);
	vec4 fine = texture(blotch, ground * 0.9 + 0.11);

	// Tinta: borde de pulso irregular y grietas en algunas piedras.
	float edge = min(min(at.x, size.x - at.x), min(at.y, size.y - at.y)) + (fine.b - 0.5) * 0.035;
	float ink = (1.0 - smoothstep(ink_width, ink_width + max(pixel * 1.3, 0.006), edge)) * has_edge;
	float vein = abs(fine.r * 0.35 + mid.g * 0.65 - 0.5);
	float crack = (1.0 - smoothstep(0.004, 0.004 + max(pixel * 0.7, 0.004), vein)) * step(0.57, wide.b) * has_edge;
	if (grain) {
		vec2 p = size.y > size.x ? at.yx : at;
		float line = abs(texture(blotch, vec2(p.x * 0.12, p.y * 1.9) + size.yx).b - 0.5);
		crack = 1.0 - smoothstep(0.012, 0.012 + max(pixel, 0.012), line);
	}

	// Color: un tono por piedra, una mancha de otro tono, musgo y luz en el canto de arriba.
	vec3 tone = COLOR.rgb;
	tone *= 1.0 - 0.20 * smoothstep(0.545, 0.560, mid.r * 0.6 + fine.g * 0.4);
	float damp = smoothstep(0.55, 0.57, mid.r * 0.55 + wide.g * 0.45 + top * 0.03 + smoothstep(1.6, 0.0, world.y) * 0.05) * moss;
	tone = mix(tone, vec3(0.105, 0.140, 0.055), damp * 0.6);
	float lip = (1.0 - smoothstep(0.055, 0.055 + max(pixel, 0.008), size.y - at.y)) * near * has_edge;
	tone *= 1.0 + 0.35 * lip;

	// Charcos de contorno limpio, solo en el piso.
	float level = wide.r * 0.75 + mid.r * 0.25;
	float soft = max(fwidth(level), 0.002);
	float on_floor = top * step(world.y, 0.12) * puddles;
	float water = smoothstep(0.485 - soft, 0.485 + soft, level) * on_floor;
	float shore = (1.0 - smoothstep(0.004, 0.004 + soft * 2.0, abs(level - 0.485))) * on_floor * near;
	tone = mix(tone * 0.86, tone * 0.22, water);
	tone = mix(tone, INK, max(ink * mix(1.0, 0.35, water), crack * 0.75 * (1.0 - water)) * near * 0.92);
	tone += vec3(0.045, 0.055, 0.065) * shore;

	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(drops(world.xz).x, 0.0, drops(world.xz).y, 0.0)).xyz * 0.09 * water);
	ALBEDO = tone * (1.0 - haze);
	EMISSION = haze_color * haze;
	ROUGHNESS = mix(0.85, 0.03, water);
	SPECULAR = mix(0.12, 0.85, water);
}

void light() {
	// Se escalona en espacio perceptual: circulos de luz limpios alrededor del fuego y sombras de un solo tono.
	float bright = sqrt(max(dot(NORMAL, LIGHT), 0.0) * ATTENUATION) * TONES;
	float step_ = (floor(bright) + smoothstep(0.42, 0.58, fract(bright))) / TONES;
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * step_ * step_;
	float shine = pow(max(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0), 260.0);
	SPECULAR_LIGHT += LIGHT_COLOR / PI * shine * ATTENUATION * (1.0 - smoothstep(0.05, 0.3, ROUGHNESS)) * SPECULAR_AMOUNT * 1.5;
}
