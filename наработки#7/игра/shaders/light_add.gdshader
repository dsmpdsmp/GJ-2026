shader_type canvas_item;
render_mode blend_add;

uniform int count = 0;
uniform vec4 lights[48];
uniform vec4 colors[48];
uniform vec2 screen_size = vec2(480.0, 270.0);

void fragment() {
	vec2 p = floor(UV * screen_size) + 0.5;
	vec3 col = vec3(0.0);
	for (int i = 0; i < 48; i++) {
		if (i >= count) {
			break;
		}
		vec4 l = lights[i];
		float d = distance(p, l.xy) / max(l.z * 0.8, 1.0);
		if (d < 1.0) {
			float b = d < 0.5 ? 1.0 : (d < 0.8 ? 0.55 : 0.2);
			col += colors[i].rgb * colors[i].a * b;
		}
	}
	COLOR = vec4(col, 1.0);
}
