shader_type canvas_item;
// рябь на реке: текстура спрайта — маска воды (белое = вода), поверх фона рисуются блики и тени волн
uniform vec2 sz = vec2(1792.0, 1124.0);

float wave(vec2 p, float t) {
	float u = p.x + p.y * 2.0;          // вдоль канала (изометрия)
	float v = p.x - p.y * 2.0;          // поперёк
	float a = sin(u * 0.085 + t * 1.7 + sin(v * 0.031 + t * 0.6) * 2.2);
	float b = sin(v * 0.062 - t * 1.2 + sin(u * 0.043 - t * 0.4) * 1.6);
	float c = sin((u + v) * 0.021 + t * 0.9);
	return a * 0.45 + b * 0.4 + c * 0.15;
}

void fragment() {
	float m = texture(TEXTURE, UV).r;
	vec2 p = floor(UV * sz);
	float h = wave(p, TIME);
	vec4 col = vec4(0.0);
	if (h > 0.8) col = vec4(0.88, 0.97, 1.0, 0.42);
	else if (h > 0.62) col = vec4(0.62, 0.84, 1.0, 0.2);
	else if (h < -0.72) col = vec4(0.02, 0.06, 0.16, 0.22);
	// редкие искорки
	float s = fract(sin(dot(floor(p / 3.0), vec2(12.9898, 78.233))) * 43758.5453);
	if (s > 0.996 && sin(TIME * 3.0 + s * 900.0) > 0.85) col = vec4(1.0, 1.0, 1.0, 0.75);
	col.a *= step(0.5, m);
	COLOR = col;
}
