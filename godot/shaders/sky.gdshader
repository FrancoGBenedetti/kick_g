shader_type sky;
// Noche de tormenta: nubes bajas iluminadas por la luna, que es la luz direccional de la escena.
uniform vec3 top : source_color = vec3(0.045, 0.065, 0.12);
uniform vec3 horizon : source_color = vec3(0.20, 0.27, 0.38);
uniform vec3 cloud : source_color = vec3(0.13, 0.17, 0.25);
uniform sampler2D blotch : filter_linear, repeat_enable;

void sky() {
	float up = max(EYEDIR.y, 0.0);
	vec3 tone = mix(horizon, top, smoothstep(0.0, 0.5, up));
	vec2 p = EYEDIR.xz / (up + 0.22);
	float n = texture(blotch, p * 0.09).r * 0.6 + texture(blotch, p * 0.23 + 0.3).g * 0.4;
	float body = smoothstep(0.36, 0.66, n) * smoothstep(0.0, 0.2, up);
	float moon = max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0);
	vec3 glow = vec3(0.55, 0.68, 0.95);
	vec3 lit = cloud * (0.45 + n) + glow * pow(moon, 14.0) * 0.55 * n;
	tone += glow * (pow(moon, 40.0) * 0.5 + smoothstep(0.9988, 0.9992, moon) * 2.2);
	COLOR = mix(tone, lit, body * 0.88);
}
