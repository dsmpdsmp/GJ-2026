shader_type canvas_item;
render_mode blend_add;

uniform int count = 0;
uniform vec4 lights[48];
uniform vec4 shapes[48];   // x - сплющивание по вертикали (пятно на земле в изометрии), y - 1: мягкий край с пиксельным растром
uniform vec4 colors[48];
uniform vec2 screen_size = vec2(480.0, 270.0);

// растр 4x4: мягкий спад света ступеньками, но без сплошных колец
float bayer(vec2 p) {
	int x = int(mod(p.x, 4.0)); int y = int(mod(p.y, 4.0));
	int i = x + y * 4;
	float m[16] = float[](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);
	return (m[i] + 0.5) / 16.0;
}
float falloff(vec2 p, vec4 l, vec4 sh, float k, bool soft_steps) {
	vec2 dv = p - l.xy;
	if (sh.x > 0.0) dv.y /= sh.x;
	float d = length(dv) / max(l.z * k, 1.0);
	if (d >= 1.0) return 0.0;
	if (sh.y > 0.5) {   // мягкий спад: ярко у центра, к краю плавно с растром
		float b = pow(1.0 - d, 1.6);
		return floor(b * 5.0 + bayer(p)) / 5.0;
	}
	return -1.0;
}
void fragment() {
	vec2 p = floor(UV * screen_size) + 0.5;
	vec3 col = vec3(0.0);
	for (int i = 0; i < 48; i++) {
		if (i >= count) {
			break;
		}
		vec4 l = lights[i];
		float sb = falloff(p, l, shapes[i], 0.9, true);
		if (sb >= 0.0) { col += colors[i].rgb * colors[i].a * sb; continue; }
		float d = distance(p, l.xy) / max(l.z * 0.8, 1.0);
		if (d < 1.0) {
			float b = d < 0.5 ? 1.0 : (d < 0.8 ? 0.55 : 0.2);
			col += colors[i].rgb * colors[i].a * b;
		}
	}
	COLOR = vec4(col, 1.0);
}
