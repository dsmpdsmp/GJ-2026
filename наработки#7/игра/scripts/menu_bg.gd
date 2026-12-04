extends Node2D
# Живой задник главного меню: три сцены от первого лица (осенний лес с культистом, горящая деревня, ночной город у реки).
# Слои 520x290 разрезаны по глубине и сдвигаются по-разному (камеру чуть покачивает), огонь идёт кадрами,
# по воде бежит рябь, сквозь листву пульсируют лучи, плывёт туман, летят листья, искры и светлячки.
# Сцены сменяются через затемнение. Картинки рисует исходники/menu_bg.py. Узел - ребёнок ui, рисуется под ним.

const SCENES := [
	{"n": "forest", "l": ["sky", "far", "FOG", "mid", "near", "rays", "glow"], "fog": Color(1.0, 0.95, 0.85, 0.45), "fy": 120.0, "p": "leaf"},
	{"n": "village", "l": ["sky", "far", "mid", "fire", "FOG", "glow", "near"], "fog": Color(0.45, 0.2, 0.25, 0.4), "fy": 150.0, "p": "ember"},
	{"n": "city", "l": ["sky", "far", "water", "FOG", "near", "glow"], "fog": Color(0.55, 0.65, 0.85, 0.22), "fy": 150.0, "p": "fly"},
]
# сдвиг слоя при покачивании камеры (чем ближе, тем сильнее)
const PAR := {"sky": 0.0, "far": 0.8, "water": 1.0, "fire": 1.6, "mid": 2.6, "rays": 1.5, "glow": 1.6, "near": 10.0, "FOG": 2.0}
const HOLD := 18.0
const FADE := 1.2

var cur := 0
var t := 0.0
var tt := 0.0
var layers: Array = []   # [узел, ключ слоя]
var fires: Array = []
var fire_t := 0.0
var fire_i := 0
var fx: FX
var fog: Fog
var black := 0.0

class Fog extends Node2D:
	var tex: Texture2D
	var col := Color.WHITE
	var y := 140.0
	var x := 0.0
	func _draw() -> void:
		for k in 3: draw_texture(tex, Vector2(-fposmod(x, 1040.0) + k * 1040 - 1040, y), col)
		for k in 3: draw_texture(tex, Vector2(-fposmod(x * 0.55 + 400, 1040.0) + k * 1040 - 1040, y - 46), Color(col, col.a * 0.6))

class FX extends Node2D:
	var parts: Array = []
	var kind := ""
	var black := 0.0
	func _draw() -> void:
		for p in parts:
			var f: float = clampf(minf(p.age, p.life - p.age), 0, 1)
			match kind:
				"ember": draw_rect(Rect2(p.pos.floor(), Vector2.ONE), Color(1.0, clampf(0.8 - p.age * 0.08, 0.3, 0.8), 0.3, f))
				"leaf": draw_rect(Rect2(p.pos.floor(), Vector2(2 if sin(p.age * 5 + p.ph) > 0 else 1, 1)), Color(p.c, f))
				"fly": draw_rect(Rect2(p.pos.floor(), Vector2.ONE), Color(0.9, 1.0, 0.6, f * (0.5 + 0.5 * sin(p.age * 4 + p.ph))))
		if black > 0: draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, black))

func _ready() -> void:
	show_behind_parent = true
	cur = randi() % SCENES.size()
	_build()

func _mat_add() -> CanvasItemMaterial:
	var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; return m

func _build() -> void:
	for c in get_children(): c.queue_free()
	layers.clear(); fires.clear()
	var s: Dictionary = SCENES[cur]
	for l in s.l:
		if l == "FOG":
			fog = Fog.new(); fog.tex = load("res://assets/mb_fog.png"); fog.col = s.fog; fog.y = s.fy; add_child(fog); layers.append([fog, "FOG"]); continue
		if l == "fire":
			for k in 3:
				var f := _spr("res://assets/mb_%s_fire%d.png" % [s.n, k]); f.visible = k == 0; fires.append(f); layers.append([f, "fire"])
			continue
		var sp := _spr("res://assets/mb_%s_%s.png" % [s.n, l])
		if l in ["glow", "rays"]: sp.material = _mat_add()
		if l == "water":
			var m := ShaderMaterial.new(); m.shader = load("res://shaders/menu_water.gdshader"); sp.material = m
		layers.append([sp, l])
	fx = FX.new(); fx.kind = s.p; add_child(fx)

func _spr(path: String) -> Sprite2D:
	var sp := Sprite2D.new(); sp.centered = false; sp.texture = load(path); sp.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; add_child(sp); return sp

func _process(dt: float) -> void:
	t += dt; tt += dt
	if t > HOLD: t = 0.0; cur = (cur + 1) % SCENES.size(); _build()
	black = clampf(1.0 - t / FADE, 0, 1) if t < FADE else clampf((t - HOLD + FADE) / FADE, 0, 1)
	var sw := Vector2(sin(tt * 0.13) + 0.3 * sin(tt * 0.31), (sin(tt * 0.09 + 1.0) + 0.3 * sin(tt * 0.23)) * 0.5) / 1.3
	for e in layers:
		var n: Node2D = e[0]; var k: float = PAR[e[1]]
		n.position = Vector2(-20, -10) - sw * k
		match e[1]:
			"glow": n.modulate.a = 0.85 + 0.15 * sin(tt * 11.0) * sin(tt * 6.7) if SCENES[cur].n != "city" else 0.9 + 0.1 * sin(tt * 1.7)
			"rays": n.modulate.a = 0.22 + 0.12 * sin(tt * 0.5) + 0.05 * sin(tt * 1.3)
	if fog:
		fog.x += dt * 7.0; fog.position.y = -sw.y * 2.0 - 10.0; fog.queue_redraw()
	fire_t += dt
	if fires.size() > 0 and fire_t > 0.11:
		fire_t = 0.0; fires[fire_i].visible = false; fire_i = (fire_i + 1 + randi() % 2) % fires.size(); fires[fire_i].visible = true
	_parts(dt, sw)
	fx.black = black; fx.queue_redraw()

func _parts(dt: float, sw: Vector2) -> void:
	var k: String = fx.kind
	var rate: float = {"ember": 14.0, "leaf": 6.0, "fly": 3.0}[k]
	if randf() < rate * dt:
		var p := {"age": 0.0, "ph": randf() * TAU}
		match k:
			"ember": p.pos = Vector2(randf_range(60, 440), randf_range(110, 170)); p.v = Vector2(randf_range(8, 26), randf_range(-36, -16)); p.life = randf_range(3, 6)
			"leaf": p.pos = Vector2(randf_range(-20, 470), -6); p.v = Vector2(randf_range(6, 20), randf_range(14, 28)); p.life = 14.0; p.c = [Color("a82a20"), Color("d04a2a"), Color("e8843a"), Color("f0b04a")].pick_random()
			"fly": p.pos = Vector2(randf_range(330, 470), randf_range(170, 250)); p.v = Vector2.ZERO; p.life = randf_range(4, 8)
		fx.parts.append(p)
	for p in fx.parts:
		p.age += dt; p.pos += p.v * dt
		match k:
			"ember": p.v.x += sin(p.age * 3 + p.ph) * 12 * dt; p.v.y -= 4 * dt
			"leaf": p.pos.x += sin(p.age * 2.2 + p.ph) * 20 * dt
			"fly": p.pos += Vector2(sin(p.age * 1.3 + p.ph), cos(p.age * 1.7 + p.ph)) * 8 * dt
	fx.parts = fx.parts.filter(func(p): return p.age < p.life)
