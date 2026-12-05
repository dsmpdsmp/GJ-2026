shader_type canvas_item;
// Персонаж прячется за запечённой геометрией комнаты (карта глубины).
// Рядом с героем объект перед ним прозрачный (bg_xray.gdshader), поэтому там персонаж виден наполовину.
uniform sampler2D depth_tex : filter_nearest;
uniform float d_range = 2400.0;   // шкала глубины комнаты (rooms.json drange, огромный лес - больше)
uniform vec2 room_size = vec2(512.0, 366.0);
uniform vec2 origin = vec2(0.0);   // квадрат огромной карты (rooms.json chunk): где его левый верхний угол на карте; у обычных комнат 0
uniform float feet_d = 0.0;
uniform vec2 feet = vec2(0.0);
uniform vec3 light = vec3(1.0);
uniform float flash = 0.0;
uniform vec4 tint : source_color = vec4(0.0);
uniform int hn = 0;
uniform vec4 hs[6];   // ноги героев на карте: окна прозрачности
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
	vec2 px = floor(wp) + 0.5;
	vec2 uv = (px - origin) / room_size;
	vec2 e = texture(depth_tex, uv).rg;
	float d = (floor(e.r * 255.0 + 0.5) * 256.0 + floor(e.g * 255.0 + 0.5)) / 65535.0 * d_range - 400.0;
	float h = feet.y - wp.y;
	float my = feet_d + (h > 0.0 ? h * 0.577 : -h * 1.75) + 5.0;
	if (d > my && uv.x > 0.0 && uv.x < 1.0 && uv.y > 0.0 && uv.y < 1.0) {
		float a = 0.0;
		for (int i = 0; i < 6; i++) {
			if (i >= hn) break;
			float r = length((px - hs[i].xy + vec2(0.0, 22.0)) / vec2(30.0, 38.0));
			if (r < 0.86) a = 1.0;
		}
		if (a > 0.0) c.a *= 0.5;   // в окне прозрачности персонаж за объектом виден ровно наполовину
		else { col = mix(col, vec3(0.16, 0.2, 0.4), 0.7); c.a *= 0.35; }   // вне окна - силуэт
	}
	COLOR = vec4(col, c.a * COLOR.a);
}
