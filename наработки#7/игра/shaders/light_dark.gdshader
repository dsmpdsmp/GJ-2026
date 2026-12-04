shader_type canvas_item;

uniform int count = 0;
uniform vec4 lights[48];
uniform vec2 screen_size = vec2(480.0, 270.0);
uniform float ambient = 0.8;
uniform vec4 dark_color : source_color = vec4(0.035, 0.02, 0.07, 1.0);

void fragment() {
	vec2 p = floor(UV * screen_size) + 0.5;
	float lit = 0.0;
	for (int i = 0; i < 48; i++) {
		if (i >= count) {
			break;
		}
		vec4 l = lights[i];
		float d = distance(p, l.xy) / max(l.z, 1.0);
		if (d < 1.0) {
			float b = d < 0.42 ? 1.0 : (d < 0.66 ? 0.72 : (d < 0.86 ? 0.42 : 0.15));
			lit = 1.0 - (1.0 - lit) * (1.0 - b * l.w);
		}
	}
	COLOR = vec4(dark_color.rgb, ambient * (1.0 - lit));
}
