shader_type canvas_item;
// рябь на реке в меню: строки отражения качаются по горизонтали, дальше от берега - сильнее
uniform float hz = 176.0;
void fragment() {
	vec2 sz = vec2(520.0, 290.0);
	vec2 px = floor(UV * sz);
	float k = clamp((px.y - hz) / 70.0, 0.12, 1.0);
	float off = sin(px.y * 0.9 + TIME * 2.1 + sin(px.x * 0.035 + TIME * 0.6) * 2.0) * 1.4 * k;
	COLOR = texture(TEXTURE, (px + vec2(floor(off + 0.5), 0.0) + 0.5) / sz);
}
