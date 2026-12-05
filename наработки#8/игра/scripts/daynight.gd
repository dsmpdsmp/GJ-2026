extends Node2D
# Смена дня и ночи: игровые часы, расписание событий, свет на улице и в окнах, жители площади и ночные звуки.
# Узел лежит на слое поверх затемнения (слой следует за камерой), поэтому рисует свет окон и вечерний отсвет.
# Все времена событий собраны в TIMES: утро и вечер настраиваются только там.

const DAY_MIN := 4.0       # реальных минут на игровые сутки: пока тест - 2 минуты день (7-19) и 2 минуты ночь (19-7)
const ENABLED := false     # смена дня и ночи; пока выключена - всегда START_HOUR
const START_HOUR := 10.0   # новая игра начинается утром
const ROAD_H := 3.0        # сколько игровых часов едет повозка с площади до деревни
const TIMES := {
	"dawn": 5.0, "light": 7.0,             # начинает светать / совсем светло
	"dusk": 19.0, "dark": 21.0,            # начинается закат / совсем темно
	"lamps_on": 19.5, "lamps_off": 6.5,    # фонари у лавок: фонарщик выходит зажигать и гасить их (обход - LAMP_WORK)
	"win_on": 20.0, "win_bed": 23.0,       # свет в окнах зажигают / гасят перед сном
	"win_wake": 5.0, "win_off": 7.0,       # ранние пташки зажигают свет утром / гасят, когда светло
	"shops_open": 7.5, "shops_close": 19.0,# торговцы у прилавков
	"out": 7.0, "home": 20.5,              # взрослые выходят из домов / расходятся по домам
	"kids_out": 8.0, "kids_home": 19.5,    # мамы с детьми гуляют
	"wolves": 21.5, "wolves_end": 5.5,     # воют волки, сова
	"birds": 5.5, "birds_end": 19.5,       # поют птицы
	"bell_morning": 5.5, "bell_evening": 20.0,
}
const OUTDOOR := {"square": 0.84, "village": 0.86}   # уличные комнаты: затемнение глубокой ночью
const NIGHT_DARK := Color(0.02, 0.03, 0.1, 1)
const DAY_DARK := Color(0.035, 0.02, 0.07, 1)
# двери домов вокруг площади (точки картинки): сюда жители уходят вечером и отсюда выходят утром
const DOORS := [Vector2(640, 325), Vector2(745, 282), Vector2(905, 262), Vector2(1050, 340), Vector2(1190, 425), Vector2(1300, 475),
	Vector2(1450, 545), Vector2(1570, 610), Vector2(335, 470), Vector2(430, 420)]
# мамы с детьми (клетки площади)
const FAMILIES := [["woman", [[9.6, 7.0], [13.4, 5.6], [17.6, 6.0], [12.0, 9.6]]], ["woman2", [[11.0, 17.0], [15.6, 18.0], [18.0, 20.0]]], ["woman", [[23.0, 20.6], [26.4, 21.6], [27.6, 18.6]]]]

var main
var hour := START_HOUR
var prev := START_HOUR
var wins: Array = []        # окна площади: [x, y, w, h]
var wseed: Array = []       # у каждого окна свой характер: когда зажигают и когда ложатся
var civ: Array = []         # жители площади, которыми управляет расписание
var doors: Array = []
var birds: AudioStreamPlayer
var wolf_t := 8.0
# фонари площади: горит ли (lit), плавная яркость (lv) и вспышка при зажигании (fl)
var lit: Array = []
var lv: Array = []
var fl: Array = []
var sparks: Array = []       # искры от фитиля, когда фонарщик зажигает фонарь
var force_t := 0.0
var traveling := false     # отряд в пути на повозке: волки ближе, колокола площади не слышно
var cart: AudioStreamPlayer
var owl_t := 20.0

func _ready() -> void:
	var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; material = m
	var j = JSON.parse_string(FileAccess.get_file_as_string("res://assets/square_windows.json"))
	if j is Array: wins = j
	var r := RandomNumberGenerator.new(); r.seed = 2026
	for i in wins.size(): wseed.append([r.randf(), r.randf(), r.randf()])
	birds = _player("dn_birds", true); cart = _player("dn_cart", true)

func _player(n: String, loop: bool) -> AudioStreamPlayer:
	var a := AudioStreamPlayer.new(); a.bus = "Amb"; add_child(a)
	a.stream = load("res://assets/%s.wav" % n); a.volume_db = -80
	if loop: a.finished.connect(a.play); a.play()
	return a

# ---------------- часы
func within(a: float, b: float, h := -1.0) -> bool:   # час в промежутке [a, b), через полночь тоже
	if h < 0: h = hour
	a = fposmod(a, 24.0); b = fposmod(b, 24.0)
	return (h >= a and h < b) if a <= b else (h >= a or h < b)

func dark() -> float:   # 0 - день, 1 - ночь, между ними закат и рассвет
	var T := TIMES
	if within(T.light, T.dusk): return 0.0
	if within(T.dusk, T.dark): return smoothstep(T.dusk, T.dark, hour)
	if within(T.dawn, T.light): return 1.0 - smoothstep(T.dawn, T.light, hour)
	return 1.0

func twilight() -> float: var d := dark(); return 1.0 - absf(2.0 * d - 1.0) if d > 0 and d < 1 else 0.0

func clock() -> String: return "%02d:%02d" % [int(hour), int(fmod(hour, 1.0) * 60)]

func tick(dt: float) -> void:
	if not ENABLED: prev = hour; return
	prev = hour; hour = fposmod(hour + dt * 24.0 / (DAY_MIN * 60.0), 24.0)

func skip(h: float) -> void:   # отладка: прокрутить часы
	prev = hour; hour = fposmod(hour + h, 24.0)

func passed(at: float) -> bool:   # час at наступил на этом кадре
	return within(prev, hour, at) if prev != hour else false

# ---------------- свет
func outdoor() -> bool: return OUTDOOR.has(main.room)

func ambient(base: float) -> float:
	if outdoor(): return lerpf(base, OUTDOOR[main.room], dark())
	return base + 0.08 * dark()   # в домах ночью чуть темнее

func dark_color() -> Color: return DAY_DARK.lerp(NIGHT_DARK, dark()) if outdoor() else DAY_DARK

# ---------------- фонари: их зажигает и гасит фонарщик, обходя площадь
const LAMP_WORK := 1.5   # часов на обход; не успел - остальные фонари зажигают сами (другой фонарщик за кадром)
func lamp_target() -> int:   # 1 - все должны гореть, 0 - не гореть, -1 - идёт обход
	if within(TIMES.lamps_on, TIMES.lamps_on + LAMP_WORK) or within(TIMES.lamps_off, TIMES.lamps_off + LAMP_WORK): return -1
	return 1 if within(TIMES.lamps_on, TIMES.lamps_off) else 0

func lamps_evening() -> bool: return within(TIMES.lamps_on - 0.4, TIMES.lamps_on + LAMP_WORK)

func lamp_level(i: int) -> float:   # яркость с мерцанием огня; 0 - не горит
	if i >= lv.size(): return 0.0
	var t: float = main.tm
	return (lv[i] + 0.35 * fl[i]) * (1.0 + 0.06 * sin(t * 9.0 + i * 2.3) + 0.04 * sin(t * 23.0 + i * 5.1))

func lamp_head(i: int) -> Vector2:
	var f: Array = main.info.fires[i]
	return main.w2s(Vector2(f[0], f[1])) - Vector2(0, f[2] * 0.866)

func lamps_reset() -> void:   # при входе на площадь: фонари в том состоянии, в каком их оставил обход
	var n: int = main.info.fires.size(); lit.resize(n); lv.resize(n); fl.resize(n); sparks.clear()
	for i in n:
		var k := float(i) / maxf(1, n)
		lit[i] = within(TIMES.lamps_on + LAMP_WORK * 0.8 * k, TIMES.lamps_off + LAMP_WORK * 0.8 * k)
		lv[i] = 1.0 if lit[i] else 0.0; fl[i] = 0.0

func set_lamp(i: int, on: bool) -> void:
	if lit[i] == on: return
	lit[i] = on
	if on:
		fl[i] = 1.0
		var h := lamp_head(i)
		for k in 10: sparks.append({"p": h, "v": Vector2(randf_range(-28, 28), randf_range(-40, -6)), "t": randf_range(0.3, 0.7)})
	else:   # погасил колпачком: короткий дымок
		var h := lamp_head(i)
		for k in 4: sparks.append({"p": h, "v": Vector2(randf_range(-4, 4), randf_range(-14, -8)), "t": randf_range(0.6, 1.0), "smoke": true})

func lamps_todo(on: bool) -> bool:
	for v in lit:
		if v != on: return true
	return false

func _next_lamp(q: Vector2, on: bool) -> int:   # ближайший фонарь, который ещё надо зажечь или погасить
	var best := -1; var bd := INF
	for i in lit.size():
		if lit[i] == on: continue
		var f: Array = main.info.fires[i]; var dd := q.distance_to(Vector2(f[0], f[1]))
		if dd < bd: bd = dd; best = i
	return best

func lamps_update(dt: float) -> void:
	for i in lit.size():
		lv[i] = move_toward(lv[i], 1.0 if lit[i] else 0.0, dt * (2.0 if lit[i] else 1.2)); fl[i] = maxf(0, fl[i] - dt * 1.4)
	for q in sparks: q.p += q.v * dt; q.v.y += (8.0 if q.has("smoke") else 70.0) * dt; q.t -= dt
	sparks = sparks.filter(func(q): return q.t > 0)
	var tg := lamp_target()
	if tg < 0: return
	force_t -= dt
	if force_t > 0: return
	for i in lit.size():   # обход опоздал: оставшиеся фонари доходят по одному
		if lit[i] != (tg == 1): set_lamp(i, tg == 1); force_t = 0.3; return

func window_on(i: int) -> bool:
	var s: Array = wseed[i]
	if s[0] < 0.18: return false   # пустой или нежилой дом
	if s[0] > 0.94 and within(TIMES.win_on, TIMES.win_off): return true   # у кого-то свеча горит всю ночь
	if within(TIMES.win_on - 0.3 + s[1] * 1.3, TIMES.win_bed - 1.0 + s[2] * 2.5): return true   # вечер, кто-то засиживается допоздна
	return s[0] > 0.6 and within(TIMES.win_wake + s[1] * 1.2, TIMES.win_off - 0.4 + s[2] * 0.6)   # ранние пташки

func _draw() -> void:
	if main == null or main.state != "play": return
	var cam: Vector2 = main.cam.position; var vis := Rect2(cam - Vector2(260, 150), Vector2(520, 300))
	var tw := twilight()
	if outdoor() and tw > 0: draw_rect(vis, Color(1.0, 0.42, 0.16, 0.07 * tw))   # отсвет заката и рассвета
	if main.room != "square": return
	for i in lit.size():   # огонь в фонаре: ореол и яркая сердцевина
		var e := lamp_level(i)
		if e <= 0.01: continue
		var h := lamp_head(i)
		if not vis.has_point(h): continue
		draw_circle(h, 11.0, Color(1.0, 0.45, 0.12, 0.06 * e))
		draw_circle(h, 6.0, Color(1.0, 0.55, 0.18, 0.16 * e))
		draw_circle(h, 3.0, Color(1.0, 0.75, 0.35, 0.55 * e))
		draw_rect(Rect2(h - Vector2(1, 1), Vector2(2, 2)), Color(1.0, 0.95, 0.7, minf(1.0, 0.9 * e)))
	for q in sparks:
		var c := Color(0.5, 0.45, 0.42, 0.25 * q.t) if q.has("smoke") else Color(1.0, 0.7, 0.25, minf(1.0, q.t * 2.0))
		draw_rect(Rect2(q.p.floor(), Vector2(1, 1)), c)
	var a := clampf(dark() * 1.6, 0, 1)
	if a <= 0: return
	for i in wins.size():
		var w: Array = wins[i]
		if not vis.has_point(Vector2(w[0], w[1])) or not window_on(i): continue
		var r := Rect2(w[0], w[1], w[2], w[3])
		draw_rect(r.grow(3), Color(1.0, 0.5, 0.15, 0.07 * a))
		draw_rect(r.grow(1), Color(1.0, 0.55, 0.18, 0.12 * a))
		draw_rect(r, Color(1.0, 0.68, 0.28, 0.75 * a))

# ---------------- жители площади
func present(d: Dictionary) -> bool:
	var s: float = d.s; var T := TIMES
	match d.role:
		"adult": return within(T.out + s, T.home - 0.5 + s * 1.5)
		"seller": return within(T.shops_open - 0.3 + s * 0.5, T.shops_close + s * 0.6)
		"family": return within(T.kids_out + s, T.kids_home + s * 0.6)
		"late": return within(22.0 + s * 0.5, 23.5 + s * 0.3)   # засиделся в таверне и бредёт домой
		"lighter":   # фонарщик выходит к началу обхода и уходит домой, когда всё сделал
			var ev := lamps_evening()
			if not (ev or within(T.lamps_off - 0.4, T.lamps_off + LAMP_WORK)): return false
			return lamps_todo(ev)
	return true

func fill(walkers: Array, sellers: Array) -> void:   # площадь заполняется заново при входе в неё
	civ.clear(); doors = DOORS.map(func(q): return main.near_free(main.s2w(q)))
	var r := RandomNumberGenerator.new(); r.seed = 77
	for k in walkers: civ.append({"role": "adult", "k": k[0], "path": _path(k[1]), "s": r.randf()})
	for k in sellers: civ.append({"role": "seller", "k": k[0], "at": Vector2(k[1], k[2]) * main.T, "s": r.randf()})
	for k in FAMILIES:
		var mom := {"role": "family", "k": k[0], "path": _path(k[1]), "s": r.randf()}
		civ.append(mom); civ.append({"role": "child", "k": "boy", "mom": mom, "s": mom.s, "off": Vector2(r.randf_range(-14, -8), r.randf_range(6, 12))})
	civ.append({"role": "late", "k": "man", "path": _path([[6.0, 9.0], [10.0, 12.0], [13.0, 15.0]]), "s": r.randf()})
	lamps_reset()
	if lit.size() > 0: civ.append({"role": "lighter", "k": "clerk", "path": [Vector2(main.info.fires[0][0], main.info.fires[0][1])], "s": 0.0})
	for d in civ:
		d.u = null
		if _want(d): _spawn(d, false)

func _path(a: Array) -> Array: return a.map(func(v): return Vector2(v[0], v[1]) * main.T)

func _want(d: Dictionary) -> bool: return present(d.mom) if d.role == "child" else present(d)

func _home_of(q: Vector2) -> Vector2:
	var best: Vector2 = doors[0]
	for o in doors:
		if o.distance_to(q) < best.distance_to(q): best = o
	return best

func _spawn(d: Dictionary, from_door: bool) -> void:
	var at: Vector2
	match d.role:
		"seller": at = d.at
		"child": at = (d.mom.u.p + d.off) if d.mom.u != null else d.mom.path[0]
		_: at = d.path[randi() % d.path.size()]
	var start := _home_of(at) if from_door else at
	var sp := randf_range(26, 38)
	if d.role == "child": sp = 44.0
	elif d.role == "lighter": sp = 78.0   # фонарщик торопится: обойти площадь до темноты
	var u = main.add_unit(d.k, 0, start, {"hp": 50.0, "sleep": true, "spd": sp})
	u.face = Vector2(1, 1).normalized(); u.set_meta("dn", d); d.u = u; d.leave = false; d.home = start
	u.modulate.a = 0.0 if from_door else 1.0; d.fade = 1.0 if from_door else 0.0

func update(dt: float) -> void:   # раз в кадр: кто должен выйти, кто уйти домой
	if main.room != "square": return
	lamps_update(dt)
	for d in civ:
		if d.u != null and not is_instance_valid(d.u): d.u = null   # площадь покинули: жителей убрали вместе с остальными
		var want := _want(d)
		if want and d.u == null: _spawn(d, true)
		elif not want and d.u != null and not d.leave:
			d.leave = true; d.home = _home_of(d.u.p)
			if d.role == "family":   # ребёнок уходит вместе с мамой
				for c in civ:
					if c.role == "child" and c.mom == d and c.u != null: c.leave = true; c.home = d.home

func ai(u, dt: float) -> void:   # вместо обычного поведения NPC для жителей из расписания
	var d: Dictionary = u.get_meta("dn")
	if d.fade > 0: d.fade = maxf(0, d.fade - dt * 1.5); u.modulate.a = 1.0 - d.fade
	if d.leave:
		if u.p.distance_to(d.home) > 8: main.walk_to(u, d.home, dt); return
		u.modulate.a -= dt * 2.0   # зашёл в дом
		if u.modulate.a <= 0: d.u = null; main.kill_node(u)
		return
	match d.role:
		"seller":
			if u.p.distance_to(d.at) > 6: main.walk_to(u, d.at, dt)
			else: u.face = Vector2(1, 1).normalized()
		"lighter":   # идёт к ближайшему фонарю, тянется шестом и зажигает (утром гасит)
			var on := lamps_evening()
			if d.get("tgt", -1) < 0 or lit[d.tgt] == on: d.tgt = _next_lamp(u.p, on); d.work = 0.0
			if d.tgt < 0: return
			var f: Array = main.info.fires[d.tgt]; var lp := Vector2(f[0], f[1])
			if not d.has("at") or d.get("at_i", -1) != d.tgt: d.at = main.near_free(lp + (u.p - lp).normalized() * 14.0); d.at_i = d.tgt
			if u.p.distance_to(d.at) > 7: main.walk_to(u, d.at, dt); return
			u.face = (lp - u.p).normalized()
			if lamp_target() >= 0 or (on != within(TIMES.lamps_on, TIMES.lamps_on + LAMP_WORK)): return   # пришёл заранее: ждёт срока
			d.work += dt
			if d.work > 0.5 and u.attack_t <= 0 and d.work < 0.9: u.attack_t = 0.3   # взмах шестом
			if d.work > 1.1: set_lamp(d.tgt, on); d.tgt = -1
		"child":   # держится рядом с мамой
			if d.mom.u == null: return
			var q: Vector2 = d.mom.u.p + d.off
			if u.p.distance_to(q) > 10: main.walk_to(u, q, dt, 1.0 if u.p.distance_to(q) < 30 else 1.4)
			else: u.face = d.mom.u.face
		_:
			u.ti -= dt
			if u.ti > 0: return
			var q: Vector2 = main.near_free(d.path[u.pi % d.path.size()])
			if u.p.distance_to(q) < 9: u.pi = (u.pi + 1) % d.path.size(); u.ti = randf_range(1.0, 3.5)
			else: main.walk_to(u, q, dt)

# ---------------- звуки
func sounds(dt: float) -> void:
	var on: bool = main.state == "play" and not main.ui.paused and outdoor()
	var dk := dark() if on else 0.0
	var bird := 0.0
	if on and within(TIMES.birds, TIMES.birds_end): bird = (1.0 - dk) * (0.5 if main.room == "square" else 0.3)
	birds.volume_db = linear_to_db(maxf(0.0001, bird))
	cart.volume_db = linear_to_db(0.55 if traveling and on else 0.0001)
	if not on: return
	var far: bool = main.room == "square" and not traveling   # в деревне лес рядом, с площади волков еле слышно
	if within(TIMES.wolves, TIMES.wolves_end):
		wolf_t -= dt
		if wolf_t <= 0: wolf_t = randf_range(14, 32); _once("dn_wolf%d" % (1 + randi() % 2), -17.0 if far else -6.0)
		owl_t -= dt
		if owl_t <= 0: owl_t = randf_range(25, 55); _once("dn_owl", -16.0 if far else -10.0)
	if main.room == "square" and not traveling and (passed(TIMES.bell_morning) or passed(TIMES.bell_evening)): _once("dn_bell", -9.0)

func _once(n: String, db: float) -> void:   # свой проигрыватель на каждый звук: вой и сова не обрывают друг друга
	var a := AudioStreamPlayer.new(); a.bus = "Amb"; add_child(a); a.stream = load("res://assets/%s.wav" % n); a.volume_db = db
	a.pitch_scale = randf_range(0.95, 1.05); a.finished.connect(a.queue_free); a.play()
