shader_type canvas_item;
// Персонаж прячется за запечённой геометрией комнаты (карта глубины)
uniform sampler2D depth_tex : filter_nearest;
uniform vec2 room_size = vec2(512.0, 366.0);
uniform float feet_d = 0.0;
uniform vec2 feet = vec2(0.0);
uniform vec3 light = vec3(1.0);
uniform float flash = 0.0;
uniform vec4 tint : source_color = vec4(0.0);
varying vec2 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float mx = max(c.r, max(c.g, c.b));
	float mn = min(c.r, min(c.g, c.b));
	float glow = smoothstep(0.35, 0.6, mx - mn) * step(0.85, mx);
	vec3 col = c.rgb * mix(light, vec3(1.0), glow);
	col = mix(col, tint.rgb, tint.a);
	col = mix(col, vec3(1.0), flash);
	vec2 uv = (floor(wp) + 0.5) / room_size;
	vec2 e = texture(depth_tex, uv).rg;
	float d = (floor(e.r * 255.0 + 0.5) * 256.0 + floor(e.g * 255.0 + 0.5)) / 65535.0 * 2400.0 - 400.0;
	float h = feet.y - wp.y;
	float my = feet_d + (h > 0.0 ? h * 0.577 : -h * 1.75) + 5.0;
	if (d > my && uv.x > 0.0 && uv.x < 1.0 && uv.y > 0.0 && uv.y < 1.0) {
		col = mix(col, vec3(0.16, 0.2, 0.4), 0.7);
		c.a *= 0.35;
	}
	COLOR = vec4(col, c.a * COLOR.a);
}
