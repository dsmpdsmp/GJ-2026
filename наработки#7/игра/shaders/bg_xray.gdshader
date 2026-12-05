shader_type canvas_item;
// Фон комнаты: то, что стоит перед героем (дерево, дом, колонна), вокруг него становится прозрачным.
// Ровно наполовину: 50% объекта + 50% того, что за ним (в лесу - земля из floor_tex, в остальных комнатах - тёмный фон).
uniform sampler2D depth_tex : filter_nearest;
uniform sampler2D floor_tex : filter_nearest;
uniform bool has_floor = false;
uniform float d_range = 2400.0;   // шкала глубины комнаты (rooms.json drange, огромный лес - больше)
uniform vec2 room_size = vec2(512.0, 366.0);
uniform vec2 origin = vec2(0.0);   // квадрат огромной карты (rooms.json chunk): где его левый верхний угол на карте; у обычных комнат 0
uniform int hn = 0;
uniform vec4 hs[6];   // xy - ноги героя на карте, z - глубина ног
varying vec2 wp;
void vertex() { wp = VERTEX + origin; }
float bayer(vec2 p) {
	int x = int(mod(p.x, 4.0)); int y = int(mod(p.y, 4.0));
	int i = x + y * 4;
	int m[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
	return (float(m[i]) + 0.5) / 16.0;
}
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	COLOR = c;
	if (hn > 0) {
		vec2 px = floor(wp) + 0.5;
		vec2 uv = (px - origin) / room_size;
		vec2 e = texture(depth_tex, uv).rg;
		float d = (floor(e.r * 255.0 + 0.5) * 256.0 + floor(e.g * 255.0 + 0.5)) / 65535.0 * d_range - 400.0;
		float rim = 0.86 + bayer(px) * 0.14;   // край окна - пиксельная лесенка, без размытия
		bool hole = false;
		for (int i = 0; i < 6; i++) {
			if (i >= hn) break;
			vec4 H = hs[i];
			float r = length((px - H.xy + vec2(0.0, 22.0)) / vec2(30.0, 38.0));
			if (r < rim) {
				float h = H.y - px.y;
				float my = H.z + (h > 0.0 ? h * 0.577 : -h * 1.75) + 5.0;
				if (d > my) hole = true;
			}
		}
		if (hole) {
			if (has_floor) COLOR.rgb = mix(c.rgb, texture(floor_tex, uv).rgb, 0.5);
			else COLOR.rgb = mix(c.rgb, c.rgb * 0.3 + vec3(0.03, 0.025, 0.07), 0.5);
		}
	}
}
