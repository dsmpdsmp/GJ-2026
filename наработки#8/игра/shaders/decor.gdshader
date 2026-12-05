shader_type canvas_item;
// Лесные мелочи (main.gd decor_*): прячутся за запечённой геометрией квадрата леса, как персонажи, но без силуэта - просто не видны.
// flat - лежит на земле: выше якоря на экране - дальше по полу; иначе стоит вертикально, как персонаж.
uniform sampler2D depth_tex : filter_nearest;
uniform float d_range = 2400.0;
uniform vec2 room_size = vec2(512.0, 366.0);
uniform vec2 origin = vec2(0.0);
uniform float feet_d = 0.0;
uniform vec2 feet = vec2(0.0);
uniform vec3 light = vec3(1.0);
uniform bool is_flat = false;
varying vec2 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 px = floor(wp) + 0.5;
	vec2 uv = (px - origin) / room_size;
	vec2 e = texture(depth_tex, uv).rg;
	float d = (floor(e.r * 255.0 + 0.5) * 256.0 + floor(e.g * 255.0 + 0.5)) / 65535.0 * d_range - 400.0;
	float h = feet.y - wp.y;
	float my = is_flat ? feet_d - h * 1.732 + 10.0 : feet_d + (h > 0.0 ? h * 0.577 : -h * 1.75) + 5.0;
	if (d > my && uv.x > 0.0 && uv.x < 1.0 && uv.y > 0.0 && uv.y < 1.0) discard;
	COLOR = vec4(c.rgb * light, c.a * COLOR.a);
}
