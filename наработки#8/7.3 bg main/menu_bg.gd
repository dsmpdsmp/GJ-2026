extends Node2D
# Живой задник главного меню: локации из самой игры крупным планом (их же кадры анимации) и короткие сценки
# из персонажей игры - рыцарь выручает ребёнка, плохие люди убегают при виде рыцаря. Сценки идут по очереди, между ними затемнение.
# Узел - ребёнок ui и рисуется под ним (кнопки и название поверх).


# Сцена: room - комната игры, org - левый верх кадра в координатах комнаты, len - длительность,
# tint - мрачный тон поверх, amb - свет на героях вдали от огней, lights - [точка, цвет, радиус],
# cast - [кто, спрайт]; keys - ключи движения: [время, точка, анимация, (куда смотреть или null)];
# zoom - увеличение (по умолчанию 2), vf - кадров анимации в картинке комнаты, pan - [откуда, куда] медленный проезд камеры,
# glow - цвет мерцающего света поверх, spread - разброс искр; fog - плотность тумана; eyes - из темноты по краям кадра
# смотрят глаза; storm - моменты далёких вспышек молнии;
# emote - [время, кто, значок над головой]; magic - [с, по, кто колдует, в кого, цвет]; fx - частицы.
const SCENES := [
	# деревня горит: потерявшийся мальчик у пожара, рыцарь находит его и выводит к матери
	{"name": "village", "room": "village", "org": Vector2(735, 395), "len": 17.0,
		"tint": Color(0.05, 0.03, 0.12, 0.28), "amb": Color(0.5, 0.5, 0.66),
		"lights": [[Vector2(985, 470), Color(1.08, 0.82, 0.62), 110.0]], "fx": ["ember", "ash"], "ember": Vector2(985, 470),
		"cast": {"boy": "boy", "fighter": "fighter", "mom": "woman"},
		"keys": {
			"boy": [[0.0, Vector2(920, 502), "idle", Vector2(985, 470)], [5.0, Vector2(920, 502), "idle", Vector2(898, 515)], [6.5, Vector2(920, 502), "walk", null],
				[7.5, Vector2(907, 510), "idle", Vector2(898, 515)], [11.2, Vector2(907, 510), "run", null], [11.5, Vector2(910, 525), "run", null], [11.9, Vector2(895, 527), "idle", Vector2(884, 532)]],
			"fighter": [[0.0, Vector2(850, 555), "walk", null], [4.5, Vector2(898, 515), "idle", Vector2(920, 502)], [9.0, Vector2(898, 515), "idle", Vector2(884, 532)],
				[12.6, Vector2(898, 515), "idle", Vector2(895, 527)], [13.4, Vector2(898, 515), "walk", null], [17.0, Vector2(968, 548), "idle", null]],
			"mom": [[0.0, Vector2(862, 580), "idle", null], [9.0, Vector2(862, 580), "run", null], [10.4, Vector2(884, 532), "idle", Vector2(907, 510)]]},
		"emote": [[1.0, "boy", "..."], [5.0, "boy", "?"], [10.4, "mom", "!"]], "magic": []},
	# площадь ночью: маг культа гонится за мальчиком, тот прячется за паладина на посту, маг удирает
	{"name": "square", "room": "square", "org": Vector2(1060, 622), "len": 16.0,
		"tint": Color(0.02, 0.03, 0.16, 0.5), "amb": Color(0.42, 0.46, 0.68),
		"lights": [[Vector2(1035, 715), Color(1.15, 0.55, 0.42), 230.0]], "fx": ["dust"], "ember": Vector2(1040, 720),
		"cast": {"boy": "boy", "paladin": "paladin", "mage": "cultmage"},
		"keys": {
			"boy": [[0.0, Vector2(1330, 688), "run", null], [2.2, Vector2(1240, 702), "run", null], [2.6, Vector2(1246, 736), "run", null], [3.1, Vector2(1216, 742), "idle", Vector2(1262, 702)],
				[8.0, Vector2(1216, 742), "idle", Vector2(1236, 722)], [10.0, Vector2(1216, 742), "walk", null], [16.0, Vector2(1214, 806), "idle", null]],
			"mage": [[0.0, Vector2(1352, 676), "walk", null], [3.6, Vector2(1262, 702), "cast", Vector2(1216, 742)], [4.4, Vector2(1262, 702), "idle", Vector2(1236, 722)],
				[5.4, Vector2(1262, 702), "run", null], [7.0, Vector2(1352, 668), "idle", null]],
			"paladin": [[0.0, Vector2(1225, 728), "idle", Vector2(1330, 690)], [3.6, Vector2(1225, 728), "walk", null], [4.2, Vector2(1236, 722), "idle", Vector2(1262, 702)],
				[7.6, Vector2(1236, 722), "idle", Vector2(1216, 742)], [10.0, Vector2(1236, 722), "walk", null], [16.0, Vector2(1240, 800), "idle", null]]},
		"emote": [[0.4, "boy", "!"], [4.4, "mage", "!"], [8.2, "boy", "..."]], "magic": [[3.6, 4.4, "mage", "boy", Color(0.9, 0.2, 0.15)]]},
	# изба: жрец культа проводит обряд над мальчиком, рыцарь врывается - культисты бегут, рыцарь уводит ребёнка
	{"name": "house", "room": "house", "org": Vector2(300, 95), "len": 17.0,
		"tint": Color(0.02, 0.01, 0.06, 0.12), "amb": Color(0.46, 0.44, 0.62),
		"lights": [[Vector2(385, 140), Color(1.1, 0.78, 0.52), 90.0], [Vector2(497, 160), Color(0.8, 0.55, 1.0), 60.0]], "fx": ["dust"], "glow": Color(0.6, 0.3, 1.0, 0.015), "ember": Vector2(385, 140),
		"cast": {"boy": "boy", "fighter": "fighter", "priest": "cultpriest", "guard": "cultist"},
		"keys": {
			"boy": [[0.0, Vector2(482, 198), "idle", Vector2(450, 189)], [8.5, Vector2(482, 198), "idle", Vector2(470, 206)], [11.5, Vector2(482, 198), "walk", null], [16.5, Vector2(474, 268), "idle", null]],
			"priest": [[0.0, Vector2(450, 189), "cast", Vector2(482, 198)], [5.3, Vector2(450, 189), "idle", Vector2(452, 240)], [6.0, Vector2(450, 189), "run", null], [6.6, Vector2(420, 228), "run", null], [7.4, Vector2(415, 282), "idle", null]],
			"guard": [[0.0, Vector2(437, 203), "idle", Vector2(430, 240)], [4.8, Vector2(437, 203), "idle", Vector2(452, 240)], [5.6, Vector2(437, 203), "run", null], [6.2, Vector2(405, 235), "run", null], [7.0, Vector2(400, 284), "idle", null]],
			"fighter": [[0.0, Vector2(452, 268), "idle", null], [4.0, Vector2(452, 268), "run", null], [4.8, Vector2(452, 240), "idle", Vector2(437, 203)],
				[7.2, Vector2(452, 240), "walk", null], [8.5, Vector2(464, 214), "idle", Vector2(482, 198)], [11.5, Vector2(464, 214), "walk", null], [16.5, Vector2(436, 270), "idle", null]]},
		"emote": [[4.9, "guard", "!"], [5.3, "priest", "!"], [9.0, "boy", "?"]], "magic": [[0.0, 5.3, "priest", "boy", Color(0.7, 0.3, 1.0)]]},
	# у колодца: двое культистов зажали мальчика, мимо идёт дозор - рыцарь и жрица, культисты разбегаются, жрица лечит мальчика
	{"name": "well", "room": "village", "org": Vector2(520, 330), "len": 19.0,
		"tint": Color(0.05, 0.03, 0.12, 0.32), "amb": Color(0.5, 0.48, 0.64),
		"lights": [[Vector2(430, 470), Color(1.05, 0.7, 0.5), 160.0]], "fx": ["ash"], "ember": Vector2(430, 470),
		"cast": {"boy": "boy", "paladin": "paladin", "cleric": "cleric", "c1": "cultist", "c2": "cultist"},
		"keys": {
			"boy": [[0.0, Vector2(702, 440), "idle", Vector2(680, 445)], [3.5, Vector2(702, 440), "idle", Vector2(704, 414)], [8.0, Vector2(702, 440), "idle", Vector2(690, 452)],
				[13.7, Vector2(702, 440), "walk", null], [18.5, Vector2(710, 536), "idle", null]],
			"c1": [[0.0, Vector2(660, 350), "walk", null], [2.6, Vector2(680, 398), "walk", null], [4.0, Vector2(704, 414), "idle", Vector2(702, 440)], [6.6, Vector2(704, 414), "idle", Vector2(700, 500)],
				[7.2, Vector2(704, 414), "run", null], [7.7, Vector2(680, 398), "run", null], [8.8, Vector2(662, 318), "idle", null]],
			"c2": [[0.0, Vector2(800, 440), "walk", null], [4.4, Vector2(742, 458), "idle", Vector2(702, 440)], [6.8, Vector2(742, 458), "idle", Vector2(700, 500)],
				[7.3, Vector2(742, 458), "run", null], [8.6, Vector2(830, 428), "idle", null]],
			"paladin": [[0.0, Vector2(684, 525), "idle", null], [4.8, Vector2(684, 525), "walk", null], [7.5, Vector2(712, 466), "idle", Vector2(742, 458)],
				[10.0, Vector2(712, 466), "idle", Vector2(704, 414)], [13.5, Vector2(712, 466), "walk", null], [18.5, Vector2(730, 528), "idle", null]],
			"cleric": [[0.0, Vector2(706, 536), "idle", null], [5.2, Vector2(706, 536), "walk", null], [8.0, Vector2(690, 452), "idle", Vector2(702, 440)],
				[8.4, Vector2(690, 452), "cast", Vector2(702, 440)], [12.0, Vector2(690, 452), "idle", Vector2(702, 440)], [13.5, Vector2(690, 452), "walk", null], [14.6, Vector2(702, 480), "walk", null], [18.5, Vector2(694, 540), "idle", null]]},
		"emote": [[1.5, "boy", "..."], [6.5, "c1", "!"], [6.7, "c2", "!"]], "magic": [[8.4, 12.0, "cleric", "boy", Color(0.4, 1.0, 0.5)]]},
	# --- сцены без персонажей: только сами локации, ночь, туман, чужие глаза в темноте ---
	# знак культа на площади: руны тлеют и пульсируют, над кругом поднимаются искры, вдали сверкает
	{"name": "sign", "room": "st_sign", "vf": 1, "zoom": 1.0, "org": Vector2(0, 0), "pan": [Vector2(-74, -8), Vector2(-52, 6)], "len": 16.0,
		"tint": Color(0.03, 0.0, 0.06, 0.3), "glow": Color(1.0, 0.2, 0.05, 0.05), "fx": ["ember", "ash"], "ember": Vector2(240, 165), "spread": Vector2(110, 40),
		"fog": 0.35, "eyes": true, "storm": [6.0, 12.5],
		"cast": {}, "keys": {}},
	# пустая таверна глубокой ночью: камин догорает, кот не спит, а в окна кто-то смотрит
	{"name": "tavern", "room": "tv_bg", "vf": 20, "zoom": 1.0, "org": Vector2(0, 0), "pan": [Vector2(30, 40), Vector2(450, 150)], "len": 18.0,
		"tint": Color(0.02, 0.02, 0.1, 0.6), "glow": Color(1.0, 0.4, 0.1, 0.015), "fx": ["dust"], "ember": Vector2(490, 230),
		"fog": 0.12, "eyes": true,
		"cast": {}, "keys": {}},
	# опустевшая площадь ночью: туман между прилавками, из переулков смотрят, вдали гроза
	{"name": "square_empty", "room": "square", "zoom": 1.0, "org": Vector2(0, 0), "pan": [Vector2(720, 300), Vector2(1080, 640)], "len": 18.0,
		"tint": Color(0.02, 0.03, 0.16, 0.62), "glow": Color(0.4, 0.5, 1.0, 0.015), "fx": ["ash"], "ember": Vector2(1040, 720),
		"fog": 0.45, "eyes": true, "storm": [4.5, 13.0],
		"cast": {}, "keys": {}},
	# догорающая деревня без людей: туман с леса, в чаще глаза
	{"name": "village_empty", "room": "village", "zoom": 1.0, "org": Vector2(0, 0), "pan": [Vector2(470, 250), Vector2(850, 340)], "len": 18.0,
		"tint": Color(0.04, 0.02, 0.12, 0.42), "fx": ["ember", "ash"], "ember": Vector2(985, 470), "spread": Vector2(40, 45),
		"fog": 0.4, "eyes": true, "storm": [9.0],
		"cast": {}, "keys": {}},
	# лавка аукциона ночью: свечи погасли, в арке двери и в окнах кто-то есть
	{"name": "auction", "room": "auction", "zoom": 1.0, "org": Vector2(0, 0), "pan": [Vector2(10, 40), Vector2(64, 118)], "len": 16.0,
		"tint": Color(0.01, 0.02, 0.1, 0.62), "glow": Color(0.3, 0.9, 0.5, 0.012), "fx": ["dust"], "ember": Vector2(240, 240),
		"fog": 0.12, "eyes": true,
		"cast": {}, "keys": {}},
]

# где по краям кадра (в его координатах) могут открыться глаза
const EYES := [Vector2(440, 28), Vector2(458, 246), Vector2(334, 18), Vector2(268, 254)]

var cur := 0
var t := 0.0
var sc: Dictionary
var world: Node2D
var bg: Sprite2D
var actors := {}
var fx: FX
var vig: Texture2D
var fog: Texture2D
var rooms: Dictionary   # rooms.json игры: привязка картинки комнаты к её сетке (для карты глубины)

# как unit.gdshader в игре: персонаж прячется за запечённой геометрией комнаты (за стеной, колодцем, мебелью
# остаётся полупрозрачный силуэт). Отличие одно: мир меню увеличен, поэтому точку переводим обратно в пиксели комнаты.
const DEPTH_SHADER := """
shader_type canvas_item;
uniform sampler2D depth_tex : filter_nearest;
uniform vec2 room_size = vec2(512.0, 366.0);
uniform float feet_d = 0.0;
uniform vec2 feet = vec2(0.0);
uniform vec3 light = vec3(1.0);
uniform vec2 off = vec2(0.0);
uniform float zoom = 2.0;
varying vec2 wp;
void vertex() { wp = ((MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - off) / zoom; }
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float mx = max(c.r, max(c.g, c.b));
	float mn = min(c.r, min(c.g, c.b));
	float glow = smoothstep(0.35, 0.6, mx - mn) * step(0.85, mx);
	vec3 col = c.rgb * mix(light, vec3(1.0), glow);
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
"""
var depth_sh: Shader

class Actor extends Node2D:
	var spr: Sprite2D
	var mat: ShaderMaterial
	var row := 0

class Back extends Node2D:   # чёрная подложка там, где картинка комнаты кончилась
	func _draw() -> void: draw_rect(Rect2(0, 0, 480, 270), Color.BLACK)

class FX extends Node2D:
	var parts: Array = []
	var black := 1.0
	var emotes: Array = []   # [точка на экране, значок, прозрачность]
	var vig: Texture2D
	var tint := Color(0, 0, 0, 0)
	var glow := Color(1.0, 0.35, 0.08, 0.04)
	var fog: Texture2D
	var fog_a := 0.0
	var fog_at := Vector2.ZERO
	var eyes: Array = []   # [точка на экране, открытость 0..1]
	var flash := 0.0
	func _draw() -> void:
		draw_rect(Rect2(0, 0, 480, 270), tint)
		draw_rect(Rect2(0, 0, 480, 270), glow)
		if fog_a > 0:   # два слоя тумана плывут с разной скоростью
			draw_set_transform(Vector2.ZERO, 0, Vector2(2, 2))   # туман крупнее: текстура в 2 раза
			for k in 2:
				var o: Vector2 = (fog_at * (0.3 + 0.15 * k)).posmodv(Vector2(256, 144))
				draw_texture_rect(fog, Rect2(o - Vector2(256, 144), Vector2(512, 288)), true, Color(1, 1, 1, fog_a * (0.7 - 0.25 * k)))
			draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
		for e in eyes:   # пара тлеющих глаз в темноте
			var a: float = e[1]
			if a <= 0: continue
			var q: Vector2 = (e[0] as Vector2).floor()
			draw_rect(Rect2(q - Vector2(6, 4), Vector2(20, 10)), Color(1, 0.1, 0.05, 0.1 * a))
			draw_rect(Rect2(q - Vector2(3, 2), Vector2(14, 6)), Color(1, 0.1, 0.05, 0.12 * a))
			var h := 1 + int(a > 0.5)
			draw_rect(Rect2(q, Vector2(3, h)), Color(1, 0.3, 0.12, a))
			draw_rect(Rect2(q + Vector2(5, 0), Vector2(3, h)), Color(1, 0.3, 0.12, a))
		for p in parts:
			var f: float = clampf(minf(p.age, p.life - p.age) * 2.0, 0, 1)
			var c: Color = p.c; c.a *= f
			draw_rect(Rect2(p.pos.floor(), Vector2(2, 2)), c)
		draw_texture_rect(vig, Rect2(0, 0, 480, 270), false)
		if flash > 0: draw_rect(Rect2(0, 0, 480, 270), Color(0.7, 0.75, 1.0, flash))
		var font := ThemeDB.fallback_font
		for e in emotes:
			var w := font.get_string_size(e[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
			var at: Vector2 = e[0] - Vector2(w / 2, 0)
			draw_string_outline(font, at, e[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, 6, Color(0, 0, 0, e[2]))
			draw_string(font, at, e[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color(1, 0.92, 0.7, e[2]))
		if black > 0: draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, black))

func _ready() -> void:
	show_behind_parent = true
	vig = _vignette(); fog = _fog()
	rooms = JSON.parse_string(FileAccess.get_file_as_string("res://assets/rooms.json"))
	depth_sh = Shader.new(); depth_sh.code = DEPTH_SHADER
	cur = randi() % SCENES.size()
	build(cur)

func build(i: int) -> void:
	for c in get_children(): c.queue_free()
	actors.clear(); cur = i; sc = SCENES[i]; t = 0.0
	var back := Back.new(); back.z_index = -2; add_child(back)
	world = Node2D.new(); world.scale = Vector2.ONE * zoom(); world.y_sort_enabled = true; add_child(world)
	bg = Sprite2D.new(); bg.centered = false; bg.texture = load("res://assets/%s.png" % sc.room); bg.vframes = sc.get("vf", 6); bg.z_index = -1
	bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; world.add_child(bg)
	for k in sc.cast:
		var sk: String = sc.cast[k]
		var a := Actor.new(); a.spr = Sprite2D.new(); a.spr.texture = load("res://assets/%s.png" % sk); a.spr.hframes = 15; a.spr.vframes = 4
		a.spr.centered = false; a.spr.position = Vector2(-36, -58); a.spr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		a.add_child(a.spr); world.add_child(a); actors[k] = a
		if rooms.has(sc.room):
			a.mat = ShaderMaterial.new(); a.mat.shader = depth_sh; a.spr.material = a.mat
			a.mat.set_shader_parameter("depth_tex", load("res://assets/%s_depth.png" % sc.room))
			a.mat.set_shader_parameter("room_size", Vector2(rooms[sc.room].w, rooms[sc.room].h))
	fx = FX.new(); fx.vig = vig; fx.fog = fog; fx.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED; fx.fog_a = sc.get("fog", 0.0); fx.tint = sc.tint; add_child(fx)
	_process(0.0)

func _fog() -> Texture2D:
	var n := FastNoiseLite.new(); n.frequency = 0.012; n.fractal_octaves = 4; n.seed = 7
	var src := n.get_seamless_image(256, 144)
	var im := Image.create(256, 144, false, Image.FORMAT_RGBA8)
	for y in 144:
		for x in 256:
			var v := clampf((src.get_pixel(x, y).r - 0.42) * 2.2, 0, 1)
			im.set_pixel(x, y, Color(0.55, 0.58, 0.72, v * v))
	return ImageTexture.create_from_image(im)

func _vignette() -> Texture2D:
	var im := Image.create(240, 135, false, Image.FORMAT_RGBA8)
	for y in 135:
		for x in 240:
			var d := Vector2((x - 120.0) / 120.0, (y - 67.5) / 67.5).length()
			im.set_pixel(x, y, Color(0.01, 0.0, 0.03, clampf((d - 0.55) * 1.1, 0, 0.85)))
	return ImageTexture.create_from_image(im)

func _key(k: String, tm: float) -> Array:
	# -> [точка, анимация, направление взгляда, время с начала отрезка]
	var ks: Array = sc.keys[k]; var i := 0
	while i + 1 < ks.size() and ks[i + 1][0] <= tm: i += 1
	var a: Array = ks[i]; var pos: Vector2 = a[1]; var dir := Vector2.ZERO
	if i + 1 < ks.size():
		var b: Array = ks[i + 1]; var u := clampf((tm - a[0]) / (b[0] - a[0]), 0, 1)
		if a[2] in ["walk", "run"]: pos = a[1].lerp(b[1], u); dir = b[1] - a[1]
	if a[3] != null: dir = a[3] - pos
	return [pos, a[2], dir, tm - a[0]]

func _row(d: Vector2, old: int) -> int:
	if d.length() < 0.01: return old
	if d.x >= 0: return 0 if d.y >= 0 else 3
	return 1 if d.y >= 0 else 2

func _process(dt: float) -> void:
	t += dt
	if t > sc.len: build((cur + 1) % SCENES.size()); return
	var org := _org(t)
	var pan := Vector2(sin(t * 0.25) * 4.0, sin(t * 0.17) * 2.0)
	world.position = (-(org + pan) * zoom()).round()
	var ms := Time.get_ticks_msec()
	bg.frame = int(ms / 125) % bg.vframes
	var flick := 0.5 + 0.5 * sin(ms * 0.013) * sin(ms * 0.0071)
	for k in actors:
		var a: Actor = actors[k]; var s := _key(k, t); var an: String = s[1]; var et: float = s[3]
		a.position = (s[0] as Vector2).round(); a.row = _row(s[2], a.row)
		var fr := int(t * 4) % 4
		match an:
			"walk": fr = 4 + int(t * 10) % 6
			"run": fr = 4 + int(t * 16) % 6
			"attack": fr = 10 + mini(4, int(et / 0.07))
			"fight": fr = 10 + mini(4, int(fmod(et, 0.5) / 0.06)) if fmod(et, 0.5) < 0.3 else int(t * 4) % 4
			"cast": fr = 10 + mini(2, int(fmod(et, 0.8) / 0.12)) if fmod(et, 0.8) < 0.4 else 12
		a.spr.frame = a.row * 15 + fr
		var c: Color = sc.amb
		for l in sc.lights:
			var w := clampf(1.0 - a.position.distance_to(l[0]) / l[2], 0, 1) * (0.85 + 0.15 * flick)
			c = c.lerp(l[1], w)
		if a.mat != null:
			var inf: Dictionary = rooms[sc.room]
			var u: float = (a.position.x - inf.ox) / 0.70711; var v: float = (a.position.y - inf.oy) / 0.35355
			a.mat.set_shader_parameter("feet", a.position); a.mat.set_shader_parameter("feet_d", v * 0.61237)   # (x+y) сетки = v
			a.mat.set_shader_parameter("light", Vector3(c.r, c.g, c.b))
			a.mat.set_shader_parameter("off", world.position); a.mat.set_shader_parameter("zoom", zoom())
		else: a.spr.modulate = Color(c.r, c.g, c.b, 1)
	var gl: Color = sc.get("glow", Color(1.0, 0.35, 0.08, 0.03))
	fx.glow = Color(gl.r, gl.g, gl.b, gl.a * (1.0 + flick) * (0.8 + 0.2 * sin(t * 1.3)))
	fx.tint = Color(sc.tint.r, sc.tint.g, sc.tint.b, sc.tint.a * (1.0 + 0.18 * sin(t * 0.6)))   # свет то слабеет, то возвращается
	fx.fog_at = world.position * 0.5 + Vector2(t * 9.0, sin(t * 0.3) * 6.0)
	fx.eyes.clear()
	var ei := 0
	for q in (EYES if sc.get("eyes", false) else []):   # каждая пара открывается в свой момент, моргает и гаснет
		var u := t + ei * 4.3 + 2.0; var ph := fmod(u, 9.0); ei += 1
		var a := clampf(minf(ph - 1.0, 5.0 - ph), 0, 1) if ph > 1.0 and ph < 5.0 else 0.0
		if absf(ph - 3.0) < 0.08: a = 0.0
		var tm := u - ph + 3.0 - ei * 4.3 - 2.0 + 4.3   # середина этого появления: глаза привязаны к месту, а не к экрану
		fx.eyes.append([_scr(_org(tm) + q / zoom()), a])
	fx.flash = 0.0
	for h in sc.get("storm", []):   # двойная вспышка молнии вдали
		var d: float = t - h
		if d > 0 and d < 0.1: fx.flash = 0.22
		elif d > 0.22 and d < 0.3: fx.flash = 0.14
	fx.black = clampf(1.0 - t, 0, 1) + clampf((t - (sc.len - 1.5)) / 1.5, 0, 1)
	fx.emotes.clear()
	for e in sc.get("emote", []):   # значок над головой: появляется, подпрыгивает и гаснет
		var et: float = t - e[0]
		if et > 0 and et < 1.4 and actors.has(e[1]):
			fx.emotes.append([_scr(actors[e[1]].position + Vector2(0, -26 - 3 * maxf(0, 1 - et * 6))), e[2], clampf(minf(et * 8, (1.4 - et) * 4), 0, 1)])
	_parts(dt)
	fx.queue_redraw()

func _org(tm: float) -> Vector2:
	if sc.has("pan"): return (sc.pan[0] as Vector2).lerp(sc.pan[1], smoothstep(0.0, 1.0, tm / sc.len))
	return sc.org

func zoom() -> float: return sc.get("zoom", 2.0)

func _scr(q: Vector2) -> Vector2: return q * zoom() + world.position

func _parts(dt: float) -> void:
	var e: Vector2 = sc.ember
	var sp: Vector2 = sc.get("spread", Vector2(30, 35))
	if "ember" in sc.fx and randf() < dt * 16:   # искры от пожара
		fx.parts.append({"pos": _scr(e + Vector2(randf_range(-sp.x, sp.x), randf_range(-sp.y, 0))), "v": Vector2(randf_range(-6, 18), randf_range(-50, -25)), "life": randf_range(1.5, 3.5), "age": 0.0, "c": Color(1.0, randf_range(0.5, 0.85), 0.25), "k": 0})
	if "lava" in sc.fx and randf() < dt * 10:   # искры из провала
		fx.parts.append({"pos": _scr(e + Vector2(randf_range(-90, 90), randf_range(-40, 40))), "v": Vector2(randf_range(-4, 4), randf_range(-30, -14)), "life": randf_range(1.5, 3.0), "age": 0.0, "c": Color(1.0, randf_range(0.3, 0.6), 0.15), "k": 0})
	if "ash" in sc.fx and randf() < dt * 10:   # пепел
		fx.parts.append({"pos": Vector2(randf_range(0, 500), -4), "v": Vector2(randf_range(-10, 4), randf_range(12, 22)), "life": 14.0, "age": 0.0, "c": Color(0.62, 0.58, 0.6, 0.7), "k": 1})
	if "dust" in sc.fx and randf() < dt * 4:   # пылинки в полумраке
		fx.parts.append({"pos": Vector2(randf_range(240, 480), randf_range(60, 260)), "v": Vector2(randf_range(-3, 3), randf_range(-3, 2)), "life": randf_range(3, 6), "age": 0.0, "c": Color(0.8, 0.75, 0.9, 0.35), "k": 1})
	for m in sc.get("magic", []):   # колдовство: искры летят от колдующего к цели
		if t > m[0] and t < m[1] and actors.has(m[2]) and actors.has(m[3]) and randf() < dt * 30:
			var a: Vector2 = _scr(actors[m[2]].position + Vector2(0, -16)); var b: Vector2 = _scr(actors[m[3]].position + Vector2(0, -12))
			fx.parts.append({"pos": a + Vector2(randf_range(-4, 4), randf_range(-4, 4)), "v": (b - a) / 0.6 + Vector2(randf_range(-10, 10), randf_range(-10, 10)), "life": 0.6, "age": 0.0, "c": m[4], "k": 2})
	for p in fx.parts:
		p.age += dt; p.pos += p.v * dt
		if p.k == 0: p.v.x += sin(p.age * 4.0) * 20 * dt
		elif p.k == 1: p.pos.x += sin(p.age * 1.5 + p.pos.y * 0.05) * 6 * dt
	fx.parts = fx.parts.filter(func(p): return p.age < p.life and p.pos.y < 280)
