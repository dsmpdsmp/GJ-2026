extends RefCounted
# Живой задник главного меню: три сцены от первого лица (горящая деревня, город под луной, осенний лес с культистом).
# Слои 520x290 смещаются с разной силой (дрейф камеры), поверх туман, облака, огонь, окна, лучи и частицы. Сцены сменяются наплывом.
# Картинки рисует исходники/menu_bg.py.

const SCENES := [
	{"n": "village", "l": ["sky", "far", "mid", "fire", "near"], "fog": Color(0.55, 0.25, 0.25, 0.35), "fy": 150.0, "p": "ember"},
	{"n": "city", "l": ["sky", "far", "win", "mid", "near"], "fog": Color(0.55, 0.65, 0.85, 0.22), "fy": 165.0, "p": "fly"},
	{"n": "forest", "l": ["sky", "far", "rays", "mid", "near"], "fog": Color(1.0, 0.95, 0.85, 0.5), "fy": 130.0, "p": "leaf"},
]
const DEPTH := {"sky": 2.0, "far": 5.0, "win": 5.0, "mid": 10.0, "fire": 10.0, "rays": 7.0, "near": 18.0}
const HOLD := 16.0   # секунд на сцену
const FADE := 2.5

var tex := {}
var t := 0.0
var cur := 0
var parts: Array = []

func _init() -> void:
	for s in SCENES:
		for l in s.l: tex[s.n + "_" + l] = load("res://assets/mb_%s_%s.png" % [s.n, l])
	for k in ["fog", "cloud", "title"]: tex[k] = load("res://assets/mb_%s.png" % k)
	cur = randi() % SCENES.size()

func step(dt: float) -> void:
	t += dt
	if t > HOLD: t -= HOLD; cur = (cur + 1) % SCENES.size(); parts = parts.filter(func(p): return p.s == cur)
	_spawn(cur, dt)
	if t > HOLD - FADE: _spawn((cur + 1) % SCENES.size(), dt)
	for p in parts:
		p.age += dt; p.pos += p.v * dt
		match p.k:
			"ember": p.v.x += sin(p.age * 3 + p.ph) * 12 * dt; p.v.y -= 4 * dt
			"leaf": p.pos.x += sin(p.age * 2.2 + p.ph) * 22 * dt
			"fly": p.pos += Vector2(sin(p.age * 1.3 + p.ph), cos(p.age * 1.7 + p.ph)) * 8 * dt
	parts = parts.filter(func(p): return p.age < p.life)

func _spawn(i: int, dt: float) -> void:
	var k: String = SCENES[i].p
	var rate: float = {"ember": 9.0, "leaf": 5.0, "fly": 2.0}[k]
	if randf() > rate * dt: return
	var p := {"k": k, "s": i, "age": 0.0, "ph": randf() * TAU}
	match k:
		"ember": p.pos = Vector2(randf_range(60, 440), randf_range(150, 200)); p.v = Vector2(randf_range(10, 30), randf_range(-40, -20)); p.life = randf_range(3, 6)
		"leaf": p.pos = Vector2(randf_range(-20, 460), -8); p.v = Vector2(randf_range(8, 22), randf_range(16, 30)); p.life = 14.0; p.c = [Color("a82a20"), Color("d04a2a"), Color("e8843a"), Color("f0b04a")].pick_random()
		"fly": p.pos = Vector2(randf_range(80, 400), randf_range(200, 260)); p.v = Vector2.ZERO; p.life = randf_range(4, 8)
	parts.append(p)

func _off(d: float, sh: float) -> Vector2:
	var u := t + sh
	return Vector2(-20, -10) + Vector2(sin(u * 0.11) * d, sin(u * 0.07 + 1.0) * d * 0.5)

func draw(ci: CanvasItem) -> void:
	_scene(ci, cur, 1.0)
	if t > HOLD - FADE: _scene(ci, (cur + 1) % SCENES.size(), (t - HOLD + FADE) / FADE)
	ci.draw_texture(tex.title, Vector2(15, 15))

func _scene(ci: CanvasItem, i: int, a: float) -> void:
	var s: Dictionary = SCENES[i]; var sh := float(i) * 40.0   # у каждой сцены своя фаза дрейфа
	var tt := Time.get_ticks_msec() / 1000.0
	for l in s.l:
		var o := _off(DEPTH[l], sh); var m := Color(1, 1, 1, a)
		match l:
			"fire": m.a = a * (0.75 + 0.25 * sin(tt * 13.0) * sin(tt * 7.3)); o.y += sin(tt * 9.0)
			"win": m.a = a * (0.8 + 0.2 * sin(tt * 1.3))
			"rays": m.a = a * (0.16 + 0.08 * sin(tt * 0.6))
		ci.draw_texture(tex[s.n + "_" + l], o, m)
		if l == "sky" and s.n == "city":   # облака плывут мимо луны
			var cx := fposmod(tt * 6.0, 1040.0)
			for k in 2: ci.draw_texture(tex.cloud, Vector2(-cx + k * 1040, 20) + o * 0.5, Color(1, 1, 1, a * 0.85))
		if l == "mid":   # туман между средним и ближним планом
			var fx := fposmod(tt * 9.0, 1040.0); var c: Color = s.fog; c.a *= a
			for k in 2: ci.draw_texture(tex.fog, Vector2(-fx + k * 1040, s.fy) + o * 0.6, c)
			var fx2 := fposmod(tt * 4.0 + 500, 1040.0); c.a *= 0.6
			for k in 2: ci.draw_texture(tex.fog, Vector2(-fx2 + k * 1040, s.fy - 50) + o * 0.4, c)
	for p in parts:
		if p.s != i: continue
		var f: float = clampf(minf(p.age, p.life - p.age), 0, 1) * a
		match p.k:
			"ember": ci.draw_rect(Rect2(p.pos.floor(), Vector2.ONE), Color(1.0, 0.75 - p.age * 0.06, 0.3, f))
			"leaf": ci.draw_rect(Rect2(p.pos.floor(), Vector2(2 if sin(p.age * 5 + p.ph) > 0 else 1, 1)), Color(p.c, f))
			"fly": ci.draw_rect(Rect2(p.pos.floor(), Vector2.ONE), Color(0.85, 1.0, 0.6, f * (0.5 + 0.5 * sin(p.age * 4 + p.ph))))
