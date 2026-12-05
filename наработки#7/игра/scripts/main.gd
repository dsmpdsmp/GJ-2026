extends Node2D
## НАРАБОТКИ#6, глава 1 "Пропавший герцог".
## Движок, графика и управление из НАРАБОТОК#3, правила боя: 1к20 против класса брони, урон костями.
const Story = preload("res://scripts/story.gd")
const Unit = preload("res://scripts/unit.gd")
const UIS = preload("res://scripts/ui.gd")
const T := 45.2548
const PARTY := 4
const MAXL := 48
# hp - хиты, ac - класс брони, atk - бонус к попаданию, n к d + b - урон, cha - убеждение, dex - ловкость рук
# Баланс по баланс_игры.md: числа ниже - для 1-го уровня (у мобов - база архетипа), рост считает lv() и hp_of().
# hp - ОЗ, ac - КБ, atk - попадание P+M, n к d + b - урон (b = модификатор M), cd - перезарядка основной атаки, r - радиус
const C := {
	"fighter": {"hp": 34, "grow": 6, "ac": 17, "atk": 5, "n": 1, "d": 8, "b": 3, "cd": 0.45, "r": 26, "proj": "", "cha": 1, "dex": 1, "c": Color("e8735a")},
	"paladin": {"hp": 36, "grow": 6, "ac": 18, "atk": 5, "n": 1, "d": 10, "b": 3, "cd": 0.55, "r": 28, "proj": "", "cha": 4, "dex": 0, "c": Color("5a8fd8")},
	"barbarian": {"hp": 40, "grow": 7, "ac": 14, "atk": 5, "n": 1, "d": 12, "b": 3, "cd": 0.6, "r": 28, "proj": "", "cha": 0, "dex": 2, "c": Color("d98a3d")},
	"rogue": {"hp": 26, "grow": 5, "ac": 15, "atk": 5, "n": 1, "d": 6, "b": 3, "cd": 0.3, "r": 24, "proj": "", "cha": 3, "dex": 6, "c": Color("c8403a")},
	"mage": {"hp": 22, "grow": 4, "ac": 13, "atk": 5, "n": 1, "d": 10, "b": 3, "cd": 0.55, "r": 150, "proj": "bolt", "cha": 1, "dex": 2, "c": Color("a678d8")},
	"cleric": {"hp": 30, "grow": 5, "ac": 16, "atk": 5, "n": 1, "d": 6, "b": 3, "cd": 0.5, "r": 26, "proj": "", "cha": 3, "dex": 1, "c": Color("efc659")},
	"ranger": {"hp": 28, "grow": 5, "ac": 14, "atk": 5, "n": 1, "d": 8, "b": 3, "cd": 0.5, "r": 165, "proj": "arrow", "cha": 1, "dex": 5, "c": Color("7fae62")},
	"necro": {"hp": 24, "grow": 4, "ac": 13, "atk": 5, "n": 1, "d": 8, "b": 3, "cd": 0.55, "r": 145, "proj": "soul", "cha": 2, "dex": 1, "c": Color("45e06a")},
	"cultist": {"hp": 26, "grow": 5, "ac": 13, "atk": 5, "n": 1, "d": 8, "b": 3, "cd": 1.3, "r": 24, "proj": "", "lv": 0},   # солдат, уровень партии
	"cultmage": {"hp": 18, "grow": 3.5, "ac": 12, "atk": 5, "n": 1, "d": 10, "b": 3, "cd": 1.8, "r": 22, "proj": "", "lv": 0, "spell": {"atk": 5, "n": 1, "d": 10, "b": 3}},
	"cultpriest": {"hp": 52, "grow": 10, "ac": 15, "atk": 5, "n": 1, "d": 10, "b": 3, "cd": 1.2, "r": 24, "proj": "", "lv": 1, "spell": {"atk": 5, "n": 1, "d": 8, "b": 3}},   # элита
	"dwarf": {"hp": 99, "ac": 10, "atk": 5, "n": 1, "d": 4, "b": 2, "cd": 1.0, "r": 20, "proj": ""},
	"skeleton": {"hp": 13, "grow": 2.5, "ac": 12, "atk": 5, "n": 1, "d": 6, "b": 3, "cd": 1.0, "r": 22, "proj": ""},
	"vodyanoy": {"hp": 99, "ac": 12, "atk": 5, "n": 1, "d": 4, "b": 0, "cd": 1.5, "r": 20, "proj": ""},   # глава 2: водяной на болоте
	"wraith": {"hp": 50, "ac": 12, "atk": 4, "n": 1, "d": 6, "b": 0, "cd": 1.0, "r": 20, "proj": ""}}
# перезарядки усиленных атак [У1, У2], с
const SKCD := {"fighter": [6.0, 15.0], "paladin": [7.0, 20.0], "barbarian": [7.0, 20.0], "rogue": [6.0, 12.0], "mage": [7.0, 22.0], "cleric": [8.0, 45.0], "ranger": [6.0, 20.0], "necro": [9.0, 24.0]}
func prof_l(L: int) -> int: return 2 + (L - 1) / 4
func mod_l(L: int) -> int: return 3 if L <= 3 else (4 if L <= 7 else 5)
func dice_l(L: int) -> int: return 1 if L <= 4 else (2 if L <= 10 else (3 if L <= 16 else 4))
func lv(c: Dictionary, L: int) -> Dictionary:   # характеристики атаки на уровне L
	var o := c.duplicate(); o.atk = prof_l(L) + mod_l(L); o.n = int(c.n) * dice_l(L); o.b = mod_l(L); return o
func hp_of(k: String, L: int) -> float: return float(C[k].hp) + float(C[k].get("grow", 0)) * (L - 1)
func ac_of(k: String, L: int) -> int: return int(C[k].ac) + (L - 1) / 5
func roll(n: int, d: int, b: int) -> float: return float(dice(n, d, b))
func hl(u) -> int: return level if u.hero else u.lvl   # уровень бойца
func apply_level() -> void:   # ОЗ и КБ героев растут с уровнем партии
	for h in heroes:
		var m := hp_of(h.key, level); h.hp = minf(m, h.hp + maxf(0, m - h.maxhp)); h.maxhp = m; h.ac = ac_of(h.key, level)
const AMB := {"square": 0.05, "village": 0.26, "house": 0.5, "house_open": 0.4, "auction": 0.42, "forest": 0.3, "lair_gate": 0.34, "lair_dining": 0.36, "lair_armory": 0.3, "lair_hall": 0.3, "lair_lab": 0.32, "vent": 0.3, "altar": 0.28, "church": 0.36}
const NPCS := ["guard", "clerk", "scout", "boy", "woman", "woman2", "man", "man2", "merchant"]
const ORDER := ["fighter", "paladin", "barbarian", "rogue", "mage", "cleric", "ranger", "necro"]
const SLOTS := [Vector2(-18, -13), Vector2(-18, 13), Vector2(-36, 0), Vector2(-38, -24), Vector2(-38, 24)]
var R_ := {}
var unit_shader: Shader
var texs := {}
var room := ""
var info := {}
var surf: Image = null   # карта поверхностей (клетка 3 ед.): 0 камень, 1 земля, 2 паркет, 3 лужа; делает исходники/surfaces.py
# шаги ведущего героя: высота тона, громкость (дБ), интервал между шагами (с). Тяжёлые в латах ниже и громче, лёгкие выше и тише
const STEP := {"fighter": [0.80, 3.0, 0.32], "paladin": [0.76, 4.0, 0.34], "barbarian": [0.86, 2.5, 0.31], "cleric": [0.95, 0.0, 0.30],
	"ranger": [1.08, -3.0, 0.28], "mage": [1.04, -4.0, 0.30], "necro": [0.98, -5.0, 0.30], "rogue": [1.18, -8.0, 0.26]}
var step_t := 0.0
var step_i := 0
var walk: Image
var lightm: Image
var astar: AStarGrid2D
var bg: Sprite2D
var ground: Node2D
var ysort: Node2D
var fx: Node2D
var cam: Camera2D
var dark_mat: ShaderMaterial
var add_mat: ShaderMaterial
var ui
var heroes: Array = []
var units: Array = []
var lead := 0
var level := 1           # уровень партии, показан на кубике хотбара
var xp := 0              # опыт партии
var xp_cp := 0           # опыт на последнем сохранении: к нему откатывается проигранная схватка
const XP_KILL := {"cultist": 14, "cultmage": 12, "cultpriest": 60}
var guest = null
var bosses: Array = []
var state := "menu"
var phase := ""          # room, dark, ambush, dwarf, wave
var phase_t := 0.0
var flags := {}
var points: Array = []
var projs: Array = []
var parts: Array = []
var nums: Array = []
var rings: Array = []
var booms: Array = []
var meteors: Array = []
var blood: Array = []
var corpses: Array = []
var shake := 0.0
var tm := 0.0
var kills := 0
var spawnq: Array = []
var spawn_t := 0.0
var aim := Vector2(1, 0)
var lead_dir := Vector2(1, 0)
var snds := {}
var pl: Array = []
var pli := 0
var switching := false
var retry := Callable()
var cam_to = null
var restarting := false
var bot := false
var bot_t := 0.0
var bot_stuck := 0.0
var shot_i := 0
var shot_dir := ""
var bot_goal = null
var kb_aim := false
var kt := 0
var last_phase := ""
var gen := 0
var dwarf = null
var boy = null
var strikes := 0
var razor := true
var talk_cd := 0.0
var nos := 0
var grav = null
var lock := false        # к героям идёт NPC: управление отключено, камера на NPC
var groups := {}         # отряды культистов: цель, жрец
var wave_cb := Callable()   # что делать, когда схватка выиграна (глава 2)
var night := false
var vod = null
var vod_t := 0.0
var vent_i := 0
var end_kind := 1        # экран конца: 1 - глава 1, 2 - глава 2, 3 - секретная концовка
var from_town := false   # в лес из города: отряд встаёт на опушке
var astars := {}         # сетки путей по комнатам: огромный лес не пересчитывается при каждом входе
const CORPSE := Vector2(3.12, 4.1)   # труп культиста в доме дварфа

func tex(k: String) -> Texture2D:
	if not texs.has(k): texs[k] = load("res://assets/%s.png" % k)
	return texs[k]
func w2s(q: Vector2) -> Vector2: return Vector2(info.ox + (q.x - q.y) * 0.70711, info.oy + (q.x + q.y) * 0.35355)
func s2w(s: Vector2) -> Vector2:
	var a: float = (s.x - info.ox) / 0.70711; var b: float = (s.y - info.oy) / 0.35355
	return Vector2((a + b) / 2, (b - a) / 2)
func light_at(q: Vector2) -> Color:
	return lightm.get_pixel(clampi(int(q.x / 12), 0, lightm.get_width() - 1), clampi(int(q.y / 12), 0, lightm.get_height() - 1))
func free_at(q: Vector2) -> bool:
	var x := int(q.x / 3); var y := int(q.y / 3)
	return x >= 0 and y >= 0 and x < walk.get_width() and y < walk.get_height() and walk.get_pixel(x, y).r > 0.5
func snd(n: String, v := 0.0, pitch := 1.0) -> void:
	var a: AudioStreamPlayer = pl[pli]; pli = (pli + 1) % pl.size()
	a.stream = snds[n]; a.volume_db = v - 7; a.pitch_scale = pitch * randf_range(0.94, 1.06); a.play()
func later(t: float, f: Callable) -> void:
	var g := gen
	get_tree().create_timer(t).timeout.connect(func():
		if ui.paused and g == gen: later(0.1, f)
		elif g == gen and state == "play": f.call())

var dev_forest := false
var dev_at = null   # тест: клетка леса, куда поставить отряд после запуска
func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("bot="):
			bot = true; shot_dir = a.substr(4)
			if OS.get_environment("BOT_SLOW") == "":
				fast_n = int(OS.get_environment("BOT_FAST")) if OS.get_environment("BOT_FAST") != "" else 1000
				Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_physics_steps_per_frame = 1
		if a == "forest": dev_forest = true   # тест: запуск сразу в лесу главы 2 (godot --path . -- forest)
		if a == "wagons": dev_forest = true; dev_at = F_GRAVES + Vector2(0, 1.8)   # тест: лес, сразу у брошенных повозок (godot --path . -- wagons)
		if a == "skeleton": dev_forest = true; dev_at = F_SKEL + Vector2(0, 1.4)   # тест: лес, сразу у скелета на краю оврага
	R_ = JSON.parse_string(FileAccess.get_file_as_string("res://assets/rooms.json"))
	unit_shader = load("res://shaders/unit.gdshader")
	for n in ["hit", "swing", "bolt", "boom", "dice", "ok", "fail", "blip", "door", "amb", "step_concrete1", "step_concrete2", "step_concrete3", "step_concrete4", "step_grass", "step_parquet", "step_puddle", "horn"]: snds[n] = load("res://assets/%s.wav" % n)
	for i in 18:
		var a := AudioStreamPlayer.new(); add_child(a); pl.append(a)
	var amb := AudioStreamPlayer.new(); amb.stream = snds["amb"]; amb.volume_db = -8; add_child(amb); amb.finished.connect(amb.play); amb.play()
	bg = Sprite2D.new(); bg.centered = false; bg.vframes = 6; add_child(bg)
	bg_mat = ShaderMaterial.new(); bg_mat.shader = load("res://shaders/bg_xray.gdshader"); bg.material = bg_mat
	var rv = load("res://scripts/river.gd").new(); rv.main = self; add_child(rv)
	ground = Node2D.new(); add_child(ground); ground.draw.connect(_draw_ground)
	ysort = Node2D.new(); ysort.y_sort_enabled = true; add_child(ysort)
	fx = Node2D.new(); add_child(fx); fx.draw.connect(_draw_fx)
	cam = Camera2D.new(); add_child(cam); cam.make_current()
	var ll := CanvasLayer.new(); ll.layer = 1; add_child(ll)
	dark_mat = ShaderMaterial.new(); dark_mat.shader = load("res://shaders/light_dark.gdshader")
	add_mat = ShaderMaterial.new(); add_mat.shader = load("res://shaders/light_add.gdshader")
	for m in [dark_mat, add_mat]:
		var r := ColorRect.new(); r.size = Vector2(480, 270); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.material = m; ll.add_child(r)
	var cl := CanvasLayer.new(); cl.layer = 2; add_child(cl)
	ui = UIS.new(); ui.main = self; cl.add_child(ui)
	RenderingServer.set_default_clear_color(Color8(9, 6, 21))
	load_cfg(); load_achs(); load_room("square")

func load_room(n: String) -> void:
	room = n; info = R_[n]; bg.texture = null if info.has("chunk") else tex(n)
	for h in heroes: h.set_crawl(false); h.spd = HERO_SPD   # ползком и медленно - только в вентиляции (enter_vent ставит снова)
	walk = (load("res://assets/%s_walk.png" % n) as Texture2D).get_image(); lightm = (load("res://assets/%s_light.png" % n) as Texture2D).get_image()
	surf = null
	if ResourceLoader.exists("res://assets/%s_surf.png" % n):
		surf = (load("res://assets/%s_surf.png" % n) as Texture2D).get_image()
		if surf.is_compressed(): surf.decompress()
	if walk.is_compressed(): walk.decompress()
	if lightm.is_compressed(): lightm.decompress()
	bg.hframes = 1; bg.vframes = int(info.get("frames", 6))   # огромный лес - один кадр, анимирован только водопад (заплатка room_anim)
	if room_anim: room_anim.queue_free(); room_anim = null
	if camp_fire: camp_fire.queue_free(); camp_fire = null
	if seal_spr: seal_spr.queue_free(); seal_spr = null   # печать живёт только в лесу (forest -> seal_build)
	if rite_beast: rite_beast.queue_free(); rite_beast = null
	if info.has("anim"):
		var a: Array = info.anim; room_anim = Sprite2D.new(); room_anim.texture = tex(n + "_anim"); room_anim.centered = false; room_anim.vframes = int(a[4]); room_anim.position = Vector2(a[0], a[1]); bg.add_child(room_anim)
	chunk_build()
	if not info.has("chunk"):
		bg_mat.set_shader_parameter("depth_tex", tex(n + "_depth")); bg_mat.set_shader_parameter("room_size", Vector2(info.w, info.h)); bg_mat.set_shader_parameter("d_range", float(info.get("drange", 2400.0)))
		bg_mat.set_shader_parameter("has_floor", info.get("floor", false))
		if info.get("floor", false): bg_mat.set_shader_parameter("floor_tex", tex(n + "_floor"))
	if astars.has(n): astar = astars[n]
	else:
		astar = AStarGrid2D.new(); astar.region = Rect2i(0, 0, walk.get_width(), walk.get_height()); astar.cell_size = Vector2(3, 3); astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; astar.update()
		var im: Image = walk.duplicate(); im.convert(Image.FORMAT_L8); var data := im.get_data(); var ww := im.get_width()
		for i in data.size():
			if data[i] < 128: astar.set_point_solid(Vector2i(i % ww, i / ww))
		astars[n] = astar
	for u in units: _room_mat(u)
	ped_patches(); room_overlays()
var patches: Array = []
var overlays: Array = []
func _ovl_xray(dt: float) -> void:   # предмет-наложение просвечивает, когда за ним герой
	for t in overlays:
		if not t.get_parent() == ysort: continue
		var hid := false
		if state == "play" and heroes.size() > 0:
			for h in heroes:
				var q: Vector2 = h.position + Vector2(0, -14)
				if h.position.y < t.position.y and Rect2(t.position + t.offset, t.texture.get_size()).has_point(q) and (t.get_meta("img") as Image).get_pixelv(Vector2i(q - t.position - t.offset)).a > 0.5: hid = true
		t.modulate.a = move_toward(t.modulate.a, 0.45 if hid else 1.0, dt * 3)
func room_overlays() -> void:   # предметы поверх готового фона (rooms.json overlays, исходники/tree_overlay.py): тень под героями, сам предмет в ysort, ствол непроходим
	for o in overlays: o.queue_free()
	overlays.clear()
	for d in info.get("overlays", []):
		var at := Vector2(d.at[0], d.at[1]); var off := Vector2(d.off[0], d.off[1])
		var sh := Sprite2D.new(); sh.texture = tex(d.shadow); sh.centered = false; sh.position = (w2s(at) + off).round(); bg.add_child(sh); overlays.append(sh)
		var t := Sprite2D.new(); t.texture = tex(d.tex); t.centered = false; t.position = w2s(at).round(); t.offset = off.round(); ysort.add_child(t); overlays.append(t)
		var im: Image = t.texture.get_image(); if im.is_compressed(): im.decompress()
		t.set_meta("img", im)
		var r := int(float(d.block) / 3); var c := Vector2i(at / 3)
		for y in range(-r, r + 1):
			for x in range(-r, r + 1):
				var q := c + Vector2i(x, y)
				if x * x + y * y <= r * r and q.x >= 0 and q.y >= 0 and q.x < walk.get_width() and q.y < walk.get_height(): walk.set_pixel(q.x, q.y, Color.BLACK); astar.set_point_solid(q)
var room_anim: Sprite2D = null
var camp_fire: Sprite2D = null   # костёр стоянки: только в секретной концовке
func ped_patches() -> void:   # купленный с постамента товар исчезает: поверх фона кладётся заплатка с пустым постаментом
	for p in patches: p.queue_free()
	patches.clear()
	if room != "auction": return
	for i in info.get("patches", []).size():
		if not sold(i): continue
		var p := Sprite2D.new(); p.texture = tex("auction_ped%d" % i); p.centered = false; p.vframes = 6
		var o: Array = info.patches[i]; p.position = Vector2(o[0], o[1]); p.frame = bg.frame; bg.add_child(p); patches.append(p)
func _room_mat(u) -> void:
	u.set_meta("ck", Vector2i(-1, -1)); u.mat.set_shader_parameter("d_range", float(info.get("drange", 2400.0)))
	if info.has("chunk"): u.mat.set_shader_parameter("depth_tex", null); u.mat.set_shader_parameter("origin", Vector2(-1e6, -1e6)); return   # глубину даст квадрат под ногами (unit_chunk)
	u.mat.set_shader_parameter("depth_tex", tex(room + "_depth")); u.mat.set_shader_parameter("room_size", Vector2(info.w, info.h)); u.mat.set_shader_parameter("origin", Vector2.ZERO)
func near_free(q: Vector2) -> Vector2:
	if free_at(q): return q
	for r in range(3, 150, 3):
		for k in 16:
			var z := q + Vector2.from_angle(k * TAU / 16) * r
			if free_at(z): return z
	return q
func add_unit(k: String, team: int, pos: Vector2, o := {}) -> Node2D:
	var u = Unit.new(); u.ac = C.get(k, C.skeleton).ac; ysort.add_child(u); u.setup(self, k, team, near_free(pos), o); units.append(u); _room_mat(u); return u
func kill_node(u) -> void: units.erase(u); u.queue_free()
func clear_field() -> void:
	gen += 1; ui.cancel()
	for u in units.duplicate():
		if not u.hero: kill_node(u)
	guest = null; dwarf = null; boy = null; grav = null; vod = null; night = false; wave_cb = Callable(); guide = []; bosses = []; projs.clear(); parts.clear(); rings.clear(); booms.clear(); meteors.clear(); blood.clear(); corpses.clear(); coinfx.clear(); spawnq.clear(); rite_units.clear(); rite_awake = false; rite_lit = false; points = []; cam_to = null; kills = 0; restarting = false; lock = false; groups.clear()
	for h in heroes: h.set_crawl(false); h.spd = HERO_SPD; h.down = false; h.wait = false; h.hp = h.maxhp; h.path = []; h.rage = 0.0; h.stun = 0.0; h.dash = 0.0; h.kb = Vector2.ZERO
func place(at: Vector2, d: Vector2) -> void:
	lead_dir = d.normalized()
	for i in heroes.size():
		var h = heroes[i]; h.p = near_free(at * T + (Vector2.ZERO if i == lead else slot(i))); h.face = d
	cam.position = w2s(heroes[lead].p)
func slot(i: int) -> Vector2:
	var k := i if i < lead else i - 1
	if room == "vent": return Vector2(-VENT_GAP * (k + 1), 0)   # в узком коробе гуськом
	return SLOTS[clampi(k, 0, 4)].rotated(lead_dir.angle())
func set_phase(p: String) -> void: phase = p; phase_t = 0.0

# ================================================================ сюжет
func start_titles() -> void: state = "titles"; ui.titles(Story.TITLES, func(): start_game(ui.sel))
func make_heroes(ids: Array) -> void:
	state = "play"; flags = {}; level = 1; xp = 0; xp_cp = 0; ui.die.set_value(1); ui.xp_shown = 0.0; party_ids = ids.duplicate()
	for k in ids: heroes.append(add_unit(k, 0, Vector2(9, 9) * T, {"hp": hp_of(k, 1), "hero": true, "spd": HERO_SPD, "mem": 1}))
func start_game(ids: Array) -> void:
	make_heroes(ids); retry = enter_board; enter_board(); ui.fade = 1.0
func say(l: Array, cb := Callable()) -> void: ui.say(l, cb)
func go(f: Callable) -> void:
	if switching: return
	switching = true; snd("door")
	ui.fade_out(func(): switching = false; retry = f; xp = xp_cp; level = lvl_of(xp); clear_field(); f.call(); ui.fade = 1.0; save_game())
var party_ids: Array = []
# ---------------- сохранение и настройки
func save_game(extra := {}) -> void:
	if phase != "wave": xp_cp = xp   # посреди схватки опыт за убитых ещё не закреплён
	var f := FileAccess.open("user://save.json", FileAccess.WRITE)
	if f: f.store_string(JSON.stringify({"party": party_ids, "cp": String(retry.get_method()), "flags": flags, "level": level, "xp": xp_cp, "mem": heroes.map(func(h): return h.mem)}.merged(extra)))
func save_manual() -> String:   # из паузы: вне схватки запоминает и место, и раны
	if phase in ["room", "dark"] and not switching:
		save_game({"room": room, "lead": lead, "pos": heroes.map(func(h): return [h.p.x, h.p.y]), "hp": heroes.map(func(h): return h.hp)}); return "Игра сохранена"
	save_game(); return "Игра сохранена. Схватка начнётся заново"
# ---------------- достижения
var achs := {}
var fell := false
func load_achs() -> void:
	if FileAccess.file_exists("user://ach.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("user://ach.json"))
		if d is Dictionary: achs = d
func achieve(id: String) -> void:
	if achs.has(id): return
	achs[id] = true; print("ACH ", id)
	for a in Story.ACHS + Story.ACHS2 + Story.ACHS3:
		if a[0] == id: ui.pops.append(a)
	if bot: return
	var f := FileAccess.open("user://ach.json", FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(achs))
func read_save() -> Dictionary:
	if not FileAccess.file_exists("user://save.json"): return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string("user://save.json"))
	if d is Dictionary and d.get("party", []).size() == PARTY and has_method(str(d.get("cp", ""))) and d.party.all(func(k): return ORDER.has(k)): return d
	return {}
func continue_game() -> void:
	var d := read_save()
	if d.is_empty(): return
	make_heroes(d.party); flags = d.flags
	xp = int(d.get("xp", need(clampi(int(d.get("level", 1)), 1, 20)))); xp_cp = xp; level = lvl_of(xp); ui.die.set_value(level); ui.xp_shown = float(xp); apply_level()
	for h in heroes: h.hp = h.maxhp
	for i in heroes.size(): heroes[i].mem = int(d.mem[i])
	retry = Callable(self, d.cp); retry.call(); ui.fade = 1.0
	if d.has("pos") and d.get("room", "") == room and d.pos.size() == heroes.size():
		for i in heroes.size():
			heroes[i].p = near_free(Vector2(d.pos[i][0], d.pos[i][1])); heroes[i].hp = clampf(d.hp[i], 1, heroes[i].maxhp)
		lead = clampi(int(d.lead), 0, heroes.size() - 1); cam.position = w2s(heroes[lead].p)
		if not ui.cb.is_valid(): ui.talking = false   # вступление сцены уже видели
var cfg := {"vol": 8, "full": false}
func load_cfg() -> void:
	if FileAccess.file_exists("user://cfg.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("user://cfg.json"))
		if d is Dictionary: cfg.merge(d, true)
	apply_cfg(false)
func apply_cfg(store := true) -> void:
	AudioServer.set_bus_mute(0, cfg.vol <= 0); AudioServer.set_bus_volume_db(0, linear_to_db(maxf(cfg.vol, 0.5) / 8.0))
	if not bot and (store or cfg.full): DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if cfg.full else DisplayServer.WINDOW_MODE_WINDOWED)
	if store:
		var f := FileAccess.open("user://cfg.json", FileAccess.WRITE)
		if f: f.store_string(JSON.stringify(cfg))
# ---------------- площадь: доска, рынок, кратер (одна локация)
const CR := Vector2(20, 13)          # центр кратера
const BOARD_P := Vector2(7.35, 11.35)  # место перед доской
const WALKERS := [["woman", [[9.6, 6.2], [13.4, 4.6], [17.6, 5.2]]], ["man", [[14.8, 5.0], [20.6, 5.6], [23.4, 6.4]]], ["woman2", [[6.0, 5.4], [5.2, 8.8], [5.0, 13.8]]], ["man2", [[15.2, 8.6], [10.4, 9.4], [12.6, 12.0]]],
	["woman2", [[12.0, 17.6], [16.6, 18.6], [18.6, 21.0]]], ["man", [[4.2, 17.6], [8.6, 18.4], [11.2, 17.0]]], ["woman", [[22.8, 21.6], [26.4, 22.6], [28.4, 20.4]]], ["man2", [[27.6, 8.6], [24.4, 8.0], [23.6, 5.4]]], ["merchant", [[6.6, 20.8], [10.4, 19.0], [10.8, 21.0]]],
	["clerk", [[9.4, 14.8], [13.6, 14.6], [14.6, 16.4]]], ["scout", [[19.4, 18.8], [24.0, 19.0], [26.4, 14.4]]], ["scout", [[19.4, 3.4], [19.4, 8.0], [21.8, 8.0]]]]
const SELLERS := [["man2", 8.35, 3.85], ["woman2", 12.55, 3.85], ["woman", 15.15, 3.85], ["merchant", 17.55, 3.85], ["man2", 23.35, 4.05], ["man", 4.05, 7.55], ["woman", 4.05, 13.95], ["merchant", 4.05, 16.15], ["merchant", 5.45, 3.85], ["woman2", 17.65, 6.75], ["man", 9.65, 6.95], ["merchant", 13.05, 10.35]]
func fill_square() -> void:
	load_room("square"); set_phase("room"); flags.erase("guard")
	for i in 11:
		var a := 0.35 + i * TAU / 11; var g = npc("guard", CR + Vector2.from_angle(a) * 4.75, [])
		g.face = Vector2.from_angle(a)
	for q in [["scout", 0.75, 7.0], ["clerk", 2.1, 6.8], ["scout", 3.3, 6.6], ["clerk", 4.6, 6.2]]:
		var d := Vector2.from_angle(q[1]); npc(q[0], CR + d * 5.3, [CR + d * 5.3, CR + d * q[2]], randf_range(30, 44))
	for k in WALKERS:
		var path: Array = k[1].map(func(v): return Vector2(v[0], v[1])); npc(k[0], path[randi() % path.size()], path, randf_range(26, 40))
	for k in SELLERS: npc(k[0], Vector2(k[1], k[2]), []).face = Vector2(1, 1).normalized()
	for y in [16.7, 18.5]: npc("guard", Vector2(29.2, y), []).face = Vector2(-1, 0)   # мост закрыт
func enter_board() -> void:
	lead = 0; lead_dir = Vector2(-0.7, -0.7); fill_square()
	var at := [Vector2(12.0, 14.6), Vector2(6.2, 12.6), Vector2(9.0, 10.6), Vector2(7.6, 13.2)]
	for i in heroes.size(): heroes[i].p = near_free(at[i] * T); heroes[i].face = (Vector2(6.6, 10.6) * T - heroes[i].p).normalized(); heroes[i].wait = i > 0
	cam.position = w2s(heroes[0].p)
	ui.objective = "Подойдите к доске заданий"
	points = [{"p": BOARD_P * T, "t": "Читать объявления", "f": func(): say(Story.MEET + ads() + Story.ADS_END, took)}]
	say(Story.START)
func ads() -> Array: return range(Story.ADS.size()).map(func(i): return ["ad%d" % i, Story.ADS[i][1]])
func took() -> void:
	achieve("quest"); gain(20)
	for h in heroes: h.wait = false
	say(Story.TAKE, func(): to_crater(); retry = enter_square; save_game())
func to_crater() -> void:
	ui.objective = "Подойдите к оцеплению у кратера"
	points = [{"p": (CR + Vector2.from_angle(PI + 0.35 - 4 * TAU / 11 + 3 * TAU / 11) * 5.2) * T, "t": "\"Что происходит?\"", "f": func(): say(Story.SQUARE_IN, ask_guard), "keep": true},
		{"p": BOARD_P * T, "t": "Читать объявления", "f": func(): say(ads()), "keep": true}]
# ---------------- аукцион Хитрована (из наработок#5): угловой красный дом в левом углу площади, вход по E
const GATES := [Vector2(2.1, 8.6), Vector2(2.1, 17.0), Vector2(9.4, 2.1), Vector2(19.4, 2.1)]   # кованые ворота в переулки площади (town.py)
const AUCTION_DOOR := Vector2(2.8, 21.9)   # перед крыльцом здания аукциона
const SHOP := [
	{"id": "chips", "n": "Чухарики со вкусом густой анархии", "d": "Хрустят так громко, что соседи вступают в профсоюз.", "p": 75},
	{"id": "turtle", "n": "Черепэшке «Къш»", "d": "Маленькая, гордая, в бандане. На «кыш» не реагирует принципиально.", "p": 75},
	{"id": "brd", "n": "Брдыщ и шлепшлеп", "d": "Дубина «брдыщ» и тапки «шлепшлеп». Комплект, по отдельности не продаётся.", "p": 75},
	{"id": "elixir", "n": "Элексир возрождения", "d": "Если вся партия падёт, разом поднимет всех на ноги. Сработает один раз.", "p": 75},
	{"id": "bless", "n": "Благословение светлоликого", "d": "Тёплое, светится и греет душу. Инструкция к применению не прилагается.", "p": 75},
	{"id": "staff", "n": "Посох папы Румынского", "d": "Подлинный. Почти. Сам папа Румынский им грозил, но так ни разу и не ударил.", "p": 75},
	{"id": "herring", "n": "Селедка правосудия", "d": "Бьёт по морде несправедливости. Пахнет соответственно.", "p": 75},
	{"id": "bracket", "n": "Гибкий кронштейн", "d": "Держит что угодно. А если не держит, то гнётся.", "p": 75},
	{"id": "cheese", "n": "Сирни кубэг", "d": "Ровный кубик сыра с дырками. Твёрдый, пахучий, на вес золота.", "p": 75},
	{"id": "kukich", "n": "Кукич", "d": "Обгрызенное яблоко. Кто грыз - не говорят. Зато дёшево.", "p": 25},
	{"id": "p_regen", "n": "Зелье регенерации", "d": "30 сек. лечит: сперва по капле, к концу потоком. Около 2/3 здоровья. Карман Z/C.", "p": 40, "use": true},
	{"id": "p_swift", "n": "Зелье стремительности", "d": "Бойцам: 30 сек. рывок, ЛКМ и ПКМ перезаряжаются в 1,7 раза быстрее.", "p": 45, "use": true},
	{"id": "p_mana", "n": "Зелье маны", "d": "Магам: 30 сек. рывок, ЛКМ и ПКМ перезаряжаются в 1,7 раза быстрее.", "p": 45, "use": true}]
const MAGIC := ["mage", "cleric", "necro"]   # кому зелье маны, остальным - стремительности
const POT_COL := {"p_regen": Color("e0484a"), "p_swift": Color("f0c040"), "p_mana": Color("4a8ae8")}
const HAGGLE_XP := 10   # опыт за удачный торг
const COINS0 := 200   # монеты на старте
const TEST_COINS := 0   # ТЕСТ: разово добавляется при входе в аукцион (в наработках#5 было 10000)
const COIN_KILL := {"cultist": 12, "cultmage": 10, "cultpriest": 60, "skeleton": 3, "wraith": 15, "mimic": 30, "boss": 80}   # 5 x уровень x вес архетипа
const TRADER_MOD := 5
const MARKUP_STEP := 0.05
const PRICE_CAP := 3.0
var trader = null
func coins() -> int: return int(flags.get("coins", COINS0))
func price(i: int) -> int: return int(flags.get("price", {}).get(SHOP[i].id, SHOP[i].p))
func sold(i: int) -> bool: return not SHOP[i].get("use", false) and flags.get("inv", []).has(SHOP[i].id)
# ---------------- карманы Z и C: у каждого героя по два, туда кладутся купленные зелья
func pockets(h) -> Array: return (flags.get("slots", {}).get(h.key, ["", ""]) as Array).duplicate()
func set_pockets(h, a: Array) -> void:
	var d: Dictionary = flags.get("slots", {}); d[h.key] = a; flags.slots = d
func free_pocket() -> Array:   # [герой, номер кармана]: сперва ведущий, потом остальные; [] - всё занято
	for h in [heroes[lead]] + heroes:
		var a := pockets(h)
		for k in 2:
			if a[k] == "": return [h, k]
	return []
func use_pocket(k: int) -> void:
	var h = heroes[lead]; var a := pockets(h); var id: String = a[k]
	if id == "" or h.down: snd("fail", -8); return
	if id == "p_swift" and h.key in MAGIC: ui.toast("ЭТО ДЛЯ БОЙЦОВ. МАГУ - ЗЕЛЬЕ МАНЫ"); snd("fail", -6); return
	if id == "p_mana" and not h.key in MAGIC: ui.toast("ЭТО ДЛЯ МАГОВ. БОЙЦУ - СТРЕМИТЕЛЬНОСТЬ"); snd("fail", -6); return
	if id == "p_regen": h.regen_t = 30.0
	else: h.swift_t = 30.0
	a[k] = ""; set_pockets(h, a); snd("ok", -4, 1.3); burst(h.p, POT_COL[id], 16); ui.toast(SHOP.filter(func(q): return q.id == id)[0].n.to_upper())
func prof() -> int: return 2 + (level - 1) / 4   # бонус мастерства P
func haggle_mod() -> int: return prof() + int(C[heroes[lead].key].get("cha", 0))
func all_points() -> Array:   # вход в аукцион доступен на площади на любом этапе
	if room == "square" and phase == "room" and state == "play":
		var g := GATES.map(func(q): return {"p": near_free(q * T), "t": "Ворота", "f": func(): say(Story.GATE)})
		return points + [{"p": AUCTION_DOOR * T, "t": "Войти в аукцион", "f": func(): to_auction(), "exit": true}] + g
	return points
func to_auction() -> void:
	flags.au_back = String(retry.get_method()) if retry.is_valid() else "enter_board"; go(enter_auction)
func enter_auction() -> void:
	load_room("auction"); set_phase("room"); lead_dir = Vector2(1, -0.35).normalized()
	for i in heroes.size():
		var h = heroes[i]; h.p = near_free(Vector2(1.3, 5.6) * T + (Vector2.ZERO if i == lead else slot(i))); h.face = lead_dir
	cam.position = w2s(heroes[lead].p)
	trader = npc("clerk", Vector2(4.0, 1.05), []); trader.p = Vector2(4.0, 1.05) * T; trader.face = Vector2(0.2, 1).normalized()
	ui.objective = "Аукцион Хитрована"
	points = [{"p": Vector2(4.0, 2.45) * T, "t": "Торговаться с Хитрованом", "f": func(): open_shop(0), "keep": true},
		{"p": Vector2(0.55, 5.6) * T, "t": "Выйти на площадь", "f": func(): go(back_square), "exit": true}]
	if flags.has("ch2") and flags.has("solo"):   # глава 2: особые лоты Хитрована
		points.insert(1, {"p": pt(2.4, 3.4), "t": "Особый лот: книга о рунах", "f": book_lot, "keep": true})
		points.insert(1, {"p": pt(5.6, 3.4), "t": "Особый лот: дешифровщик", "f": decoder_lot, "keep": true})
	if TEST_COINS > 0 and not flags.has("test_coins"): flags.test_coins = true; flags.coins = coins() + TEST_COINS
	if not flags.has("met_trader"): flags.met_trader = true; say(Story.TRADER_HI)
func back_square() -> void:   # выход из аукциона: этап площади восстанавливается, герои у двери углового дома
	var m: String = str(flags.get("au_back", "enter_board"))
	if m == "enter_board" or not has_method(m):
		retry = enter_board; lead = 0; fill_square()
		if flags.get("took", false): to_crater()
		else:
			ui.objective = "Подойдите к доске заданий"
			points = [{"p": BOARD_P * T, "t": "Читать объявления", "f": func(): say(Story.MEET + ads() + Story.ADS_END, took)}]
	else: retry = Callable(self, m); retry.call(); ui.cancel()
	place(AUCTION_DOOR + Vector2(0.6, -0.3), Vector2(1, -0.2))
func open_shop(i: int) -> void:
	if trader and is_instance_valid(trader): trader.face = (heroes[lead].p - trader.p).normalized()
	ui.shop_open(i, Story.TRADER_ASK.pick_random())
# торг = встречная проверка: 1к20 + P + убеждение (cha) ведущего героя против 1к20 + 5 у Хитрована (подробно - экономика.md)
func shop_try(i: int) -> void:
	var it: Dictionary = SHOP[i]; var pr := price(i)
	if sold(i): ui.smsg = "Это уже ваше. Второго такого нет."; snd("fail", -6); return
	if coins() < pr: ui.smsg = "Монет маловато: нужно %d, а у вас %d." % [pr, coins()]; snd("fail", -6); return
	if it.get("use", false) and free_pocket().is_empty(): ui.smsg = "Некуда сложить: у всех заняты карманы Z и C."; snd("fail", -6); return
	var k: String = heroes[lead].key; var pen := -2 if flags.get("confuse", false) else 0; flags.erase("confuse")
	var ma: int = haggle_mod() + pen; var a := 0; var b := 0
	while true:
		a = randi_range(1, 20); b = randi_range(1, 20)
		if a == 20 or a == 1 or b == 20 or b == 1 or a + ma != b + TRADER_MOD: break
	var win: bool
	if a == 20: win = true
	elif a == 1: win = false
	elif b == 1: win = true
	elif b == 20: win = false
	else: win = a + ma > b + TRADER_MOD
	var gap: int = maxi(1, (b + TRADER_MOD) - (a + ma)); var base: int = it.p
	var up: int = maxi(0, mini(maxi(1, ceili(base * MARKUP_STEP * gap)), int(base * PRICE_CAP) - pr))
	var t2a := "УСПЕХ" if win else "НЕУДАЧА"
	if a == 20: t2a = "ВДОХНОВЕНИЕ!"
	elif a == 1: t2a = "СМЯТЕНИЕ"
	ui.roll("Торг: " + it.n, -1, [{"k": k, "d": a, "m": ma, "ok": win, "t1": "%d %s %d = %d" % [a, "+" if ma >= 0 else "-", absi(ma), a + ma], "t2": t2a},
		{"k": "trader", "n": "Хитрован", "c": Color("efc659"), "d": b, "m": TRADER_MOD, "ok": not win,
		"t1": "%d + %d = %d" % [b, TRADER_MOD, b + TRADER_MOD], "t2": (("ПО БАЗЕ" if a == 20 else "ПРОДАЛ") if win else ("+%d к цене" % up if up > 0 else "ПОТОЛОК ЦЕНЫ"))}],
		func(): shop_done(i, win, up, a))
func shop_done(i: int, win: bool, up: int, nat: int) -> void:
	var it: Dictionary = SHOP[i]; var p: Dictionary = flags.get("price", {})
	if win:
		var pay := int(it.p) if nat == 20 else price(i)
		flags.coins = coins() - pay; p.erase(it.id); flags.price = p
		if it.get("use", false):
			var fp := free_pocket(); var a := pockets(fp[0]); a[fp[1]] = it.id; set_pockets(fp[0], a)
		else: var inv: Array = flags.get("inv", []); inv.append(it.id); flags.inv = inv; ped_patches()
		gain(HAGGLE_XP)
		ui.smsg = ("Ох, глаза у вас какие... Ладно, по базовой цене." if nat == 20 else Story.TRADER_WIN.pick_random()); ui.toast("Куплено: %s за %d" % [it.n, pay]); snd("ok")
	else:
		p[it.id] = price(i) + up; flags.price = p
		if nat == 1: flags.confuse = true
		ui.smsg = Story.TRADER_LOSE.pick_random() % price(i) + (" Вы что-то растерялись." if nat == 1 else "")
	save_game()
func loot(e) -> void:   # монеты за врага
	var c: int = COIN_KILL.get(e.key, 0)
	if c <= 0: return
	flags.coins = coins() + c   # монеты зачислены сразу, а на земле - их вид: подлетают к ведущему герою
	var n := clampi(c / 4, 3, 10)
	for i in n: coinfx.append({"p": e.p, "v": Vector2.from_angle(randf() * TAU) * randf_range(18, 50), "z": 6.0, "vz": randf_range(70, 125), "t": randf_range(0, 0.1), "last": i == n - 1, "c": c})
var coinfx: Array = []
func _coins(dt: float) -> void:
	if heroes.is_empty(): return
	var h = heroes[lead]
	for q in coinfx.duplicate():
		q.t += dt
		if q.t < 0.8:
			if free_at(q.p + q.v * dt): q.p += q.v * dt
			q.v *= pow(0.2, dt); q.vz -= 340 * dt; q.z += q.vz * dt
			if q.z < 0: q.z = 0.0; q.vz = -q.vz * 0.45
		else:
			q.p = q.p.move_toward(h.p, dt * (120 + (q.t - 0.8) * 500)); q.z = lerpf(q.z, 12.0, minf(1, dt * 8))
			if q.p.distance_to(h.p) < 5:
				coinfx.erase(q); snd("blip", -14, 1.7 + randf() * 0.3)
				if q.last: nums.append({"p": w2s(h.p) + Vector2(0, -44), "t": 0.9, "s": "+%d мон." % q.c, "c": Color("ffd75a")})
func npc(k: String, at: Vector2, path: Array, spd := 34.0) -> Node2D:
	var u = add_unit(k, 0, at * T, {"hp": 50.0, "sleep": true, "spd": spd}); u.patrol = path; u.face = Vector2.from_angle(randf() * TAU); return u
func enter_square() -> void:   # продолжение после взятия задания
	fill_square(); place(Vector2(9.4, 12.4), Vector2(1, 0.2)); to_crater()
func ask_guard() -> void:
	say(Story.CORDON + Story.GUARD, func(): gain(20); guard_told(); retry = enter_told; save_game())
func enter_told() -> void:   # продолжение после разговора со стражником
	fill_square(); place(Vector2(13.0, 15.6), Vector2(1, -0.3)); guard_told()
func guard_told() -> void:
	flags.guard = true; ui.objective = "Осмотритесь на площади"; points.clear()
	later(3.0, func():
		boy = npc("boy", (heroes[lead].p / T + Vector2(-2.5, 4.0)).clamp(Vector2(4, 4), Vector2(28, 22)), [], 78.0); boy.chase = func(): boy.chase = Callable(); say(Story.BOY, deal))
func deal() -> void:
	ui.choose(Story.BOY_Q, Story.BOY_OPT, func(i):
		if i == 0: say(Story.BOY_YES, func(): achieve("promise"); gain(30); set_out(); retry = enter_out; save_game()); return
		if not flags.has("boy_no"): flags.boy_no = true; say(Story.BOY_NO, deal); return
		achieve("alone")
		say(Story.BOY_WAIT, func():
			ui.objective = "Без мальчика следов нет. Поговорите с ним"
			points = [{"p": boy.p, "u": boy, "t": "Поговорить с мальчиком", "f": func(): say(Story.BOY_AGAIN, deal), "keep": true}]))
func enter_out() -> void:   # продолжение после разговора с мальчиком
	fill_square(); place(Vector2(15.0, 19.0), Vector2(1, 0)); flags.guard = true; set_out()
func set_out() -> void:
	ui.objective = "Садитесь в повозку у моста"
	points = [{"p": Vector2(26.2, 18.2) * T, "t": "Ехать к базе культистов", "f": func(): say(Story.ROAD, func(): go(enter_village)), "exit": true}]
# ---------------- сожжённая деревня
func vil(x: float, y: float) -> Vector2: return Vector2(x, y)
func enter_village() -> void:
	load_room("village"); set_phase("room")
	if flags.has("dwarf"):
		place(vil(5.2, 6.4), Vector2(1, 0.3)); ui.objective = "Осмотрите второй дом или колодец"
		points = [{"p": vil(12, 3.45) * T, "t": "Открыть дверь", "f": ambush, "keep": true}, {"p": vil(11.5, 9.8) * T, "t": "Заглянуть в колодец", "f": ambush, "keep": true}]
		say(Story.VILLAGE_2)
	else:
		place(vil(18.4, 9.4), Vector2(-1, 0)); ui.objective = "Осмотрите уцелевший дом"
		points = [{"p": vil(4.4, 6) * T, "t": "Войти в дом", "f": func(): go(enter_house), "exit": true}]
		say(Story.VILLAGE_IN)
func enter_house() -> void:
	load_room("house_open"); set_phase("dark"); place(Vector2(1.5, 4), Vector2(1, 0)); ui.objective = "Пройдите дальше"
	strikes = 0; razor = true; talk_cd = 0.0
	points = [{"p": Vector2(5.8, 4.9) * T, "t": "Рассмотреть", "f": func(): pass}]
	say(Story.DARK)
func slam() -> void:
	points = []; load_room("house"); snd("door", 4); snd("boom", 0); shake = 8; ui.objective = ""; set_phase("ambush")
	dwarf = add_unit("dwarf", 1, Vector2(7.6, 5.6) * T, {"hp": 99.0, "spd": 74.0, "ghost": true}); dwarf.modulate.a = 0.82; dwarf.ti = 0.6
	say(Story.SLAM)
func dwarf_ai(u, dt: float) -> void:
	u.ti -= dt
	var e = heroes[lead]
	if phase == "ambush" and strikes >= 6:
		set_phase("stumble"); u.stun = 99.0; burst(u.p, Color("93d8e4"), 24); snd("hit", 2, 0.6); cam_to = w2s(u.p)
		say(Story.STUMBLE, func():
			cam_to = null; u.stun = 0.0; u.ti = 1.4; set_phase("dwarf"); ui.objective = "Остановите карлика. Подойдите к нему"
			points = [{"p": u.p, "u": u, "t": "Остановить карлика", "f": calm, "keep": true}])
		return
	if u.ti > 0:
		if u.ti < 0.45: u.tele = 0.1
		if u.p.distance_to(e.p) > (70 if phase == "ambush" else 30): walk_to(u, e.p, dt)
		return
	u.ti = 1.15 if phase == "ambush" else 2.6; strikes += 1
	var dir: Vector2 = (e.p - u.p).normalized(); u.face = dir; u.dash = 0.32; u.dashv = dir * 340; u.play_attack(); snd("swing", 2, 1.4)
	var hit := []
	for k in 4:
		later(0.08 * k, func():
			if not is_instance_valid(u) or u.sleep: return
			for h in heroes:
				if not h.down and not hit.has(h) and h.p.distance_to(u.p) < 18: hit.append(h); slash(h.p, dir); strike(C.dwarf, h, dir * 70))
func calm() -> void:
	if talk_cd > 0: return
	var k: String = heroes[lead].key; var sg := func(v): return "+ %d" % v
	var dc := 20 if razor else 15; var o := [Story.DWARF_OPT[0] % [sg.call(C[k].cha), dc]]; var act := ["talk"]
	if razor: o.append(Story.DWARF_OPT[1] % [sg.call(C[k].dex), 13]); act.append("razor")
	o.append(Story.DWARF_OPT[2]); act.append("no")
	ui.choose("Бросает %s" % Story.NAMES[k], o, func(i):
		talk_cd = 1.2
		if act[i] == "talk":
			check("УБЕЖДЕНИЕ", dc, C[k].cha, func(ok):
				if ok: dwarf_calm()
				else: say(Story.DWARF_FAIL, rampage))
		elif act[i] == "razor":
			check("ЛОВКОСТЬ РУК", 13, C[k].dex, func(ok):
				if ok: achieve("razor"); razor = false; swap_dwarf(); say(Story.DWARF_RAZOR)
				else: say(Story.DWARF_FAIL2, rampage)))
func swap_dwarf() -> void: dwarf.spr.texture = tex("dwarf2"); snd("swing", 2, 1.8); burst(dwarf.p, Color("d3dee0"), 14)
func rampage() -> void:   # неудача: карлик продолжает буянить, хиты уменьшаются
	talk_cd = 1.6; shake = 6; snd("boom", 0, 1.3); aoe_fx(dwarf.p, 80, Color("93d8e4")); dwarf.ti = 1.6
	for h in heroes:
		if not h.down and h.p.distance_to(dwarf.p) < 110: hurt(h, randi_range(1, 6), (h.p - dwarf.p).normalized() * 120)
func dwarf_calm() -> void:
	achieve("words")
	set_phase("room"); points = []; dwarf.sleep = true; dwarf.dash = 0.0; dwarf.tele = 0.0; swap_dwarf(); dwarf.face = (heroes[lead].p - dwarf.p).normalized(); cam_to = w2s(dwarf.p)
	say(Story.DWARF_OK, func():
		cam_to = null; flags.dwarf = true; gain(60); revive_all(); load_room("house_open"); snd("door"); house_calm(); retry = enter_calm; save_game())
func enter_calm() -> void:   # продолжение после карлика
	load_room("house_open"); set_phase("room"); place(Vector2(3.5, 4.4), Vector2(1, 0)); house_calm()
func house_calm() -> void:
	ui.objective = "Выйдите из дома"
	for h in heroes: h.mem = 2; heal(h, h.maxhp)
	points = [{"p": near_free(Vector2(3.65, 4.45) * T), "t": "Осмотреть тело", "f": func(): say(Story.BODY)}, {"p": Vector2(0.6, 4) * T, "t": "Выйти", "f": func(): go(enter_village), "exit": true}]
# ---------------- засада и Гравано
func ambush() -> void:
	points = []; ui.objective = ""; kills = 0; fell = false
	squad(3, 0.6)
	shake = 5; snd("boom", 0, 0.7)
	say(Story.AMBUSH, func(): set_phase("wave"); ui.objective = "Отбейтесь от культистов"; spawnq = [2]; spawn_t = 2.0)
func spawn(k: String, a := randf() * TAU, g := -1, r := 145.0) -> Node2D:
	var q: Vector2 = heroes[lead].p + Vector2.from_angle(a) * randf_range(r - 20, r + 20)
	var L: int = level + int(C[k].get("lv", 1))   # культист на уровне партии, жрец на уровень выше
	var u = add_unit(k, 1, q.clamp(Vector2(40, 40), Vector2(info.wx - 40, info.wy - 40)), {"hp": hp_of(k, L), "lvl": L, "spd": 62.0 if k == "cultist" else 56.0, "grp": g, "st": "circle", "react": randf_range(0.4, 0.9)}); u.ac = ac_of(k, L); u.face = (heroes[lead].p - u.p).normalized(); u.cd = randf_range(0.8, 2.0); burst(u.p, Color("6a625c"), 16)
	return u
func squad(n: int, a := randf() * TAU) -> void:   # отряд: жрец позади и n культистов веером перед ним
	var g := groups.size() + 1; var pr = spawn("cultpriest", a, g, 185.0); groups[g] = {"pr": pr, "focus": null, "t": 0.0}; bosses.append(pr)
	for i in n: var c = spawn("cultist", a + (i - (n - 1) * 0.5) * 0.45, g, 130.0); c.slot_a = (i - (n - 1) * 0.5) * 0.9
func battle_done() -> void:
	if wave_cb.is_valid():   # глава 2: у схватки свой итог
		var f := wave_cb; wave_cb = Callable(); set_phase("room"); points = []; ui.objective = ""; f.call(); return
	achieve("ambush")
	if not fell: achieve("standing")
	gain(30); retry = enter_after; after_battle(); save_game()
	if bot: print("BOT battle party=%.2f" % party())
func enter_after() -> void:   # продолжение после засады
	load_room("village"); place(vil(13.5, 10.5), Vector2(1, 0.3)); after_battle()
func after_battle() -> void:
	set_phase("room"); revive_all(); ui.objective = ""; nos = 0
	for h in heroes: heal(h, h.maxhp * 0.5)
	grav = add_unit("gravsit", 0, vil(18.15, 12.75) * T, {"hp": 60.0, "sleep": true, "spd": 30.0}); grav.face = Vector2(0, 1); cam_to = w2s(grav.p)
	say(Story.AFTER, func():
		cam_to = null
		later(2.5, func():
			var q: Vector2 = grav.p; kill_node(grav); grav = npc("gravano", q / T, [], 34.0); grav.p = near_free(q)
			cam_to = w2s(grav.p); grav.chase = func(): grav.chase = Callable(); cam_to = null; say(Story.GRAVANO, join)))
func join() -> void:
	ui.choose(Story.GRAV_Q, Story.GRAV_OPT, func(i):
		if i == 1: nos += 1; if_no(); say(Story.GRAV_NO[(nos - 1) % 3], join); return
		say(Story.GRAV_YES, func():
			achieve("gravano"); gain(40); joined(); retry = enter_joined; save_game()))
func if_no() -> void:
	if nos >= 3: achieve("thrice")
func enter_joined() -> void:   # продолжение с Гравано в партии
	load_room("village"); set_phase("room"); place(vil(15.0, 11.5), Vector2(-1, 0)); grav = npc("gravano", vil(16.2, 12.0), [], 34.0); grav.p = near_free(grav.p); joined()
func joined() -> void:
	guest = grav; guest.sleep = false; guest.spd = 92.0; ui.objective = "Следуйте за Гравано Данте"; ui.toast("ГРАВАНО ДАНТЕ В ПАРТИИ")
	points = [{"p": vil(1.4, 9.3) * T, "t": "Идти к базе культа", "f": func(): finish(), "exit": true}]
func finish() -> void:
	if switching: return
	retry = enter_c2; save_game()   # следующее "продолжить" начнёт вторую главу
	switching = true; set_phase("end"); achieve("chapter"); end_kind = 1
	ui.fade_out(func(): switching = false; state = "end"; ui.titles(Story.END, func(): ui.end_t = 0.01))
func need(l: int) -> int: return 25 * (l - 1) * (l + 2)   # опыт для уровня l: 2 - 100, 3 - 250, 4 - 450, 5 - 700
func lvl_of(v: int) -> int:
	var l := 1
	while l < 20 and v >= need(l + 1): l += 1
	return l
func gain(n: int) -> void:   # опыт: кубик и полоска хотбара догонят сами
	if n <= 0: return
	var was := level; xp += n; level = lvl_of(xp); ui.xp_gain(n)
	if level != was: apply_level()
func revive_all() -> void:
	for h in heroes:
		if h.down: h.down = false; h.hp = h.maxhp * 0.5
func check(title: String, dc: int, mod: int, cb: Callable) -> void:   # проверка: 1к20 + бонус, "грязная" двадцатка считается
	var d := randi_range(1, 20)
	if bot and OS.get_environment("BOT_LUCK") != "": d = clampi(maxi(d, dc - mod), 1, 20)   # тест: бот проходит проверки
	var ok: bool = d + mod >= dc or d == 20
	if d == 20: achieve("nat20")
	ui.roll(title, dc, [{"k": heroes[lead].key, "d": d, "m": mod, "ok": ok}], func(): cb.call(ok))

# ================================================================ глава 2 "Логово Чёрного Рога"
# ОГРОМНЫЙ лес у гор (124 x 104 клетки, исходники/forest_big.py): у опушки ельник, дальше лиственный лес культистов: тропы к хижине с печатью, болоту с водяным, оврагу со скелетом,
# самому высокому дереву с совой, стоянке, руинам и могилам; с опушки можно вернуться на главную площадь города.
# Бой с Бафометом - глава 3: вторая глава кончается у порога его зала.
const F_START := Vector2(96.4, 92.2)    # опушка: сюда приезжают из города, отсюда начинается глава 2
const F_TOWN := Vector2(112.0, 93.4)    # повозка на дороге у опушки: обратно в город
const F_HUT := Vector2(54.0, 4.2)       # хижина-маяк; печать на скале прямо за ней
const F_CAMP := Vector2(82.0, 54.5)     # стоянка у костра
const F_SWAMP := Vector2(18.0, 58.0)    # болото, водяной в середине
const F_OWL := Vector2(29.3, 18.3)      # под самым высоким деревом
const F_SKEL := Vector2(75.7, 33.7)     # у скелета на краю оврага
const F_RUINS := Vector2(41.0, 41.0)
const F_NOTE4 := Vector2(39.45, 38.85)   # угол руин между стенами: камень с запиской 4 (исходники/forest_big.py). Точка невидимая
const F_GRAVES := Vector2(54.6, 69.2)    # брошенные повозки (исходники/wagons_site.py, центр 53 x 69): у целой повозки с запиской
const F_CHURCH := Vector2(107.0, 17.9)  # заброшенная церквушка (исходники/church.py) в правом белом круге эскиза: у двери в торце, вход с юго-запада
const F_WEST := Vector2(13.0, 82.7)     # поляна расправы (исходники/west_site.py): пень с запиской 3 ровно в центре
const F_ROAD := [Vector2(100.7, 91.3), Vector2(105.8, 92.8), Vector2(111.1, 91.4), Vector2(111.8, 88.0), Vector2(107.3, 83.8), Vector2(103.8, 80.0), Vector2(102.9, 74.7), Vector2(108.1, 76.7), Vector2(112.8, 74.1), Vector2(113.1, 67.8), Vector2(112.0, 63.0), Vector2(111.0, 57.1), Vector2(109.5, 51.2), Vector2(113.0, 47.2), Vector2(113.4, 42.0), Vector2(111.4, 37.1), Vector2(109.2, 32.1), Vector2(104.9, 29.0), Vector2(100.3, 26.5), Vector2(96.0, 23.4), Vector2(91.4, 19.7), Vector2(85.8, 19.6), Vector2(82.2, 15.9), Vector2(77.7, 12.8), Vector2(75.1, 8.1), Vector2(70.7, 10.6), Vector2(66.1, 14.5), Vector2(61.0, 15.5), Vector2(55.7, 14.5), Vector2(52.0, 10.7), Vector2(52.6, 7.9), Vector2(54.1, 7.9)]   # дорога Данте к хижине: по тропам эскиза (исходники/trails.py, route)
const TOWN_IN := Vector2(25.0, 17.4)    # площадь: где встаёт отряд, вернувшись из леса
const TOWN_OUT := Vector2(26.2, 18.2)   # площадь: повозка обратно в лес
const DECODER_COST := 60               # дешифровщик: особый лот в аукционе Хитрована
func pt(x: float, y: float) -> Vector2: return near_free(Vector2(x, y) * T)
func caster() -> String:   # маг или некромант в отряде
	for k in ["mage", "necro"]:
		for h in heroes:
			if h.key == k: return k
	return ""
func has_key(k: String) -> bool: return heroes.any(func(h): return h.key == k)
func start_ch2() -> void:   # с экрана конца первой главы
	state = "titles"; clear_field(); end_kind = 1
	ui.titles(Story.TITLES2, func(): state = "play"; retry = enter_c2; enter_c2(); ui.fade = 1.0; save_game())
func forest(at: Vector2, d: Vector2) -> void:
	flags.ch2 = true; load_room("forest"); set_phase("room"); place(at, d); seal_build()
# ---------------- печать на скале за хижиной: спрайт assets/seal.png (исходники/seal_sprite.py), в фон не запечена.
# Поначалу её не видно. С Данте она вспыхивает, когда он её открывает. Без Данте (отказ) у скалы большая зона проверки реальности:
# все в отряде, кто связан с магией (MAGIC) или несёт магический артефакт, бросают 1к20; печать проявляется, если хоть у кого-то 16+.
const SEAL_AT := Vector2(54.0, 0.0)     # центр печати на скале (клетки); на высоте SEAL_Z
const SEAL_Z := 84.0
const SEAL_ZONE := Vector2(54.0, 1.4)   # центр зоны проверки у подножия печати (клетки)
const SEAL_R := 1.4                     # радиус зоны, клеток: ровно под печатью (её ширина ~2.6 клетки), до задней стены хижины (y 3.45) не достаёт
const REAL_DC := 16
const MAGIC_ART := [["decoder", "дешифровщик рун"], ["book", "книга о рунах"], ["staff", "посох папы Румынского"], ["bless", "благословение светлоликого"]]
var seal_spr: Sprite2D = null
var seal_a := 0.0          # яркость печати сейчас: тянется к seal_goal()
var seal_lock := false     # окно проверки уже было: снова - только когда отряд выйдет из зоны и зайдёт опять
func seal_seen() -> bool: return flags.has("seal_seen") or flags.has("seal")
func seal_goal() -> float: return 0.0 if not seal_seen() else (0.55 if flags.has("seal") else 1.0)   # открыта - погасла наполовину
func seal_build() -> void:
	if seal_spr: seal_spr.queue_free(); seal_spr = null
	seal_spr = Sprite2D.new(); seal_spr.texture = tex("seal"); seal_spr.position = (w2s(SEAL_AT * T) + Vector2(0, -SEAL_Z * 0.866)).round(); bg.add_child(seal_spr)
	seal_a = seal_goal(); seal_lock = false; seal_tick(0.0)
	if seal_ring.is_empty(): seal_ring_build()
# контур зоны: точки круга, которые видно на земле. Скрыты те, что под скалой (непроходимо) и за крышей хижины:
# там глубина фона (квадраты forest_d) ближе к камере, чем сама земля
const SEAL_RN := 64
var seal_ring: Array = []   # [экранная точка или null] на SEAL_RN + 1 точек
func seal_ring_build() -> void:
	var imgs := {}; var dr := float(info.get("drange", 7000.0)); var sz := int(info.chunk[0])
	for k in SEAL_RN + 1:
		var q: Vector2 = SEAL_ZONE * T + Vector2.from_angle(k * TAU / SEAL_RN) * SEAL_R * T; var s := w2s(q); var vis := free_at(q)
		if vis:
			var ck := Vector2i(int(s.x) / sz, int(s.y) / sz)
			if not imgs.has(ck):
				var im: Image = (load(chunk_path(ck, "d")) as Texture2D).get_image()
				if im.is_compressed(): im.decompress()
				imgs[ck] = im
			var c: Color = imgs[ck].get_pixel(int(s.x) - ck.x * sz, int(s.y) - ck.y * sz)
			var dep := (c.r8 * 256 + c.g8) / 65535.0 * dr - 400.0   # глубина фона: больше - ближе к камере
			vis = dep - (q.x + q.y) * 0.612372 < 6.0                # земля в этой точке: (x + y) * cos30 * sqrt(1/2)
		seal_ring.append(s if vis else null)
func seal_tick(dt: float) -> void:
	if not seal_spr: return
	seal_a = move_toward(seal_a, seal_goal(), dt * 0.8)
	seal_spr.visible = seal_a > 0.01; seal_spr.modulate = Color(1.0 + 0.12 * sin(tm * 3.0), 1, 1, seal_a)
	if room != "forest" or not flags.has("solo") or seal_seen() or heroes.is_empty(): seal_lock = false; return
	var d: float = heroes[lead].p.distance_to(SEAL_ZONE * T) / T
	if d > SEAL_R + 0.3: seal_lock = false; return   # вышли из зоны (с запасом, чтобы окно не мигало на краю)
	if d > SEAL_R or seal_lock or busy() or fighting() or phase != "room": return
	seal_lock = true
	ui.choose(Story.REAL_Q, Story.REAL_OPT, func(i):
		if i == 0: reality_check())
func magic_arts() -> Array:   # магические вещи отряда (названия)
	var inv: Array = flags.get("inv", []); var r := []
	for a in MAGIC_ART:
		if flags.has(a[0]) or inv.has(a[0]): r.append(a[1])
	return r
func real_rollers() -> Array:   # кто бросает: все, кто связан с магией, и носитель артефактов (ведущий, если он не маг)
	var who := heroes.filter(func(h): return not h.down and h.key in MAGIC)
	if magic_arts().size() > 0:
		var b = heroes[lead]
		if b.down or b in who:
			b = null
			for h in heroes:
				if not h.down and not (h in who): b = h; break
		if b != null: who.append(b)
	return who.slice(0, 4)
func reality_check() -> void:
	var who := real_rollers()
	if who.is_empty(): say(Story.REAL_NONE); return
	var rs := []; var any := false
	for h in who:
		var d := randi_range(1, 20)
		if bot and OS.get_environment("BOT_LUCK") != "": d = maxi(d, REAL_DC)
		if d == 20: achieve("nat20")
		var ok: bool = d >= REAL_DC; any = any or ok
		var r := {"k": h.key, "d": d, "m": 0, "ok": ok}
		if not (h.key in MAGIC): r.n = "%s (артефакт)" % Story.NAMES.get(h.key, "")
		rs.append(r)
	ui.roll("ПРОВЕРКА РЕАЛЬНОСТИ", REAL_DC, rs, func():
		if any: seal_reveal()
		else: say(Story.REAL_FAIL))
func seal_reveal() -> void:
	flags.seal_seen = true; seal_a = 0.0
	snd("bolt", -4, 0.6); ui.flash = 0.5; shake = 3; var c := Vector2(SEAL_AT.x, 0.6) * T
	for k in 2: ring(c, 40 + k * 30, Color("ff6a2a"), 0.6 + k * 0.2)
	burst(c, Color("ff7a3a"), 24)
	gain(20); solo_points(); say(Story.REAL_OK, func(): ui.objective = "Печать на скале за хижиной: снимите её"; save_game())
func town_exit() -> Dictionary: return {"p": pt(F_TOWN.x, F_TOWN.y), "t": "Вернуться в город", "f": to_town, "exit": true}
func to_town() -> void:
	ui.choose(Story.TOWN_Q, Story.TOWN_OPT, func(i):
		if i != 0: return
		if flags.has("dante") and not flags.has("seal"): say(Story.DANTE_WAIT, func(): go(enter_town))
		else: go(enter_town))
func enter_back() -> void:   # из города обратно в лес: отряд приезжает на опушку
	from_town = true
	if flags.has("seal"): enter_sealed()
	elif flags.has("dante"): enter_dante(); say(Story.DANTE_BACK)
	else: enter_solo()
	from_town = false
func near_hut() -> bool: return not from_town and flags.has("hut")   # "продолжить" после хижины: сразу у неё, без долгой дороги
func enter_c2() -> void:
	forest(F_START, Vector2(-1, -1)); ui.objective = ""
	grav = npc("gravano", F_START + Vector2(-1.4, -1.2), [], 34.0); grav.p = near_free(grav.p); grav.face = Vector2(1, 1).normalized(); cam_to = w2s(grav.p)
	later(0.6, func(): cam_to = null; say(Story.C2_START, dante_price))
func dante_price() -> void:
	ui.choose(Story.DANTE_Q, Story.DANTE_OPT, func(i):
		if i == 0:
			achieve("quarter"); flags.dante = true; ui.toast("ДАНТЕ: 2 500 ИЗ 10 000", 3.0)
			say(Story.DANTE_YES, func(): gain(20); retry = enter_dante; dante_go(); save_game())
		else:
			achieve("solo"); flags.solo = true
			say(Story.DANTE_NO, func():
				grav.patrol = [F_ROAD[0], F_ROAD[1]]; grav.spd = 70.0; var g = grav
				later(6.0, func():
					if is_instance_valid(g): kill_node(g))
				gain(10); say(Story.SOLO, func(): retry = enter_solo; solo(); save_game())))
# ---------------- с Данте: он ведёт по дороге через весь лес
var guide: Array = []   # точки пути проводника (клетки)
func enter_dante() -> void:
	var at: Vector2 = F_HUT + Vector2(0, 3.4) if near_hut() else F_START
	forest(at, Vector2(-1, -1)); grav = npc("gravano", at + Vector2(-1.4, -1.2), [], 34.0); grav.p = near_free(grav.p); dante_go()
func dante_go() -> void:
	guest = grav; guest.sleep = false; guest.spd = 92.0; ui.objective = "Следуйте за Гравано Данте"
	guide = F_ROAD.duplicate()
	if flags.has("hut"): guide = []
	points = [{"p": pt(F_HUT.x, F_HUT.y + 2.3), "t": "Подойти к хижине", "f": at_hut}, town_exit()]
	if flags.has("hut"): at_hut_done()
func at_hut() -> void:
	flags.hut = true; say(Story.HUT, func(): gain(20); at_hut_done(); save_game())
func at_hut_done() -> void:
	points = [{"p": pt(F_HUT.x, 1.5), "t": "Идти за Данте к скале", "f": at_cliff}, town_exit()]
	if grav and grav.p.distance_to(heroes[lead].p) > 300: grav.p = near_free(heroes[lead].p + Vector2(30, 20))
func at_cliff() -> void:
	points = []; var l: Array = Story.CLIFF.duplicate(); var k := caster()
	if k != "":
		l += [[k, Story.CLIFF_MAGE], ["gravano", "..."]]
		if has_key("mage") and has_key("necro"): l += [["necro", "Да."]]
	if guest: guest.face = Vector2(0, -1)
	say(l + Story.CLIFF_REST, func():
		seal_fx()
		say(Story.SEAL_DANTE, func():
			var g = grav; guest = null; g.sleep = true; g.spd = 120.0; g.patrol = [F_HUT + Vector2(3, 3), F_HUT + Vector2(3, 9)]
			later(3.5, func():
				if is_instance_valid(g): kill_node(g))
			gain(30); retry = enter_sealed; sealed(); save_game()))
func seal_fx() -> void:
	flags.seal_seen = true; seal_a = 1.0; seal_tick(0.0)   # печать вспыхивает во всю силу и потом гаснет до половины
	shake = 7; snd("boom", 0, 0.6); snd("bolt", -2, 0.5); ui.flash = 0.9; var c := Vector2(F_HUT.x, 0.6) * T
	for k in 3: ring(c, 50 + k * 30, Color("ff4a3a"), 0.5 + k * 0.15)
	burst(c, Color("ff5a3a"), 40)
func enter_sealed() -> void: forest(F_START if from_town else F_HUT + Vector2(0, 3.0), Vector2(0, -1)); sealed()
func sealed() -> void:
	ui.objective = "Войдите в логово: скала за хижиной"; flags.seal = true
	points = [{"p": pt(F_HUT.x, 1.1), "t": "Войти в логово", "f": func(): go(enter_gate), "exit": true}, town_exit()] + side_points()
# ---------------- без Данте: весь лес открыт
func enter_solo() -> void: forest(F_START, Vector2(-1, -1)); solo()
func solo() -> void:
	ui.objective = "Найдите логово культа. Лес огромен: ищите подсказки"; vod_t = 2.5
	vod = npc("vodyanoy", F_SWAMP + Vector2(4.2, 0.3), []); vod.face = Vector2(1, 0.2).normalized()   # в воде у самого берега, чтобы был виден в разговоре
	solo_points()
func solo_points() -> void:
	points = [{"p": pt(F_HUT.x, F_HUT.y + 2.3), "t": "Осмотреть хижину", "f": func(): flags.hut = true; say(Story.HUT_SOLO), "keep": true},
		{"p": pt(F_OWL.x, F_OWL.y), "t": "Позвать сову", "f": owl_talk, "keep": true},
		{"p": pt(F_SWAMP.x + 7.6, F_SWAMP.y + 0.3), "t": "Заговорить с водяным", "f": vod_talk, "keep": true}]
	if seal_seen(): points.push_front({"p": pt(F_HUT.x, 1.5), "t": "Осмотреть печать", "f": cliff_solo, "keep": true})   # скалу без печати осматривать незачем: её ищет проверка реальности
	if not flags.has("skel"): points.append({"p": pt(F_SKEL.x, F_SKEL.y), "t": "Осмотреть скелет", "f": skeleton, "keep": true})
	points += side_points() + [town_exit()]
func side_points() -> Array:   # руины, могилы и церквушка: места в стороне от дороги
	return [{"p": pt(F_RUINS.x, F_RUINS.y), "t": "Осмотреть руины", "f": func(): look("ruins", Story.RUINS), "keep": true},
		{"p": pt(F_GRAVES.x, F_GRAVES.y), "t": "Осмотреть повозки" if not flags.has("note3") else "Записка из повозки", "f": note3_look, "keep": true},
		{"p": pt(F_NOTE4.x, F_NOTE4.y), "t": "Поднять камень" if not flags.has("note4") else "Записка из руин", "f": note4_look, "keep": true, "hide": true},
		{"p": pt(F_CHURCH.x, F_CHURCH.y), "t": "Войти в церквушку", "f": func(): go(enter_church), "exit": true},
		{"p": pt(F_WEST.x + 0.75, F_WEST.y + 0.45), "t": "Осмотреть поляну", "f": func(): look("west", Story.WEST_IN), "keep": true}]
func look(id: String, l: Array) -> void:
	if talk_cd > 0: return
	talk_cd = 1.0
	if not flags.has(id): flags[id] = true; gain(10)
	if flags.has("ruins") and flags.has("graves"): achieve("explorer")
	say(l)
# ---------------- заброшенная церквушка: знак культа у входа (8 шипов = ключ), гримуар под лавкой
const CH_DOOR := Vector2(1.3, 7.0)      # внутри у двери (клетки комнаты church)
const CH_SIGN := Vector2(3.0, 6.8)
const CH_PEW := Vector2(7.6, 6.3)       # перед лавкой, под которой гримуар
func enter_church() -> void:
	lair("church", CH_DOOR, Vector2(1, 0)); ui.objective = ""; enter_church_points()
	var first := not flags.has("church")
	if first: flags.church = true; gain(10)
	var r: String = flags.get("rite", "")
	if r == "on": rite_scene(); say((Story.CHURCH_IN.slice(0, 2) if first else []) + rite_in_lines()); return
	if r == "stop" and not flags.has("rite_won"): rite_scene(); rite_wake(); say(Story.RITE_REVENGE); return
	if r != "": rite_blood()
	if first: say(Story.CHURCH_IN + (Story.CH_RITE_DONE if r == "done" else []))
	elif r == "done": say(Story.CH_RITE_DONE)
	elif flags.has("rite_won"): say(Story.CH_RITE_WON)
	else: say(Story.CHURCH_AGAIN)
func enter_church_points() -> void:
	points = [{"p": pt(CH_DOOR.x - 0.5, CH_DOOR.y), "t": "Выйти в лес", "f": func(): go(leave_church), "exit": true},
		{"p": pt(CH_SIGN.x, CH_SIGN.y + 0.6), "t": "Осмотреть знак на полу", "f": func(): look("ch_sign", Story.CH_SIGN), "keep": true},
		{"p": pt(9.4, 6.6), "t": "Заглянуть в пролом", "f": func(): look("ch_hole", Story.CH_HOLE), "keep": true},
		{"p": pt(CH_PEW.x, CH_PEW.y), "t": "Заглянуть под лавку" if not flags.has("grimoire") else "Гримуар", "f": grim_look, "keep": true}]
func leave_church() -> void:   # обратно в лес, к двери церквушки
	forest(F_CHURCH + Vector2(0, 0.8), Vector2(0, 1))
	if flags.has("seal"): sealed()
	else: solo()
func grim_look() -> void:
	if talk_cd > 0: return
	talk_cd = 1.0
	if flags.has("grim_read"): ui.note(Story.GRIM_TEXT); return
	if not flags.has("grimoire"):
		flags.grimoire = true; gain(10)
		for p in points:
			if p.f == grim_look: p.t = "Гримуар"
		say(Story.GRIM_FIND, grim_try); return
	if flags.has("decoder"): say(Story.GRIM_AGAIN, grim_read)
	else: grim_try()
func grim_try() -> void:
	if flags.has("decoder"): say(Story.GRIM_DEC, grim_read)
	else: say(Story.GRIM_NODEC, func(): ui.objective = "Гримуар не прочесть без дешифровщика"; save_game())
func grim_read() -> void:   # диск Цезаря: ключ 8, фонарь светит на 2 буквы
	ui.disc(Story.GRIM_PLAIN, Story.GRIM_KEY, Story.GRIM_HINT, 2, func(ok):
		if not ok: say(Story.DEC_LEFT); return
		flags.grim_read = true; achieve("runes"); gain(50); ui.objective = ""
		ui.note(Story.GRIM_TEXT); note_got(); say(Story.GRIM_DONE, func(): save_game()))
# ---------------- брошенные повозки (вместо забытых могил): записка 3 в целой повозке (ключ 4 - четыре колеса у неё)
func note3_look() -> void:
	if talk_cd > 0: return
	talk_cd = 1.0
	if flags.has("note3_read"): ui.note(Story.NOTE3_TEXT); return
	if not flags.has("note3"):
		flags.note3 = true; gain(10)
		for p in points:
			if p.f == note3_look: p.t = "Записка из повозки"
		if not flags.has("graves"): flags.graves = true; gain(10)   # осмотр места: для «Следопыта», как раньше могилы
		if flags.has("ruins"): achieve("explorer")
		say(Story.WAGONS_IN, note3_try); return
	note3_try()
func note3_try() -> void:
	if flags.has("decoder"): say(Story.NOTE3_DEC, note3_read)
	else: say(Story.NOTE3_NODEC, func(): ui.toast("ЗАПИСКА В СУМКЕ: НУЖЕН ДЕШИФРОВЩИК"); save_game())
func note3_read() -> void:
	ui.disc(Story.NOTE3_PLAIN, Story.NOTE3_KEY, Story.NOTE3_HINT, 2, func(ok):
		if not ok: say(Story.DEC_LEFT); return
		flags.note3_read = true; achieve("runes"); gain(50)
		ui.note(Story.NOTE3_TEXT); note_got(); say(Story.NOTE3_DONE, func(): save_game()))
# ---------------- руины: записка 4 под камнем в углу (ключ 3 - три уцелевшие колонны башни)
func note4_look() -> void:
	if talk_cd > 0: return
	talk_cd = 1.0
	if flags.has("note4_read"): ui.note(Story.NOTE4_TEXT); return
	if not flags.has("note4"):
		flags.note4 = true; gain(10)
		for p in points:
			if p.f == note4_look: p.t = "Записка из руин"
		say(Story.NOTE4_FIND, note4_try); return
	note4_try()
func note4_try() -> void:
	if flags.has("decoder"): say(Story.NOTE4_DEC, note4_read)
	else: say(Story.NOTE4_NODEC, func(): ui.toast("ЗАПИСКА В СУМКЕ: НУЖЕН ДЕШИФРОВЩИК"); save_game())
func note4_read() -> void:
	ui.disc(Story.NOTE4_PLAIN, Story.NOTE4_KEY, Story.NOTE4_HINT, 2, func(ok):
		if not ok: say(Story.DEC_LEFT); return
		flags.note4_read = true; achieve("runes"); gain(50)
		ui.note(Story.NOTE4_TEXT); note_got(); say(Story.NOTE4_DONE, func(): save_game()))
# ---------------- записки культа: счётчик, достижения, чтение из сумки (L, ui.gd notes_*)
func notes_read() -> int: return Story.NOTES.filter(func(n): return flags.has(n[1])).size()
func notes_found() -> int: return Story.NOTES.filter(func(n): return flags.has(n[0]) or flags.has(n[1])).size()
func note_got() -> void:   # только что расшифровали записку
	var n := notes_read(); achieve("note_first")
	ui.notes_new = 4.0; ui.toast("ЗАПИСКА %d / %d   (L - ЗАПИСКИ)" % [n, Story.NOTES.size()], 3.0)
	if n >= Story.NOTES.size(): achieve("notes")
func note_decode(i: int) -> void:   # из сумки (L): найденная, но не прочтённая записка
	if not flags.has("decoder"): ui.toast("НУЖЕН ДЕШИФРОВЩИК"); snd("fail", -6); return
	match i:
		1: grim_read()
		2: note3_read()
		3: note4_read()
		4: note5_read()
func disc_burn() -> String:   # неверный сдвиг: руны обжигают читающего, 1к6 огнём (не до потери сознания)
	var h = heroes[lead]; var d := dice(1, 6, 0); h.hp = maxf(1.0, h.hp - d); h.flash = 0.8; shake = 3; snd("bolt", -6, 1.4)
	return "РУНЫ ОБЖИГАЮТ: %s  -%d ОЗ" % [Story.NAMES[h.key].to_upper(), d]
# ---------------- ночной обряд в церквушке
# Обряд идёт НОЧЬЮ. Смены дня и ночи в игре нет, поэтому ночь - это время главы: отряд приезжает в лес под вечер (глава 2 начинается на закате),
# через NIGHT_AT секунд игры в главе 2 темнеет, и в первую спокойную минуту в лесу трубит рог: культисты начали обряд.
# Обряд длится 10-15 минут реального времени (RITE_MIN..RITE_MAX_T, случайно, сохраняется) и идёт, где бы отряд ни был (лес, церковь, город, логово),
# потому что ночь не ждёт. За это время жрец приносит RITE_N жертв, только животных (Story.BEASTS): по одной через равные промежутки, последняя - чёрный козёл,
# и с ней обряд свершён. Каждая жертва делает Бафомета сильнее (baph_mod, для главы 3).
# Обряд проходит в центре церквушки (RC): кольцо культистов, жрец со стороны алтаря, связанное животное в середине, свечи. Культисты в трансе и сами не нападают.
# Сорвать обряд: убить хотя бы одного культиста. Первый же удар выводит всех из транса, и они бросаются на отряд (схватка до конца);
# обряд считается сорванным с первым убитым: жертв больше не будет, Бафомет слабее, чем без вмешательства (см. baph_mod).
# Если однажды появится настоящая смена дня и ночи: rite_start звать с наступлением ночи вместо NIGHT_AT, а длительность взять до рассвета (но не меньше 10 минут).
const NIGHT_AT := 150.0           # секунд главы 2 до темноты и рога
const RITE_MIN := 600.0           # обряд длится 10..15 минут реального времени
const RITE_MAX_T := 900.0
const RITE_N := 5                 # жертв за обряд: Story.BEASTS
const RC := Vector2(5.2, 4.6)     # центр церквушки (клетки комнаты church): круг обряда
var rite_units: Array = []
var rite_awake := false
var rite_lit := false
var rite_beast: Sprite2D = null
var rite_chant := 0.0
func rite_tick(dt: float) -> void:   # реальное время ночи: идёт и в диалогах, но не на паузе
	if not flags.has("ch2") or phase == "end": return
	var r: String = flags.get("rite", "")
	if r == "":
		flags.ch2_t = float(flags.get("ch2_t", 0.0)) + dt
		if flags.ch2_t >= night_at() and room == "forest" and phase == "room" and not busy(): rite_start()
		return
	if r != "on": return
	if room == "church" and rite_units.size() > 0:
		rite_chant -= dt
		if rite_chant <= 0 and not rite_awake:
			rite_chant = randf_range(2.5, 4.5); var u = rite_units.pick_random()
			if is_instance_valid(u) and not u.dead: nums.append({"p": w2s(u.p) + Vector2(0, -48), "t": 1.4, "s": ["ВО ИМЯ РОГА", "ИА! ИА!", "ПРИМИ ЖЕРТВУ", "РОГАТЫЙ, ВНЕМЛИ"].pick_random(), "c": Color("c08cff")})
	if rite_awake: return   # схватка: культистам не до жертв
	flags.rite_t = float(flags.rite_t) + dt
	var n := mini(RITE_N, int(float(flags.rite_t) / float(flags.rite_len) * RITE_N))
	if n > int(flags.rite_n) and not busy() and not fighting(): rite_sacrifice(n)   # не посреди разговора или чужой схватки
func night_at() -> float: return 4.0 if bot and OS.get_environment("BOT_RITE") != "" else NIGHT_AT
func rite_start() -> void:
	flags.rite = "on"; flags.rite_t = 0.0; flags.rite_n = 0; flags.rite_len = randf_range(RITE_MIN, RITE_MAX_T)
	if bot and OS.get_environment("BOT_RITE") != "": flags.rite_len = float(OS.get_environment("BOT_RITE"))
	snd("horn", 4); shake = 2; ui.toast("НОЧЬ. В ЛЕСУ ТРУБИТ РОГ", 3.0)
	if bot: print("RITE start t=%.0f len=%.0f room=%s" % [tm, flags.rite_len, room])
	say(Story.RITE_HORN, func(): save_game())
func rite_sacrifice(n: int) -> void:   # жертва номер n (1..RITE_N); последняя завершает обряд
	flags.rite_n = n; var here: bool = room == "church" and rite_units.size() > 0
	if bot: print("RITE sacrifice %d t=%.0f here=%s room=%s" % [n, tm, here, room]); shot("rite_sac%d" % n)
	if here:
		var c := RC * T; var pr = rite_units[0]
		if is_instance_valid(pr) and not pr.dead: pr.face = (c - pr.p).normalized(); pr.play_attack(); slash(c, pr.face)
		snd("hit", 0, 0.7); gore(c, 14); burst(c, Color("a01822"), 16); ring(c, 40, Color("c08cff"), 0.6); shake = 2
		if rite_beast: rite_beast.frame = mini(n, RITE_N - 1); rite_beast.visible = n < RITE_N
	if n >= RITE_N: rite_done(here); return
	snd("horn", -10 if not here else -4, 1.1)
	ui.toast(("ЖРЕЦ ПРИНОСИТ ЖЕРТВУ: %s. ЖЕРТВ %d ИЗ %d" % [Story.BEASTS[n - 1].to_upper(), n, RITE_N]) if here else ("ВДАЛИ СНОВА ТРУБИТ РОГ. ЖЕРТВ %d ИЗ %d" % [n, RITE_N]), 3.0)
func rite_done(here: bool) -> void:   # обряд свершился: все жертвы принесены
	flags.rite = "done"; snd("horn", 4, 0.9); ui.toast("ОБРЯД СВЕРШИЛСЯ", 3.0)
	if bot: print("RITE done here=%s baph=%s" % [here, baph_mod()])
	if here:
		for u in rite_units:
			if is_instance_valid(u) and not u.dead: burst(u.p, Color("2a2030"), 22); kill_node(u)
		rite_units.clear(); bosses.clear(); rite_lit = false
		say(Story.RITE_DONE_HERE, func(): save_game())
	else:
		say(Story.RITE_DONE_FAR, func(): save_game())
func rite_in_lines() -> Array:
	var l: Array = Story.RITE_IN.duplicate(true); l[1][1] = l[1][1] % Story.BEASTS[mini(int(flags.rite_n), RITE_N - 1)]; return l
func rite_scene() -> void:   # кольцо культистов посреди церквушки, жрец со стороны алтаря, животное в середине
	rite_lit = true; rite_awake = false; rite_units.clear(); rite_chant = 1.5
	var g := groups.size() + 1; var c := RC * T
	var ks := ["cultpriest", "cultist", "cultmage", "cultist"]
	for i in ks.size():
		var a := -PI * 0.75 + i * TAU / ks.size()   # жрец на стороне алтаря (вверх по экрану)
		var k: String = ks[i]; var L: int = level + int(C[k].get("lv", 1))
		var u = add_unit(k, 1, c + Vector2.from_angle(a) * 1.6 * T, {"hp": hp_of(k, L), "lvl": L, "spd": 62.0 if k == "cultist" else 56.0, "grp": g, "st": "circle", "react": 0.5})
		u.ac = ac_of(k, L); u.face = (c - u.p).normalized(); u.cd = randf_range(0.8, 2.0); u.set_meta("rite", true)
		rite_units.append(u)
		if i == 0: groups[g] = {"pr": u, "focus": null, "t": 0.0}; bosses.append(u)
	if flags.get("rite", "") == "on":
		rite_beast = Sprite2D.new(); rite_beast.texture = tex("rite_beasts"); rite_beast.vframes = RITE_N; rite_beast.frame = mini(int(flags.rite_n), RITE_N - 1); rite_beast.centered = false
		rite_beast.position = (w2s(c) - Vector2(16, 19)).round(); bg.add_child(rite_beast)
		gore(c, 3 * int(flags.rite_n))   # кровь прежних жертв
func rite_blood() -> void: gore(RC * T, 4 * int(flags.get("rite_n", 0)))
func rite_idle(u, dt: float) -> void:   # транс: стоят лицом к жертве, раскачиваются
	u.face = (RC * T - u.p).normalized()
	if randf() < dt * 0.15: u.play_attack()
func rite_wake() -> void:   # первый удар: все выходят из транса и бросаются на отряд
	if rite_awake: return
	rite_awake = true
	for u in rite_units:
		if is_instance_valid(u): u.remove_meta("rite"); u.react = randf_range(0.2, 0.6)
	if rite_units.size() > 0 and is_instance_valid(rite_units[0]): shout(rite_units[0], "КРОВЬ В КРУГУ! РВИТЕ ИХ!")
	shake = 3; snd("boom", -4, 1.3)
	points = points.filter(func(q): return q.has("exit"))   # в схватке не до осмотра: только выход
	fight([], rite_won)
func rite_killed() -> void:   # убит культист обряда: если обряд шёл - он сорван
	if flags.get("rite", "") != "on": return
	if bot: print("RITE stopped n=%d baph=%s" % [int(flags.rite_n), baph_mod()])
	flags.rite = "stop"; ui.toast("ОБРЯД СОРВАН! ЖЕРТВ: %d" % int(flags.rite_n), 3.0); snd("fail", 0, 0.8); ui.flash = 0.4
	save_game()
func rite_won() -> void:
	flags.rite_won = true; rite_lit = false; rite_units.clear(); gain(60)
	var l: Array = Story.RITE_WON.duplicate()
	if rite_beast and rite_beast.visible:
		var b: String = Story.BEASTS[mini(int(flags.rite_n), RITE_N - 1)]
		l.append(["nar", "Вы разрезаете верёвки, и %s удирает в лес. Хоть одного спасли." % b]); burst(RC * T, Color("d8c8a0"), 12); rite_beast.visible = false
	say(l, func(): save_game(); enter_church_points())
func baph_mod() -> Dictionary:   # для главы 3: сила Бафомета после обряда. hp и dmg - множители к его базовым
	var n := int(flags.get("rite_n", 0)); var stop: bool = flags.get("rite", "") == "stop"
	var hp := 1.0 + 0.1 * n - (0.15 if stop else 0.0)    # каждая жертва +10% ОЗ; сорванный обряд -15%
	var dmg := 1.0 + 0.06 * n - (0.1 if stop else 0.0)   # каждая жертва +6% урона; сорванный обряд -10%
	return {"hp": hp, "dmg": dmg, "n": n, "stop": stop}
func rite_sum() -> String:   # строка для экрана конца главы 2
	var r: String = flags.get("rite", ""); var m := baph_mod()
	if r == "": return "Ночной обряд в церквушке
так и не начался."
	if r == "stop": return "Обряд в церквушке сорван.
Жертв: %d из %d. Бафомет ослаблен (x%.2f)." % [m.n, RITE_N, m.hp]
	if r == "done": return "Обряд в церквушке свершился.
Все %d жертв. Бафомет окреп (x%.2f)." % [RITE_N, m.hp]
	return "Обряд в церквушке ещё идёт.
Жертв: %d из %d. Бафомет крепнет (x%.2f)." % [m.n, RITE_N, m.hp]
func cliff_solo() -> void:
	if talk_cd > 0: return
	if not seal_seen(): say(Story.CLIFF_NOTHING); return   # печать ещё не проявлена проверкой реальности
	var k := caster()
	if k != "": say(Story.CLIFF_FOUND + [[k, Story.CLIFF_CASTER]], seal_solo); return
	if flags.has("book"): say(Story.CLIFF_FOUND, book_try); return
	say(Story.CLIFF_FOUND + Story.CLIFF_NOMAGIC, func(): ui.objective = "Печать не снять без магии. Ищите способ в городе")
func book_try() -> void:
	var k: String = heroes[lead].key
	ui.choose("Бросает %s" % Story.NAMES[k], Story.BOOK_OPT, func(i):
		talk_cd = 1.0
		if i == 0:
			check("РУНИЧЕСКОЕ ИСКУССТВО", 16, 0, func(ok):
				if ok: achieve("book"); say(Story.BOOK_OK, seal_solo)
				else: say(Story.BOOK_FAIL)))
func seal_solo() -> void:
	seal_fx(); say(Story.SEAL_OPEN, func(): gain(40); retry = enter_sealed; flags.seal = true; vod = null; sealed(); save_game())
func owl_talk() -> void:
	if talk_cd > 0: return
	talk_cd = 1.0
	if not flags.has("owl"): flags.owl = true; achieve("owl"); gain(10); say(Story.OWL, note5_drop); return
	if not flags.has("note5"): note5_drop(); return   # старое сохранение: с совой уже говорили, а записки ещё нет
	if not flags.has("note5_read") and flags.has("decoder"): say(Story.OWL_AGAIN, note5_try); return
	say(Story.OWL_AGAIN)
# ---------------- записка 5: сова сбрасывает её после первого разговора (ключ 5 - сова ухает пять раз)
func note5_drop() -> void:
	flags.note5 = true; gain(10); burst(pt(F_OWL.x, F_OWL.y), Color("d8c8a0"), 10)
	say(Story.NOTE5_FIND, note5_try)
func note5_try() -> void:
	if flags.has("decoder"): say(Story.NOTE5_DEC, note5_read)
	else: say(Story.NOTE5_NODEC, func(): ui.toast("ЗАПИСКА В СУМКЕ: НУЖЕН ДЕШИФРОВЩИК"); save_game())
func note5_read() -> void:
	ui.disc(Story.NOTE5_PLAIN, Story.NOTE5_KEY, Story.NOTE5_HINT, 2, func(ok):
		if not ok: say(Story.DEC_LEFT); return
		flags.note5_read = true; achieve("runes"); gain(50)
		ui.note(Story.NOTE5_TEXT); note_got(); say(Story.NOTE5_DONE, func(): save_game()))
func skeleton() -> void:
	say(Story.SKEL, func():
		ui.note(Story.SKEL_NOTE)
		if not flags.has("vadim"): flags.vadim = true; note_got()   # записка чародейки - шестая в журнале, шифра нет
		ui.choose(Story.SKEL_Q, Story.SKEL_OPT, func(i):
			if i == 0: secret_start(); return
			flags.skel = true; gain(10); solo_points(); say(Story.SKEL_NO)))
# ---------------- водяной
func vod_ai(dt: float) -> void:
	var h = heroes[lead]; var d: float = vod.p.distance_to(h.p)
	if d > 400: return
	if not flags.has("vod_seen"): flags.vod_seen = true; vod.face = (h.p - vod.p).normalized(); cam_to = w2s(vod.p); say(Story.VOD_SEE, func(): cam_to = null); return
	vod_t -= dt
	if vod_t > 0: return
	vod_t = randf_range(1.3, 1.9); var dir: Vector2 = (h.p - vod.p).normalized(); vod.face = dir; vod.play_attack(); snd("swing", -2, 1.5)
	projs.append({"p": vod.p + dir * 10, "v": dir * 190.0, "k": "fish", "d": 0.0, "t": 2.4, "team": 1, "pierce": false, "hit": [], "st": {"atk": 5, "n": 1, "d": 4, "b": 0}})
func vod_talk() -> void:
	if talk_cd > 0: return
	if flags.has("vod_ok"): say(Story.VOD_AGAIN); return
	var k: String = heroes[lead].key; var m: int = C[k].cha
	ui.choose("Бросает %s" % Story.NAMES[k], [Story.VOD_OPT[0] % ("+ %d" % m), Story.VOD_OPT[1]], func(i):
		talk_cd = 1.2
		if i != 0: return
		check("УБЕЖДЕНИЕ", 14, m, func(ok):
			if not ok: vod_t = 0.0; say(Story.VOD_FAIL); return
			flags.vod_ok = true; achieve("vod"); gain(30); vod.face = (heroes[lead].p - vod.p).normalized()
			say(Story.VOD_CALM, vod_tree)))
func vod_tree() -> void:
	ui.choose(Story.VOD_Q, Story.VOD_OPT1, func(i):
		if i == 0: say(Story.VOD_CULT, vod_magic); return
		say(Story.VOD_WALK, func():
			ui.choose(Story.VOD_Q, ["Да."], func(_j):
				say(Story.VOD_WALK2, func():
					ui.choose(Story.VOD_Q, ["Да."], func(_k): say(Story.VOD_CULT, vod_magic))))))
func vod_magic() -> void:
	if caster() != "": vod_more(); return
	say(Story.VOD_NOMAGIC, func(): ui.choose(Story.VOD_Q, Story.VOD_NOMAGIC_OPT, func(_i): say(Story.VOD_HOT, vod_more)))
func vod_more() -> void:
	ui.choose(Story.VOD_Q, ["Может, ещё что-нибудь посоветуете?"], func(_i):
		say(Story.VOD_MORE, func(): ui.choose(Story.VOD_Q, ["Ладно, спасибо."], func(_j): say(Story.VOD_BYE, func(): save_game()))))
# ---------------- секретная концовка
func secret_start() -> void:
	achieve("secret"); say(Story.SECRET_1, func(): go(enter_camp))
func enter_camp() -> void:
	forest(F_CAMP + Vector2(0, -1.1), Vector2(0, 1)); set_phase("cut"); night = true; ui.objective = ""; points = []
	var fire := F_CAMP * T; var h = heroes[lead]
	camp_fire = Sprite2D.new(); camp_fire.texture = tex("campfire"); camp_fire.vframes = 6; camp_fire.centered = false; camp_fire.position = (w2s(fire) - Vector2(48, 70)).round(); bg.add_child(camp_fire)
	h.p = near_free(fire + Vector2(0, -50)); h.face = Vector2(0, 1); h.stun = 999.0
	var k := 0
	for o in heroes:
		if o == h: continue
		o.p = near_free(fire + Vector2.from_angle(0.4 + k * 1.5) * 52); o.face = (fire - o.p).normalized(); o.down = true; k += 1
	cam.position = w2s(fire)
	say(Story.SECRET_CAMP, func():
		later(1.2, func():
			var w = add_unit("wraith", 0, h.p + Vector2(40, -26), {"hp": 50.0, "sleep": true, "ghost": true}); w.modulate.a = 0.7; w.face = (h.p - w.p).normalized(); burst(w.p, Color("8fdcff"), 20); snd("bolt", -4, 0.4)
			later(1.2, func(): say(Story.SECRET_GHOST, func():
				burst(w.p, Color("8fdcff"), 20); kill_node(w); later(0.8, kill_step.bind(0))))))
func kill_step(i: int) -> void:
	var h = heroes[lead]; var vs := heroes.filter(func(o): return o != h)
	if i >= vs.size():
		later(1.2, func(): say(Story.SECRET_AFTER, func():
			later(0.8, func():
				h.play_attack(); snd("hit", 0, 0.7); gore(h.p, 16); burst(h.p, Color("a01822"), 14); h.hp = 0; h.down = true; shake = 3
				later(2.2, end_secret))))
		return
	var v = vs[i]; h.p = near_free(v.p + (h.p - v.p).normalized() * 16); h.face = (v.p - h.p).normalized(); h.play_attack(); cam_to = w2s(v.p)
	snd("swing", 0, 0.8); later(0.15, func(): snd("hit", 0, 0.8); slash(v.p, h.face); gore(v.p, 18); burst(v.p, Color("a01822"), 12); v.flash = 0.8; v.hp = 0)
	later(1.3, kill_step.bind(i + 1))
func end_secret() -> void:
	if switching: return
	switching = true; set_phase("end"); end_kind = 3; cam_to = null
	ui.fade_out(func(): switching = false; state = "end"; ui.titles(Story.SECRET_END, func(): ui.end_t = 0.01))
# ---------------- город: главная площадь (доска, аукцион Хитрована), отсюда снова в лес
func enter_town() -> void:
	flags.ch2 = true; fill_square(); place(TOWN_IN, Vector2(-1, -0.2)); ui.objective = "Главная площадь. Повозка в лес ждёт у моста"
	points = [{"p": BOARD_P * T, "t": "Доска объявлений", "f": board2, "keep": true},
		{"p": pt(TOWN_OUT.x, TOWN_OUT.y), "t": "Ехать в лес", "f": func(): go(enter_back), "exit": true}]
	if flags.has("solo"): ui.objective = "Доска объявлений и аукцион Хитрована"
	if not flags.has("town"): flags.town = true; say(Story.TOWN if flags.has("solo") else Story.TOWN_BACK)
func decoder_lot() -> void:   # особый лот в аукционе Хитрована: дешифровщик рун
	if trader and is_instance_valid(trader): trader.face = (heroes[lead].p - trader.p).normalized()
	if flags.has("decoder"): say(Story.DEC_AGAIN); return
	say(Story.DEC_LOT, func(): ui.choose(Story.DEC_Q, Story.DEC_OPT, func(i):
		if i != 0: return
		var pay := mini(DECODER_COST, coins()); flags.coins = coins() - pay
		flags.decoder = true; ui.toast("ДЕШИФРОВЩИК ЗА %d МОН." % pay); snd("ok"); gain(10)
		say(Story.DEC_YES, func():
			save_game()
			if flags.has("grimoire") and not flags.has("grim_read"): say(Story.GRIM_REMIND, grim_read)
			elif flags.has("note3") and not flags.has("note3_read"): say(Story.NOTE3_REMIND, note3_read)
			elif flags.has("note4") and not flags.has("note4_read"): say(Story.NOTE4_REMIND, note4_read)
			elif flags.has("note5") and not flags.has("note5_read"): say(Story.NOTE5_REMIND, note5_read))))
func board2() -> void:
	if not flags.has("decoder"): say(ads()); return
	if flags.has("runes"): ui.note(Story.RUNE_TEXT); return
	say(Story.DECODE, func(): ui.disc(Story.BOARD_PLAIN, Story.BOARD_KEY, Story.BOARD_HINT, 3, func(ok):
		if not ok: say(Story.DEC_LEFT); return
		flags.runes = true; achieve("runes"); gain(40); ui.note(Story.RUNE_TEXT); note_got(); say(Story.RUNE_DONE, func(): save_game())))
func book_lot() -> void:   # особый лот в аукционе Хитрована: книга о рунах (только если в отряде нет мага и некроманта)
	if trader and is_instance_valid(trader): trader.face = (heroes[lead].p - trader.p).normalized()
	if caster() != "": say(Story.AUC_MAGES); return
	if flags.has("book"): say(Story.AUC_NONE); return
	say(Story.AUCTION, auc_round.bind(0))
func auc_round(n: int) -> void:
	ui.choose(Story.AUC_Q, Story.AUC_OPT, func(i):
		if i == 1: return
		if n < Story.AUC_RIVAL.size(): say(Story.AUC_RIVAL[n], auc_round.bind(n + 1)); return
		flags.book = true; gain(10); ui.toast("КНИГА: РУНИЧЕСКОЕ ИСКУССТВО", 3.0); say(Story.AUC_WIN, func(): save_game()))
# ---------------- логово
func lair(n: String, at: Vector2, d: Vector2) -> void:
	flags.ch2 = true; load_room(n); set_phase("room"); place(at, d); ui.objective = ""
func foe_at(k: String, q: Vector2) -> Node2D:   # враг в заданном месте, а не вокруг отряда
	var u = spawn(k); u.p = near_free(q); return u
func enter_gate() -> void:
	lair("lair_gate", Vector2(1.3, 3.5), Vector2(1, 0))
	var gs := [npc("cultist", Vector2(4.2, 4.6), []), npc("cultist", Vector2(6.2, 4.6), [])]
	for g in gs: g.face = Vector2(-1, 0)
	say(Story.GATE_IN, gate_roll.bind(gs))
func gate_roll(gs: Array) -> void:
	var r := []; var n := 0
	for h in heroes:
		var d := randi_range(1, 20); r.append({"k": h.key, "d": d, "m": 0, "ok": d >= 11}); n += int(d >= 11)
		if d == 20: achieve("nat20")
	ui.roll("ЛОВКОСТЬ: ВСЯ ЧЕТВЁРКА", 11, r, func():
		if n >= 2:
			for g in gs: slash(g.p, Vector2(-1, 0)); g.dead = true; gore(g.p, 6)
			snd("hit", 0, 0.8); achieve("quiet"); gain(30)
			say(Story.GATE_OK, func(): retry = enter_gate_done; save_game(); way())
		else:
			flags.alarm = true; shake = 4; snd("boom", -2, 1.6)
			for g in gs:
				var q: Vector2 = g.p; kill_node(g); foe_at("cultist", q).face = Vector2(-1, 0)
			say(Story.GATE_ALARM, func(): fight([2], func():
				gain(20); retry = enter_gate_after; save_game(); say(Story.GATE_AFTER, door_on.bind(Vector2(9.4, 1.0), enter_dining)))), 2)
func enter_gate_done() -> void: lair("lair_gate", Vector2(4.0, 3.5), Vector2(1, 0)); way()
func enter_gate_after() -> void: lair("lair_gate", Vector2(4.0, 3.5), Vector2(1, 0)); door_on(Vector2(9.4, 1.0), enter_dining)
func way() -> void:
	ui.choose(Story.WAY_Q, Story.WAY_OPT, func(i):
		flags.stealth = i == 0
		if i == 0: points = [{"p": pt(5.6, 0.8), "t": "Лезть в вентиляцию", "f": func(): gate_leave(func(): go(enter_vent)), "exit": true}, barracks_pt()]; ui.objective = "Решётка вентиляции у стены"
		else: door_on(Vector2(9.4, 1.0), enter_dining))
func door_on(p: Vector2, f: Callable) -> void:
	ui.objective = "Идите дальше"; points = [{"p": pt(p.x, p.y), "t": "Дальше", "f": func(): gate_leave(func(): go(f)), "exit": true}]
	if room == "lair_gate": points.append(barracks_pt())
# ---------------- казарма в караульной: дверь заперта; при первой попытке уйти из караульной из неё выбегают трое культистов, дверь за ними запирается
const BARRACKS := Vector2(0.75, 5.9)   # у двери казармы на стене x=0 (исходники/lore4.py BARRACKS_Y)
func barracks_pt() -> Dictionary: return {"p": pt(BARRACKS.x, BARRACKS.y), "t": "Дверь казармы", "f": barracks_door, "keep": true}
func barracks_door() -> void:
	if talk_cd > 0: return
	talk_cd = 1.0; snd("door", -8, 0.6)
	say(Story.BARRACKS_SHUT if flags.has("barracks_out") else Story.BARRACKS_LOCKED)   # как запертые ворота на площади: окно диалога
func gate_leave(f: Callable) -> void:   # уход из караульной: в первый раз сперва выбегают трое из казармы
	if room != "lair_gate" or flags.has("barracks_out"): f.call(); return
	var keep := points.duplicate(); points = []; ui.objective = ""
	snd("door", 6, 0.7); snd("boom", -2, 1.4); shake = 4
	var q := BARRACKS * T + Vector2(26, 0)
	for i in 3:
		var c = foe_at("cultist", q + Vector2(i * 16, (i - 1) * 22)); c.face = Vector2(1, 0); c.react = 0.5 + i * 0.2; burst(c.p, Color("6a625c"), 8)
	cam_to = w2s(q)
	later(1.0, func(): snd("door", 4, 1.4); shake = 2)   # дверь захлопнулась
	say(Story.BARRACKS_OUT, func():
		cam_to = null
		fight([], func():
			flags.barracks_out = true; gain(30); save_game()
			say(Story.BARRACKS_AFTER, func(): points = keep)))
func fight(waves: Array, cb: Callable) -> void:   # схватка: сразу на поле те, кто есть, потом отряды из waves (число культистов при жреце)
	kills = 0; fell = false; set_phase("wave"); ui.objective = "Отбейтесь от культистов"; spawnq = waves.duplicate(); spawn_t = 3.0; wave_cb = cb
# ---------------- столовая и оружейная (исходники/lore4.py lair_dining, lair_armory): после караульной, перед залом с печатью
func enter_dining() -> void:
	lair("lair_dining", Vector2(1.3, 4.5), Vector2(1, 0)); var a := flags.has("alarm")
	squad(3 if a else 2, 0.0)
	say(Story.DINING_ALARM if a else Story.DINING_IN, func(): fight([2] if a else [], func():
		gain(30); retry = enter_dining_done; save_game(); say(Story.DINING_CLEAR, dining_points)))
func enter_dining_done() -> void: lair("lair_dining", Vector2(8.0, 4.6), Vector2(0, -1)); dining_points()
func dining_points() -> void:
	door_on(Vector2(11.0, 1.0), enter_armory)
	points.append({"p": pt(2.2, 1.9), "t": "Заглянуть в котёл", "f": func(): look("din_pot", Story.DINING_POT), "keep": true})
const ARMORY_ART := [[Vector2(3.6, 3.2), "Череп на постаменте", "arm_skull"], [Vector2(3.6, 5.8), "Кривой кинжал", "arm_dagger"],
	[Vector2(5.6, 4.5), "Шар под решёткой", "arm_orb"], [Vector2(7.6, 3.2), "Рогатый шлем", "arm_helm"], [Vector2(7.6, 5.8), "Книга в цепях", "arm_tome"]]
func enter_armory() -> void:
	lair("lair_armory", Vector2(1.3, 4.5), Vector2(1, 0))
	if flags.has("armory"): armory_points(); return
	flags.armory = true; gain(10); retry = enter_armory; save_game(); say(Story.ARMORY_IN, armory_points)
func armory_points() -> void:
	door_on(Vector2(9.2, 1.0), enter_hall)
	for i in ARMORY_ART.size():
		var a: Array = ARMORY_ART[i]; var v: Vector2 = a[0]
		points.append({"p": pt(v.x - 0.8, v.y), "t": a[1], "f": look.bind(a[2], Story.ARMORY_ART[i]), "keep": true})
	points.append({"p": pt(9.0, 7.0), "t": "Открытый сундук" if not flags.has("armory_chest") else "Пустой сундук", "f": armory_chest, "keep": true})
func armory_chest() -> void:
	if talk_cd > 0: return
	talk_cd = 1.0
	if flags.has("armory_chest"): say(Story.ARMORY_EMPTY); return
	flags.armory_chest = true; flags.coins = coins() + 60; snd("ok", -2, 1.2); gain(10); save_game()
	ui.toast("+60 МОНЕТ", 2.0); say(Story.ARMORY_CHEST)
func enter_hall() -> void:
	lair("lair_hall", Vector2(1.3, 6.0), Vector2(1, 0)); var a := flags.has("alarm")
	squad(3 if a else 2, 0.2)
	say(Story.HALL_ALARM if a else Story.HALL_IN, func(): fight([3, 2] if a else [2], func():
		gain(30); retry = enter_hall_done; save_game(); say(Story.ROOM_CLEAR, door_on.bind(Vector2(11.0, 1.0), enter_lab))))
func enter_hall_done() -> void: lair("lair_hall", Vector2(9.0, 5.0), Vector2(0, -1)); door_on(Vector2(11.0, 1.0), enter_lab)
func enter_lab() -> void:
	lair("lair_lab", Vector2(1.3, 5.0), Vector2(1, 0)); var a := flags.has("alarm")
	squad(3 if a else 2, 0.4)
	say(Story.LAB_IN, func(): fight([3] if a else [2], func():
		gain(30); retry = enter_lab_done; save_game(); say(Story.ROOM_CLEAR, door_on.bind(Vector2(10.6, 1.0), altar_door))))
func enter_lab_done() -> void: lair("lair_lab", Vector2(8.6, 4.4), Vector2(0, -1)); door_on(Vector2(10.6, 1.0), altar_door)
func altar_door() -> void:   # напролом: у последней двери, за ней зал Бафомета (глава 3)
	points = []; say(Story.ALTAR_DOOR, finish2)
# ---------------- вентиляция
# узкий короб 26 x 0.8 клетки (исходники/lore4.py vent): герои ползут гуськом (листы crawl_*.png), над каждой решёткой проверка тишины,
# после неё можно прислушаться к голосам культистов внизу (Story.VENT_VOICES)
const VENT_G := [3.5, 7.0, 10.5, 14.0, 17.5, 21.0]
const VENT_Y := 0.4
const HERO_SPD := 82.0   # обычная скорость героев; медленнее только в вентиляции (VENT_SPD), после неё сбрасывается в clear_field
const VENT_SPD := 28.0
const VENT_GAP := 36.0   # от героя до героя в цепочке: тело ~26, между ними небольшой зазор
var vent_marks: Array = []
func enter_vent() -> void:
	lair("vent", Vector2(1.2, VENT_Y), Vector2(1, 0)); set_phase("vent"); vent_i = 0; ui.objective = "Ползите тихо. Над решётками не шуметь"
	for h in heroes: h.spd = VENT_SPD; h.set_crawl(true)
	points = []; vent_marks = []
	for x in VENT_G:
		var q := {"p": Vector2(x, VENT_Y) * T, "t": "Решётка. Тише!", "f": func(): pass, "keep": true}
		points.append(q); vent_marks.append(q)
	say(Story.VENT_IN)
func vent_check() -> void:
	var k: String = heroes[lead].key; var i := vent_i
	check("ТИШИНА: %s" % Story.NAMES[k], 7, C[k].dex, func(ok):
		if not ok: vent_dead(); return
		vent_i += 1; points.erase(vent_marks[i]); ui.toast("ТИХО...", 1.2); gain(10)
		points.push_front({"p": Vector2(VENT_G[i], VENT_Y) * T, "t": "Прислушаться к голосам", "f": func(): say(Story.VENT_VOICES[i]), "mem": true})
		if i == 0: ui.toast("СНИЗУ ГОЛОСА. МОЖНО ПРИСЛУШАТЬСЯ", 2.5)
		if vent_i >= VENT_G.size():
			ui.objective = "Выход из короба впереди"
			points.append({"p": Vector2(25.0, VENT_Y) * T, "t": "Выбраться к решётке", "f": func(): achieve("vent"); points = []; say(Story.VENT_OUT + Story.VENT_END, finish2)}))
func vent_dead() -> void:
	set_phase("cut"); snd("boom", 2, 0.5); shake = 8; ui.flash = 1.0
	for h in heroes: burst(h.p, Color("ff7a2a"), 20)
	later(0.7, func():
		state = "titles"
		ui.titles([Story.VENT_DEATH], func(): state = "play"; go(enter_vent)))
# ---------------- конец второй главы: у порога зала Бафомета
func finish2() -> void:
	if switching: return
	if not flags.get("stealth", false): achieve("storm")
	retry = enter_end2; save_game()
	switching = true; set_phase("end"); achieve("chapter2"); end_kind = 2
	ui.fade_out(func(): switching = false; state = "end"; ui.titles(Story.END2 + [rite_sum()], func(): ui.end_t = 0.01))
func enter_end2() -> void:   # "продолжить" после конца главы 2: снова экран конца (глава 3 впереди)
	lair("lair_lab", Vector2(8.6, 4.4), Vector2(0, -1)); later(0.1, finish2)
# ================================================================ цикл
var bg_mat: ShaderMaterial
# ---------------- огромная карта по квадратам (rooms.json chunk = [размер, столбцов, строк], исходники/chunk_room.py)
# В памяти только квадраты вокруг камеры: ближние грузятся в фоне заранее, видимые - сразу, далёкие выгружаются.
var chunks := {}   # Vector2i -> {s: Sprite2D, m: ShaderMaterial, st: 0 пусто / 1 грузится / 2 на экране}
const CH_SEE := 200.0    # запас вокруг экрана: тут квадрат обязан быть на месте
const CH_PRE := 700.0    # тут его уже грузим в фоне
const CH_DROP := 1500.0  # дальше выгружаем
func chunk_path(k: Vector2i, t: String) -> String: return "res://assets/chunks/%s_%s_%d_%d.png" % [room, t, k.x, k.y]
func chunk_build() -> void:
	for k in chunks: chunks[k].s.queue_free()
	chunks.clear()
	if not info.has("chunk"): return
	var c: Array = info.chunk; var sz := float(c[0])
	for y in int(c[2]):
		for x in int(c[1]):
			var k := Vector2i(x, y); var s := Sprite2D.new(); s.centered = false; s.position = Vector2(x, y) * sz
			var m := ShaderMaterial.new(); m.shader = bg_mat.shader; s.material = m; s.visible = false
			m.set_shader_parameter("origin", s.position); m.set_shader_parameter("d_range", float(info.get("drange", 2400.0))); m.set_shader_parameter("has_floor", info.get("floor", false))
			bg.add_child(s); bg.move_child(s, 0); chunks[k] = {"s": s, "m": m, "st": 0}
	chunk_step(true)
func chunk_rect(k: Vector2i) -> Rect2:
	var sz := float(info.chunk[0]); return Rect2(Vector2(k) * sz, Vector2(sz, sz))
func chunk_step(now := false) -> void:
	if chunks.is_empty(): return
	var v := Rect2(cam.get_screen_center_position() - Vector2(240, 135), Vector2(480, 270))
	if now and heroes.size() > 0: v = Rect2(w2s(heroes[lead].p) - Vector2(240, 135), Vector2(480, 270))
	for k in chunks:
		var c: Dictionary = chunks[k]; var r := chunk_rect(k)
		if c.st == 0 and r.intersects(v.grow(CH_PRE)):
			for t in ["c", "d", "f"]:
				if ResourceLoader.exists(chunk_path(k, t)): ResourceLoader.load_threaded_request(chunk_path(k, t))
			c.st = 1
		if c.st == 1:
			var see := r.intersects(v.grow(CH_SEE)); var loaded := true
			for t in ["c", "d", "f"]:
				var p := chunk_path(k, t)
				if ResourceLoader.exists(p) and ResourceLoader.load_threaded_get_status(p) == ResourceLoader.THREAD_LOAD_IN_PROGRESS: loaded = false
			if loaded or see or now: chunk_show(k)   # на экране ждать нельзя: догружаем сразу
		elif c.st == 2 and not r.intersects(v.grow(CH_DROP)):
			c.s.texture = null; c.m.set_shader_parameter("depth_tex", null); c.m.set_shader_parameter("floor_tex", null); c.s.visible = false; c.st = 0
func chunk_show(k: Vector2i) -> void:
	var c: Dictionary = chunks[k]; var tx := {}
	for t in ["c", "d", "f"]:
		var p := chunk_path(k, t)
		if ResourceLoader.exists(p): tx[t] = ResourceLoader.load_threaded_get(p)
	c.s.texture = tx.get("c"); c.m.set_shader_parameter("depth_tex", tx.get("d")); c.m.set_shader_parameter("floor_tex", tx.get("f"))
	c.m.set_shader_parameter("room_size", Vector2(c.s.texture.get_size()) if c.s.texture else Vector2.ONE); c.s.visible = true; c.st = 2
func unit_chunk(u) -> void:   # персонаж прячется за объектами по глубине квадрата, на котором стоит
	if chunks.is_empty(): return
	var k := Vector2i((u.position / float(info.chunk[0])).floor())
	if u.get_meta("ck", Vector2i(-1, -1)) == k or not chunks.has(k) or chunks[k].st != 2: return
	u.set_meta("ck", k); var c: Dictionary = chunks[k]
	u.mat.set_shader_parameter("depth_tex", c.m.get_shader_parameter("depth_tex")); u.mat.set_shader_parameter("room_size", c.m.get_shader_parameter("room_size")); u.mat.set_shader_parameter("origin", c.s.position)
func _xray() -> void:   # окна прозрачности вокруг героев (и проводника): объекты перед ними просвечивают
	var hs: Array = []
	if state == "play":
		for u in heroes + ([guest] if guest and is_instance_valid(guest) else []):
			if hs.size() < 6 and not u.dead: hs.append(Vector4(u.position.x, u.position.y, (u.p.x + u.p.y) * 0.61237, 0))
	while hs.size() < 6: hs.append(Vector4.ZERO)
	var n := 0
	for q in hs: n += int(q != Vector4.ZERO)
	bg_mat.set_shader_parameter("hs", hs); bg_mat.set_shader_parameter("hn", n)
	for k in chunks:
		if chunks[k].st == 2: chunks[k].m.set_shader_parameter("hs", hs); chunks[k].m.set_shader_parameter("hn", n)
	for u in units:
		u.mat.set_shader_parameter("hs", hs); u.mat.set_shader_parameter("hn", n)
func busy() -> bool: return state != "play" or ui.active() or switching
func fighting() -> bool: return phase == "wave"
# ---------------- ускорение ботов: за один кадр BOT_FAST шагов симуляции по 0.05 с (по умолчанию 1000), BOT_SLOW=1 - как раньше.
# Таймеры движка (later, интерфейс) ускоряются так же через Engine.time_scale. Снимок (shot) прерывает пачку шагов и пишется в начале следующего кадра.
var fast_n := 0
var shot_q: Array = []
func _process(dt: float) -> void:
	if fast_n <= 0:
		_frame(dt, true); return
	for q in shot_q: get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shot_dir, q[0], q[1]])
	shot_q.clear()
	var real := dt / maxf(Engine.time_scale, 0.001)
	var t0 := Time.get_ticks_usec(); var k := 0
	while k < fast_n and shot_q.is_empty() and Time.get_ticks_usec() - t0 < 250000:   # не дольше 0.25 с реального времени на кадр
		_frame(0.05, false); k += 1
	_frame(0.0, true)
	Engine.time_scale = clampf(k * 0.05 / maxf(real, 0.001), 1.0, 4000.0)
func _frame(dt: float, draw: bool) -> void:
	dt = minf(dt, 0.05); tm += dt; bg.frame = int(tm * 8) % (bg.hframes * bg.vframes)
	if room_anim: room_anim.frame = int(tm * 6) % room_anim.vframes
	if camp_fire: camp_fire.frame = int(tm * 9) % 6
	bg.visible = state == "play"
	chunk_step(); _xray(); _ovl_xray(dt)
	if dev_forest and state == "menu":
		dev_forest = false; continue_game(); clear_field(); flags.solo = true; retry = enter_solo; enter_solo()
		if dev_at != null: place(dev_at, Vector2(0, -1)); cam.position = w2s(heroes[lead].p)
	if bot: _bot(dt)
	if ui.paused: return
	if state == "play" and not switching: rite_tick(dt); seal_tick(dt)
	if state == "play" and heroes.size() > 0:
		var b := busy()
		if not b: _sim(dt)
		for u in units.duplicate():
			if b: u.moving = false
			u.tick(dt)
			if u.dead and u.dieT > 0.35:
				if u.key in ["cultist", "cultmage", "cultpriest"]: corpses.append({"k": u.key, "p": u.p, "f": randi() % 4, "a": PI / 2 * (1 if randf() < 0.5 else -1)})
				if corpses.size() > 60: corpses.pop_front()
				kill_node(u)
		var tgt: Vector2 = cam_to if cam_to != null else w2s(heroes[lead].p) + Vector2(0, -10)
		if AMB.has(room) and not room.begins_with("house"): tgt = tgt.clamp(Vector2(240, 135), Vector2(info.w - 240, info.h - 135))
		cam.position = cam.position.lerp(tgt, 1.0 - exp(-dt * 5)); shake = maxf(0, shake - dt * 13)
		cam.offset = Vector2(randf_range(-shake, shake), randf_range(-shake, shake)).round()
	if state == "play" and not ui.paused: _coins(dt)
	if state == "play" and heroes.size() > 0 and not busy(): _steps(dt)
	if bot and OS.get_environment("BOT_PERF") != "" and int(tm * 2) != int((tm - dt) * 2): print("PERF fps=%d proc=%.1fms" % [Engine.get_frames_per_second(), Performance.get_monitor(Performance.TIME_PROCESS) * 1000])
	_parts(dt)
	if draw: _lights(); fx.queue_redraw(); ground.queue_redraw()
func foes(team: int) -> Array: return units.filter(func(u): return u.team != team and not u.dead and not u.down and not u.sleep)
func nearest(u, r: float, skip_boss := false):
	var best = null; var bd := r
	for e in units:
		if e.team == u.team or e.dead or e.down or e.sleep or (skip_boss and e.inf): continue
		var d: float = e.p.distance_to(u.p)
		if d < bd: bd = d; best = e
	return best
const SWAMP_SLOW := 0.5   # в болоте (поверхность 3 в лесу) все идут вдвое медленнее
func move(u, v: Vector2, dt: float) -> void:
	if room == "forest" and not u.ghost and surface(u.p) == 3: v *= SWAMP_SLOW
	var d: Vector2 = v * dt; var n := maxi(1, int(d.length() / 2.0) + 1); d /= n
	var B := bodies(u)
	for i in n:
		if can_step(u, u.p + d, B): u.p += d
		elif can_step(u, u.p + Vector2(d.x, 0), B): u.p.x += d.x
		elif can_step(u, u.p + Vector2(0, d.y), B): u.p.y += d.y
		else:   # упёрся в персонажа: обходим его по касательной
			for o in B:
				if o.p.distance_to(u.p) < BODY_R * 2 + 3:
					var t: Vector2 = (u.p - o.p).orthogonal().normalized() * d.length()
					if t.dot(d) < 0: t = -t
					if can_step(u, u.p + t, B): u.p += t
					break
# ---------------- тела персонажей: герои не проходят сквозь мирных NPC, а NPC - сквозь героев
const BODY_R := 9.0   # радиус тела на полу (два персонажа не ближе 2*BODY_R)
func bodies(u) -> Array:   # кто мешает пройти юниту u
	if u.ghost or u.dead or u.down: return []
	if u.hero: return units.filter(func(o): return o.sleep and not o.ghost and not o.dead and o != u)
	if u.sleep: return heroes.filter(func(o): return not o.dead and not o.down and o != u)
	return []
func can_step(u, q: Vector2, B: Array) -> bool:
	if not free_at(q): return false
	for o in B:
		var r: float = q.distance_to(o.p)
		if r < BODY_R * 2 and r < u.p.distance_to(o.p): return false   # отходить от тела можно, приближаться - нет
	return true
func clear_line(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) / 4) + 1
	for i in n + 1:
		if not free_at(a.lerp(b, float(i) / n)): return false
	return true
func walk_to(u, q: Vector2, dt: float, k := 1.0) -> void:
	var t := q
	u.path_t -= dt
	if u.path_t <= 0:
		u.path_t = randf_range(0.3, 0.5)
		if clear_line(u.p, q): u.path = []
		elif u.path.size() > 2 and u.get_meta("pgoal", Vector2.INF).distance_to(q) < 30 and (Vector2(u.path[0]) * 3).distance_to(u.p) < 40: pass   # цель почти не сдвинулась - старый маршрут годится (A* на огромной сетке леса дорогой)
		else:
			u.set_meta("pgoal", q)
			var lim := Vector2i(walk.get_width() - 1, walk.get_height() - 1); var a := near_free(u.p); var b := near_free(q)
			u.path = Array(astar.get_id_path(Vector2i(a / 3).clamp(Vector2i.ZERO, lim), Vector2i(b / 3).clamp(Vector2i.ZERO, lim), true))
	while u.path.size() > 0 and (Vector2(u.path[0]) * 3 + Vector2(1.5, 1.5)).distance_to(u.p) < 5: u.path.pop_front()
	if u.path.size() > 0: t = Vector2(u.path[mini(1, u.path.size() - 1)]) * 3 + Vector2(1.5, 1.5)
	var d: Vector2 = t - u.p
	if d.length() > 1.5:
		var dir := d.normalized(); var sep := Vector2.ZERO
		for o in units:
			if o != u and not o.dead and absf(o.p.x - u.p.x) < 12 and absf(o.p.y - u.p.y) < 12 and o.p != u.p: sep += (u.p - o.p).normalized() * 0.4
		move(u, (dir + sep).limit_length(1.2) * minf(u.spd * k, d.length() / dt), dt); u.face = dir; u.moving = true
func auto_aim(u) -> Vector2:
	kb_aim = true; var e = nearest(u, maxf(C[u.key].r * 1.3, 60))
	aim = (e.p - u.p).normalized() if e else u.face
	return aim
func input_dir() -> Vector2:
	var i := Vector2(int(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - int(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)), int(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - int(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
	if i == Vector2.ZERO: return i
	return (Vector2(1, -1) * i.x * 0.7071 + Vector2(1, 1) * i.y * 0.9).normalized()
func party() -> float:
	var a := 0.0; var b := 0.0
	for h in heroes: a += h.hp if not h.down else 0.0; b += h.maxhp
	return a / b
func _sim(dt: float) -> void:
	phase_t += dt; talk_cd = maxf(0, talk_cd - dt)
	if phase == "dark" and heroes[lead].p.x > 4.0 * T: slam(); return
	if phase == "vent" and vent_i < VENT_G.size() and heroes[lead].p.x > (VENT_G[vent_i] - 0.7) * T: vent_check(); return
	if vod != null and is_instance_valid(vod) and not flags.has("vod_ok") and phase == "room": vod_ai(dt)
	for q in points:
		if q.has("u") and is_instance_valid(q.u): q.p = q.u.p
	if heroes[lead].down: cycle()
	var h = heroes[lead]
	if not bot and not kb_aim: aim = (s2w(get_global_mouse_position() + Vector2(0, 8)) - h.p).normalized()
	for u in units.duplicate():
		u.moving = false
		if u.dead or u.down: continue
		if u.kb.length() > 2: move(u, u.kb, dt); u.kb = u.kb.lerp(Vector2.ZERO, minf(1, dt * 9))
		if u.dash > 0: u.dash -= dt; move(u, u.dashv, dt); u.moving = true; continue
		if u.life > 0:
			u.life -= dt
			if u.life <= 0: u.dead = true; continue
		if u.sleep: npc_ai(u, dt); continue
		if u.stun > 0: continue
		if u.hero and lock: continue   # к героям подходит NPC: стоят на месте
		if u == h:
			var d := input_dir() if not bot else bot_move(u, dt)
			if d != Vector2.ZERO:
				move(u, d * u.spd * (1.3 if u.rage > 0 else 1.0), dt); u.moving = true
				if u.attack_t <= 0: u.face = d
				lead_dir = lead_dir.lerp(d, minf(1, dt * 4)).normalized() if lead_dir.dot(d) > -0.95 else d
			if not bot and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT): attack(u, aim)
			elif Input.is_physical_key_pressed(KEY_J): attack(u, auto_aim(u))
		elif u.hero: follower(u, dt)
		elif u == dwarf: dwarf_ai(u, dt)
		else: soldier(u, dt)
	_projs(dt); _meteors(dt)
	if spawnq.size() > 0 and foes(0).size() <= 1:   # следующий отряд, когда от прошлого почти никого не осталось
		spawn_t -= dt
		if spawn_t <= 0: spawn_t = 3.0; squad(spawnq.pop_front())
	if phase == "wave" and spawnq.is_empty() and foes(0).is_empty(): battle_done()
	if heroes.all(func(q): return q.down) and not restarting and phase != "cut" and flags.get("inv", []).has("elixir"):   # Элексир возрождения из аукциона
		flags.inv.erase("elixir"); revive_all(); ui.toast("ЭЛЕКСИР ВОЗРОЖДЕНИЯ!"); snd("ok"); burst(heroes[lead].p, Color("45e06a"), 30)
	if heroes.all(func(q): return q.down) and not restarting and phase != "cut":
		restarting = true; ui.toast("ПАРТИЯ ПАЛА. ЕЩЁ РАЗ")
		later(2.0, func(): go(retry))
func npc_ai(u, dt: float) -> void:
	if u.chase.is_valid():
		var h = heroes[lead]
		lock = true; cam_to = w2s(u.p) + Vector2(0, -10)
		if u.p.distance_to(h.p) < 26: u.face = (h.p - u.p).normalized(); h.face = -u.face; lock = false; cam_to = null; u.chase.call()
		else: walk_to(u, h.p, dt)
		return
	if u.patrol.size() < 2: return
	u.ti -= dt
	if u.ti > 0: return
	var q: Vector2 = near_free(u.patrol[u.pi] * T)
	if u.p.distance_to(q) < 9: u.pi = (u.pi + 1) % u.patrol.size(); u.ti = randf_range(1.0, 3.0)
	else: walk_to(u, q, dt)
func follower(u, dt: float) -> void:
	if u.wait: return
	var h = heroes[lead]; var rng: float = C[u.key].r
	var e = nearest(u, rng if rng > 60 else 62.0)
	var q := h.p + slot(heroes.find(u)) if not h.down else u.p as Vector2
	if room == "vent" and not h.down:   # в вентиляции цепочкой: каждый ползёт за тем, кто впереди, вдоль короба
		var line := heroes.filter(func(o): return o != h and not o.down and not o.dead); var k := line.find(u)
		var ahead = h if k <= 0 else line[k - 1]
		q = Vector2(ahead.p.x - VENT_GAP, VENT_Y * T)
		if absf(u.p.x - q.x) > 4 or absf(u.p.y - q.y) > 6: walk_to(u, q, dt, 1.0 if u.p.distance_to(q) < 30 else 1.3)
		return
	if phase in ["ambush", "stumble", "dwarf"]: e = null   # призрака оружием не взять
	if e and e.has_meta("rite"): e = null   # культистов в трансе спутники сами не трогают: сорвать обряд решает игрок
	if e:
		var d: float = u.p.distance_to(e.p)
		if rng < 60 and d > rng * 0.8: walk_to(u, e.p, dt)
		elif u.p.distance_to(q) > 46: walk_to(u, q, dt, 1.15)
		if d < rng and (rng < 60 or clear_line(u.p, e.p)): u.face = (e.p - u.p).normalized(); attack(u, u.face, 1.9)
		if randf() < dt * 0.6:
			if u.mem > 1 and u.cds[1] <= 0 and foes(0).size() > 3: skill(u, 1, u.face)
			elif u.mem > 0 and u.cds[0] <= 0: skill(u, 0, u.face)
	else:
		if not free_at(q): q = h.p
		var d: float = u.p.distance_to(q)
		if d > 7: walk_to(u, q, dt, 1.0 if d < 40 else 1.35)
func soldier(u, dt: float) -> void:
	if u == guest:   # проводник идёт впереди по точкам пути (guide) и ждёт отставших
		var tg = null
		if guide.size() > 0:
			tg = guide[0] * T
			if u.p.distance_to(tg) < 30: guide.pop_front(); return
		elif points.size() > 0: tg = points[0].p
		if tg != null and u.p.distance_to(heroes[lead].p) < 150 and u.p.distance_to(tg) > 24: walk_to(u, tg, dt)
		elif tg != null: u.face = (heroes[lead].p - u.p).normalized()
		return
	var c: Dictionary = lv(C.get(u.key, C.skeleton), hl(u))
	if u.has_meta("rite"): rite_idle(u, dt); return
	var e = nearest(u, 420.0, u.team == 0)
	if not e:
		if u.team == 0 and not heroes[lead].down and u.p.distance_to(heroes[lead].p) > 40: walk_to(u, heroes[lead].p, dt, 1.1)
		return
	if u.team == 1 and u.key == "cultpriest": priest_ai(u, dt); return
	if u.team == 1 and u.key == "cultist" and u.grp >= 0: cultist_ai(u, dt); return
	var d: float = u.p.distance_to(e.p)
	if u.key == "cultmage" and d > 26:
		if d > 130 or not clear_line(u.p, e.p): walk_to(u, e.p, dt)
		elif u.cd <= 0: u.face = (e.p - u.p).normalized(); u.cd = 1.6 * randf_range(0.9, 1.3); u.play_attack(); snd("bolt", -4, 0.7); shoot(u, u.face, "hex", 0, 120.0, false, lv(C.cultmage.spell, hl(u)))
		return
	if d > c.r * 0.85 + (8 if e.boss else 0): walk_to(u, e.p, dt)
	elif u.cd <= 0:
		u.face = (e.p - u.p).normalized(); u.cd = c.cd * randf_range(1.0, 1.4); u.play_attack(); snd("swing", -8); slash(u.p + u.face * 8, u.face); strike(c, e, u.face * 60)
# ---------------- тактика культистов: отряд жреца действует сообща
func gfocus(u):   # общая цель отряда: раненый или отбившийся от своих герой ближе к жрецу
	var G = groups.get(u.grp)
	if G == null: return nearest(u, 420.0)
	var f = G.focus
	if f == null or not is_instance_valid(f) or f.down or f.dead or tm > G.t:
		var src = G.pr if is_instance_valid(G.pr) and not G.pr.dead else u
		var best = null; var bs := 1e9
		for h in foes(1):
			var sc: float = h.p.distance_to(src.p) + h.hp / h.maxhp * 90.0
			for o in foes(1):
				if o != h and o.p.distance_to(h.p) < 50: sc += 25.0
			if sc < bs: bs = sc; best = h
		if best != f and best != null and f != null: shout(u, "ВСЕ НА %s!" % Story.NAMES.get(best.key, "НЕГО").to_upper())
		if best != f:   # смена цели: отряду нужно мгновение, чтобы перестроиться
			for m in units:
				if m.grp == u.grp and not m.dead and m.key == "cultist": m.react = maxf(m.react, randf_range(0.3, 0.6))
		G.focus = best; G.t = tm + 3.5; f = best
	return f
func shout(u, s: String) -> void:   # переклички отряда видны над головами
	var G = groups.get(u.grp, {})
	if tm < float(G.get("sh", 0.0)): return
	G.sh = tm + 2.2; nums.append({"p": w2s(u.p) + Vector2(0, -48), "t": 1.1, "s": s, "c": Color("ff9a5a")})
func strikers(g: int, e) -> int:
	var n := 0
	for m in units:
		if m.grp == g and not m.dead and m.st == "strike": n += 1
	return n
func cultist_ai(u, dt: float) -> void:
	var e = gfocus(u)
	if e == null: return
	var G: Dictionary = groups.get(u.grp, {}); var pr = G.get("pr")
	var pr_ok: bool = pr != null and is_instance_valid(pr) and not pr.dead
	if not pr_ok and not G.get("fallen", false): G.fallen = true; shout(u, "ЖРЕЦ ПАЛ! РЕЖЬ ИХ!")
	var k := 1.15 if G.get("fallen", false) else 1.0   # без жреца в ярости: быстрее, но без лечения
	var d: float = u.p.distance_to(e.p); var to_e: Vector2 = (e.p - u.p).normalized()
	if pr_ok and u.hp < u.maxhp * 0.3 and u.st != "mend" and u.ti <= 0: u.st = "mend"; u.st_t = 3.5; shout(u, "ПРИКРОЙТЕ!")
	if u.react > 0: u.face = to_e; return   # задержка реакции: замешкался, прежде чем действовать
	match u.st:
		"mend":   # раненый уходит за спину жреца и ждёт лечения
			if u.st_t <= 0 or not pr_ok or u.hp >= u.maxhp * 0.6: u.st = "circle"; return
			walk_to(u, pr.p + (pr.p - e.p).normalized() * 26, dt, 1.15)
		"back":   # отскок после удара
			move(u, -to_e * u.spd * 1.3, dt); u.moving = true; u.face = to_e
			if u.st_t <= 0: u.st = "circle"; u.st_t = randf_range(0.5, 1.3)
		"strike":
			if u.ti > 0:   # замах: удар приходит через долю секунды, от него можно уйти рывком
				u.ti -= dt; u.face = to_e
				if u.ti <= 0:
					u.play_attack(); snd("swing", -6); slash(u.p + u.face * 8, u.face)
					if d < C.cultist.r + 6:
						var back: bool = e.face.dot(-to_e) < -0.25   # бьющий стоит за спиной цели
						if back: nums.append({"p": w2s(e.p) + Vector2(0, -46), "t": 0.8, "s": "СО СПИНЫ", "c": Color("ff5a3a")})
						strike(lv(C.cultist, u.lvl), e, u.face * 70, 1.6 if back else 1.0)
					u.cd = C.cultist.cd * randf_range(1.0, 1.3); u.st = "back"; u.st_t = randf_range(0.45, 0.75)
				return
			if u.st_t <= 0 and d > 60: u.st = "circle"; return
			if d > 40 and d < 95 and u.dash_cd <= 0:   # фанатичный выпад: рывок до 2 клеток, перезарядка 5 с
				u.dash = 0.22; u.dashv = to_e * minf(400.0, (d - 18) / 0.22); u.dash_cd = 5.0; snd("swing", -4, 0.8); burst(u.p, Color("2c1a1a"), 6); return
			if d > C.cultist.r * 0.8: walk_to(u, e.p, dt, 1.4 * k)
			else: u.ti = 0.3; u.tele = 0.3; u.face = to_e
		_:   # обход: каждый занимает свой угол, по возможности за спиной цели
			var base: float = (-e.face).angle() if e.face.length() > 0.1 else (u.p - e.p).angle()
			var q: Vector2 = e.p + Vector2.from_angle(base + u.slot_a) * 54.0
			if not free_at(q): q = e.p + (u.p - e.p).normalized() * 54.0
			if u.p.distance_to(q) > 6: walk_to(u, q, dt, 1.15 * k)
			u.face = to_e
			var n := strikers(u.grp, e)
			if u.cd <= 0 and u.st_t <= 0 and n < 2 and (u.p.distance_to(q) < 16 or randf() < dt * 0.3):
				u.st = "strike"; u.st_t = 2.5; u.react = randf_range(0.15, 0.35)
				if n == 0: shout(u, ["ЗАХОДИ СЗАДИ!", "ОБХОДИ!", "ДАВИ!", "СЕЙЧАС!"].pick_random())
func priest_ai(u, dt: float) -> void:   # жрец: мини-босс, держится позади, бьёт порчей, уходит рывком, отступает лечиться
	var e = gfocus(u)
	if e == null: return
	var nr = nearest(u, 420.0)
	var dn: float = u.p.distance_to(nr.p) if nr else 999.0
	var away: Vector2 = (u.p - nr.p).normalized() if nr else Vector2.ZERO
	u.near_t = u.near_t + get_process_delta_time() if dn < 40 else 0.0
	if dn < 40 and u.dash_cd <= 0 and u.near_t > 0.45:   # рывок прочь (с задержкой реакции), на старом месте вспышка порчи
		var c: Vector2 = u.p; var dir := away.rotated(randf_range(-0.8, 0.8))
		u.dash = 0.28; u.dashv = dir * 380; u.inv = 0.3; snd("swing", 0, 0.6); burst(c, Color("2c1a1a"), 14)
		u.dash_cd = 6.0; aoe(c, 34, roll(dice_l(u.lvl), 6, mod_l(u.lvl)), 1, 0.5, Color("ff3a28")); return
	if u.st == "mend":   # читает молитву: лечит себя и свой отряд
		u.face = (e.p - u.p).normalized(); u.tele = 0.1
		if randf() < dt * 14: part(u.p + Vector2.from_angle(randf() * TAU) * randf_range(6, 24), Vector2.ZERO, 0.5, Color("ff5a3a"), 4.0, 30.0)
		if u.st_t <= 0:
			u.st = ""; aoe_fx(u.p, 90, Color("ff5a3a")); snd("ok", -4, 0.6); heal(u, 2 * roll(2 * dice_l(u.lvl), 6, mod_l(u.lvl)))   # тёмное исцеление: +2nк6+M отряду, себе вдвое
			for m in units:
				if m != u and m.grp == u.grp and not m.dead and m.p.distance_to(u.p) < 110: heal(m, roll(2 * dice_l(u.lvl), 6, mod_l(u.lvl)))
		return
	if u.st == "flee":   # отступление перед лечением
		walk_to(u, u.p + away * 60, dt, 1.4)
		if u.st_t <= 0: u.st = "mend"; u.st_t = 1.8; ring(u.p, 90, Color("ff5a3a"), 1.8)
		return
	if u.hp < u.maxhp * 0.4 and u.heal_cd <= 0: u.st = "flee"; u.st_t = 1.4; u.heal_cd = 14.0; shout(u, "ЗАЩИЩАЙТЕ ЖРЕЦА!"); return
	var de: float = u.p.distance_to(e.p)
	if dn < 85: walk_to(u, u.p + away * 40, dt, 0.95)
	elif de > 170 or not clear_line(u.p, e.p): walk_to(u, e.p, dt)
	u.face = (e.p - u.p).normalized()
	if u.cd <= 0 and de < 200 and clear_line(u.p, e.p):   # залп из трёх сгустков порчи
		u.cd = 2.4 * randf_range(0.9, 1.2); u.play_attack(); snd("bolt", -3, 0.6)
		for k in 3: shoot(u, u.face.rotated((k - 1) * 0.2), "hex", 0, 135.0, false, lv(C.cultpriest.spell, u.lvl))
func attack(u, dir: Vector2, slow := 1.0) -> void:
	if u.cd > 0: return
	var c: Dictionary = lv(C[u.key], hl(u)); u.cd = c.cd * slow * (0.714 if u.rage > 0 else 1.0); u.face = dir; u.play_attack()
	if c.proj != "": snd("bolt" if c.proj != "arrow" else "swing", -5); shoot(u, dir, c.proj, 0, 230.0, false, c); return
	snd("swing", -3); slash(u.p + dir * 8, dir)
	for e in foes(u.team):
		var d: Vector2 = e.p - u.p
		if d.length() < c.r + (12 if e.boss else 0) and (d.length() < 12 or dir.dot(d.normalized()) > 0.2): strike(c, e, dir * 80, 1.4 if u.rage > 0 else 1.0)
func dice(n: int, d: int, b: int) -> int:
	var s := b
	for i in n: s += randi_range(1, d)
	return s
func strike(c: Dictionary, e, kb: Vector2, mul := 1.0) -> void:   # 1к20 + бонус против класса брони
	if e.dead or e.down or e.inv > 0: return
	if e.ghost: hurt(e, 0, kb); return
	var r := randi_range(1, 20)
	if r == 1 or (r < 20 and r + int(c.atk) < e.ac):
		nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -34), "t": 0.5, "s": "МИМО", "c": Color("958aa6")}); return
	if r == 20: nums.append({"p": w2s(e.p) + Vector2(0, -44), "t": 0.8, "s": "КРИТ", "c": Color("ffd94a")})
	hurt(e, dice(c.n * (2 if r == 20 else 1), c.d, c.b) * mul, kb)
func shoot(u, dir: Vector2, k: String, dmg: float, sp: float, pierce := false, st = null) -> void: projs.append({"p": u.p + dir * 8, "v": dir * sp, "k": k, "d": dmg, "t": 1.4, "team": u.team, "pierce": pierce, "hit": [], "st": st})
func _projs(dt: float) -> void:
	for q in projs.duplicate():
		q.p += q.v * dt; q.t -= dt
		if randf() < 0.5: part(q.p, Vector2.ZERO, 0.25, pcol(q.k), 11.0)
		if q.t <= 0 or not free_at(q.p): projs.erase(q); burst(q.p, pcol(q.k), 4); continue
		for e in foes(q.team):
			if e.p.distance_to(q.p) < (16 if e.boss else 10) and not q.hit.has(e):
				q.hit.append(e)
				if q.st != null: strike(q.st, e, q.v.normalized() * 50)
				else: hurt(e, q.d, q.v.normalized() * 50)
				if not q.pierce: projs.erase(q); break
func _meteors(dt: float) -> void:
	for m in meteors.duplicate():
		m.t -= dt
		if m.t <= 0:
			meteors.erase(m); booms.append({"p": m.p, "t": 0.35, "c": m.c}); shake = maxf(shake, 3); snd("boom", -6); burst(m.p, m.c, 18)
			for z in units:
				if not z.dead and not z.down and not z.sleep and not z.inf and z.team != m.team and z.p.distance_to(m.p) < m.r: hurt(z, m.d, (z.p - m.p).normalized() * 120)
func pcol(k: String) -> Color: return {"fish": Color("9fc8d8"), "bolt": Color("52a8ff"), "arrow": Color("e8d8a0"), "soul": Color("45e06a"), "ghost": Color("8fdcff"), "knife": Color("d3dee0"), "hex": Color("ff3a28")}.get(k, Color.WHITE)
func gore(q: Vector2, n: int) -> void:
	for i in n: blood.append({"p": w2s(q) + Vector2(randf_range(-9, 9), randf_range(-5, 5)), "c": Color("6b1522") if randf() < 0.6 else Color("47101d")})
	while blood.size() > 900: blood.pop_front()
func hurt(e, dmg: float, kb: Vector2) -> void:
	if e.dead or e.down or e.inv > 0: return
	if e.ghost:
		nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -28), "t": 0.6, "s": "НАСКВОЗЬ", "c": Color("93d8e4")}); burst(e.p, Color("93d8e4"), 4); return
	if e == guest: dmg *= 0.25
	if e.has_meta("rite"): rite_wake()
	if e.mark > 0: dmg *= 1.5   # метка проклятия
	e.flash = 0.18 if e.boss else 0.8; e.kb = kb * (0.0 if e.boss else 1.0); snd("hit", -8)
	nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -34), "t": 0.6, "s": str(int(round(dmg))) if not e.inf else "0", "c": Color("ffe274") if e.team == 1 else Color("ff6a50")})
	if e.inf: return
	e.hp -= dmg
	if e.key in ["skeleton", "wraith", "boss"]: burst(e.p, Color("dcc795"), 3)
	else: burst(e.p, Color("a01822"), 4); gore(e.p, 3)
	if e.hp <= 0:
		if e.hero and e.rage > 0: e.hp = 1; return
		e.hp = 0
		if e.hero: e.down = true; fell = true; ui.toast("%s без сознания" % Story.NAMES[e.key])
		elif e == guest: e.hp = e.maxhp
		else:
			e.dead = true
			if e.team == 1: kills += 1; gain(XP_KILL.get(e.key, 0)); loot(e)
			if rite_units.has(e): rite_killed()
			if e.key in ["skeleton", "wraith", "boss"]: burst(e.p, Color("b25cff"), 12)
			else: gore(e.p, 12)
func heal(u, v: float) -> void:
	u.hp = minf(u.maxhp, u.hp + v); burst(u.p, Color("ffe274"), 8); nums.append({"p": w2s(u.p) + Vector2(0, -34), "t": 0.8, "s": "+%d" % int(v), "c": Color("7dff7a")})
func aoe_fx(c: Vector2, r: float, col: Color) -> void: ring(c, r, col); burst(c, col, 20); booms.append({"p": c, "t": 0.35, "c": col})
func aoe(c: Vector2, r: float, dmg: float, team: int, st := 0.0, col := Color.WHITE) -> void:
	aoe_fx(c, r, col)
	for e in foes(team):
		if e.p.distance_to(c) < r + (8 if e.boss else 0):
			var saved: bool = not e.hero and randi_range(1, 20) >= 11   # спасбросок: половина урона и без оглушения
			hurt(e, ceilf(dmg * 0.5) if saved else dmg, (e.p - c).normalized() * 130)
			if not e.boss and not saved: e.stun = maxf(e.stun, st * 0.7)
func skill(u, i: int, dir: Vector2) -> void:   # усиленные атаки: урон и перезарядки по баланс_игры.md, n и M от уровня
	if u.mem <= i or u.cds[i] > 0 or u.down: return
	u.cds[i] = SKCD.get(u.key, [6.0, 18.0])[i]; u.face = dir; u.play_attack(); var col: Color = C[u.key].c; snd("bolt" if i == 0 else "boom", -2, 0.8)
	if u == heroes[lead]: nums.append({"p": w2s(u.p) + Vector2(0, -40), "t": 1.0, "s": Story.SKILLS[u.key][i], "c": col})
	var n := dice_l(level); var M := mod_l(level)
	match [u.key, i]:
		["fighter", 0]: aoe(u.p + dir * 18, 30, roll(n, 8, M), 0, 1.0, col)
		["fighter", 1], ["barbarian", 0]:
			u.dash = 0.3; u.dashv = dir * 400; u.inv = 0.5
			var dm := roll(2 * n, 8, M) if i == 1 else roll(2 * n, 6, M)
			later(0.3, func():
				if is_instance_valid(u): shake = 5; aoe(u.p, 50, dm, 0, 1.0, col))
		["paladin", 0]: shake = 4; aoe(u.p + dir * 16, 44, roll(2 * n, 6, M), 0, 0.6, col)
		["paladin", 1]:
			var c: Vector2 = u.p
			for k in 6:
				later(0.5 * k, func():
					aoe(c, 74, roll(n, 4, 1), 0, 0.0, Color("ffe274"))
					for h in heroes:
						if not h.down and h.p.distance_to(c) < 74: heal(h, roll(n, 4, 1)))
		["barbarian", 1]: u.rage = 6.0; burst(u.p, Color("ee2c24"), 30)
		["rogue", 0]:
			for k in 5: shoot(u, dir.rotated((k - 2) * 0.18), "knife", roll(n, 4, M), 260.0)
		["rogue", 1]:
			var e = nearest(u, 220.0)
			if e: burst(u.p, Color("2c283c"), 20); u.p = near_free(e.p + (e.p - u.p).normalized() * 14); u.inv = 0.8; hurt(e, roll(3 * n, 6, M), Vector2.ZERO); burst(u.p, col, 20)
		["mage", 0]:
			var from: Vector2 = u.p; var hit := []
			for k in 5:
				var bd := 110.0; var b = null
				for e in foes(0):
					if not hit.has(e) and e.p.distance_to(from) < bd: bd = e.p.distance_to(from); b = e
				if b == null: break
				rings.append({"line": [w2s(from) + Vector2(0, -13), w2s(b.p) + Vector2(0, -13)], "t": 0.3, "m": 0.3, "c": Color("a6e4ff")}); hit.append(b)
				var dmg := roll(2 * n, 6, M)
				hurt(b, ceilf(dmg * 0.5) if randi_range(1, 20) >= 11 else dmg, Vector2.ZERO); from = b.p   # каждая цель спасается отдельно
		["mage", 1]:
			shake = 6
			for e in foes(0):
				if e.p.distance_to(u.p) < 260: aoe(e.p, 22, roll(3 * n, 6, M), 0, 0.8, Color("52a8ff"))
		["cleric", 0]:
			ring(u.p, 90, col)
			for h in heroes:
				if not h.down and h.p.distance_to(u.p) < 110: heal(h, roll(2 * n, 6, M))
		["cleric", 1]:
			ring(u.p, 150, col)
			for h in heroes:
				if h.p.distance_to(u.p) > 150: continue
				if h.down: h.down = false; h.hp = h.maxhp * 0.3
				else: heal(h, roll(2 * n, 6, M))
		["ranger", 0]: shoot(u, dir, "arrow", roll(2 * n, 8, M), 340.0, true)
		["ranger", 1]:
			for k in 12: shoot(u, dir.rotated(k * TAU / 12), "arrow", roll(2 * n, 8, M), 240.0, true)
		["necro", 0]:
			for e in foes(0):
				if e.p.distance_to(u.p) < 110: e.mark = 5.0; hurt(e, roll(n, 6, 0), Vector2.ZERO); burst(e.p, col, 8)
		["necro", 1]:
			var L := maxi(1, level - 2)
			for k in 3:
				var z = add_unit("skeleton", 0, u.p + Vector2.from_angle(k * TAU / 3) * 20, {"hp": hp_of("skeleton", L), "lvl": L, "spd": 64.0, "life": 12.0}); burst(z.p, col, 14)
func part(q: Vector2, v: Vector2, t: float, c: Color, z := 10.0, vz := 0.0) -> void: parts.append({"p": q, "v": v, "t": t, "c": c, "z": z, "vz": vz})
func burst(q: Vector2, c: Color, n: int) -> void:
	if parts.size() > 500: return
	for i in n: part(q, Vector2.from_angle(randf() * TAU) * randf_range(8, 56), randf_range(0.25, 0.6), c, randf_range(5, 20), randf_range(0, 60))
func ring(q: Vector2, r: float, c: Color, t := 0.35) -> void: rings.append({"p": q, "r": r, "t": t, "m": t, "c": c})
func slash(q: Vector2, d: Vector2, r := 16.0) -> void: rings.append({"sl": q, "d": d, "r": r, "t": 0.14, "m": 0.14, "c": Color("fff2c8")})
func surface(q: Vector2) -> int:
	if surf == null: return 0
	var x := clampi(int(q.x / 3), 0, surf.get_width() - 1); var y := clampi(int(q.y / 3), 0, surf.get_height() - 1)
	return surf.get_pixel(x, y).r8
func splash(q: Vector2, big: bool) -> void:   # брызги из лужи: капли разлетаются и падают, по воде расходится круг
	var n := 16 if big else 7
	for i in n:
		var a := randf() * TAU; var c := Color(0.62, 0.78, 1.0).lerp(Color.WHITE, randf() * 0.5)
		part(q + Vector2.from_angle(a) * 3, Vector2.from_angle(a) * randf_range(14, 46 if big else 28), randf_range(0.35, 0.7), c, 1.0, randf_range(50, 110 if big else 70))
	ring(q, 12 if big else 8, Color(0.7, 0.85, 1.0, 0.8), 0.45); ring(q, 6, Color(0.8, 0.9, 1.0, 0.6), 0.3)
func _steps(dt: float) -> void:   # звук шагов по поверхности под ведущим героем + брызги из луж у всех героев
	for u in heroes:
		if u.dead or u.down: continue
		var wet: bool = surface(u.p) == 3
		if wet and not u.wet and (u.moving or u.dash > 0): splash(u.p, true)
		u.wet = wet
	var h = heroes[lead]
	if not h.moving or h.dead or h.down or h.dash > 0: step_t = 0.06; return
	var sp: Array = STEP.get(h.key, [1.0, 0.0, 0.3])
	step_t -= dt * (1.3 if h.rage > 0 else 1.0)
	if step_t > 0: return
	step_t += sp[2]; step_i += 1
	var f := surface(h.p); var v: float = sp[1]; var pt: float = sp[0]
	match f:
		1: snd("step_grass", v - 3, pt)
		2: snd("step_parquet", v - 2, pt)
		3:   # лужа: основной плеск и пара мелких капель следом, каждый раз чуть по-разному
			snd("step_puddle", v + 1, pt * randf_range(0.92, 1.08)); splash(h.p, false)
			later(randf_range(0.05, 0.09), func(): snd("step_puddle", v - 9, pt * randf_range(1.3, 1.6)))
			if randf() < 0.6: later(randf_range(0.12, 0.2), func(): snd("step_puddle", v - 13, pt * randf_range(1.6, 2.0)))
		_: snd("step_concrete%d" % (step_i % 4 + 1), v - 1, pt)
func _parts(dt: float) -> void:
	for a in [parts, rings, nums, booms]:
		for q in a.duplicate():
			q.t -= dt
			if q.t <= 0: a.erase(q)
	for q in parts: q.p += q.v * dt; q.vz -= 150 * dt; q.z = maxf(0, q.z + q.vz * dt)
	for q in nums: q.p.y -= 18 * dt
func _lights() -> void:
	var amb := 0.0; var L := []
	if state == "play":
		amb = 0.72 if night else AMB.get(room, 0.3)   # ночь у костра (секретная концовка): число - сила темноты
		var vis := Rect2(cam.position - Vector2(340, 240), Vector2(680, 480))
		if camp_fire: L.append([camp_fire.position + Vector2(48, 58), 96.0 + sin(tm * 11) * 5, 0.95, Color("ff7a2a"), 0.07])
		for f in info.fires:
			var s := w2s(Vector2(f[0], f[1])) + Vector2(0, -f[2] * 0.866)
			if vis.has_point(s): L.append([s + Vector2(0, 16), 88.0 + sin(tm * 11 + f[0]) * 4, 0.9, Color("ff7a2a"), 0.05])
		if heroes.size() > 0: L.append([w2s(heroes[lead].p) + Vector2(0, -8), 92.0, 0.9, Color("ffb060"), 0.02])
		if seal_spr and seal_spr.visible: L.append([seal_spr.position + Vector2(0, 30), 110.0 + sin(tm * 3.0) * 6, 0.9 * seal_a, Color("ff4a2a"), 0.12 * seal_a])   # отсвет печати на скале и земле
		if rite_lit and room == "church":   # свечи круга обряда
			L.append([w2s(RC * T) + Vector2(0, -6), 130.0 + sin(tm * 7) * 6, 0.95, Color("ff5a3a"), 0.12])
			for k in 4: L.append([w2s(RC * T + Vector2.from_angle(k * TAU / 4 + PI / 4) * 2.25 * T) + Vector2(0, -6), 40.0 + sin(tm * 11 + k) * 3, 0.8, Color("ffa040"), 0.06])
		for b in bosses:
			if is_instance_valid(b) and not b.dead: L.append([w2s(b.p) + Vector2(0, -18), 70.0, 0.8, Color("ff3030"), 0.12])
		for b in booms: L.append([w2s(b.p), 100.0, 1.0, b.c, 0.5 * b.t])
		for m in meteors: L.append([w2s(m.p), 34.0, 0.6, m.c, 0.14])
		for p in projs:
			if not p.k in ["arrow", "knife"]: L.append([w2s(p.p) + Vector2(0, -10), 24.0, 0.7, pcol(p.k), 0.07])
		for u in units:
			if L.size() >= MAXL - 6: break
			if u.ghost: L.append([w2s(u.p) + Vector2(0, -10), 46.0, 0.9, Color("55c8ff"), 0.14]); continue
			if not (u.key in NPCS) and u.team == 0 and not u.dead and u != heroes[lead]: L.append([w2s(u.p) + Vector2(0, -8), 42.0, 0.5, Color.BLACK, 0.0])
		for p in points:
			if not p.has("hide"): L.append([w2s(p.p), 30.0, 0.7, pt_col(p), 0.06])
	var arr := PackedVector4Array(); var cols := PackedVector4Array(); arr.resize(MAXL); cols.resize(MAXL)
	var ct := get_viewport().get_canvas_transform(); var n := mini(L.size(), MAXL)
	for i in n:
		var sp: Vector2 = ct * (L[i][0] as Vector2); var c: Color = L[i][3]
		arr[i] = Vector4(sp.x, sp.y, L[i][1], L[i][2]); cols[i] = Vector4(c.r, c.g, c.b, L[i][4])
	for m in [dark_mat, add_mat]: m.set_shader_parameter("lights", arr); m.set_shader_parameter("count", n)
	add_mat.set_shader_parameter("colors", cols); dark_mat.set_shader_parameter("ambient", amb)
func pt_col(q) -> Color: return Color("b25cff") if q.has("mem") else (Color("7dff7a") if q.has("exit") else Color("ffe274"))
func _ell(cv, c: Vector2, r: float, col: Color, w := 1.0) -> void:
	var a := PackedVector2Array()
	for k in 25: a.append(c + Vector2(cos(k * TAU / 24) * r, sin(k * TAU / 24) * r * 0.5))
	cv.draw_polyline(a, col, w)
func _fell(cv, c: Vector2, r: float, col: Color) -> void:
	var a := PackedVector2Array()
	for k in 24: a.append(c + Vector2(cos(k * TAU / 24) * r, sin(k * TAU / 24) * r * 0.5))
	cv.draw_colored_polygon(a, col)
func _draw_ground() -> void:
	if state != "play": return
	for b in blood: ground.draw_rect(Rect2(b.p.floor(), Vector2.ONE), b.c)
	if room.begins_with("house"): ground.draw_texture(tex("cultist_dead"), (w2s(CORPSE * T) - Vector2(38, 30)).round(), Color(0.86, 0.8, 0.84))
	if rite_lit and room == "church":   # восемь свечей вокруг круга
		for k in 8:
			var o := (w2s(RC * T + Vector2.from_angle(k * TAU / 8) * 2.25 * T)).floor()
			ground.draw_rect(Rect2(o + Vector2(-1, -5), Vector2(2, 5)), Color("d8ccae")); ground.draw_rect(Rect2(o + Vector2(-1, -5), Vector2(1, 5)), Color("efe4c8"))
			ground.draw_rect(Rect2(o + Vector2(-1 + int(sin(tm * 13 + k) > 0.6), -8), Vector2(1, 2)), Color("ffd060")); ground.draw_rect(Rect2(o + Vector2(-1, -7), Vector2(2, 1)), Color("ff8a30"))
	for c in corpses:
		ground.draw_set_transform(w2s(c.p) + Vector2(0, -3), c.a, Vector2.ONE); ground.draw_texture_rect_region(tex(c.k), Rect2(-36, -44, 72, 72), Rect2(0, c.f * 72, 72, 72), Color(0.42, 0.36, 0.42)); ground.draw_set_transform(Vector2.ZERO)
	for u in units:
		if not u.dead: _fell(ground, w2s(u.p), 15.0 if u.boss else 9.0, Color(0, 0, 0, 0.4))
	for m in meteors:
		var k: float = 1.0 - m.t / 1.2; var s := w2s(m.p); _ell(ground, s, m.r * 0.707, Color(m.c, 0.4 + 0.4 * k)); _fell(ground, s, m.r * 0.707 * k, Color(m.c, 0.22))
	for q in rings:
		if q.has("ln"):
			var n: Vector2 = q.d.orthogonal() * 15; var a: Vector2 = q.ln; var b: Vector2 = q.ln + q.d * q.len; var al: float = 0.25 + 0.2 * sin(tm * 30)
			ground.draw_colored_polygon(PackedVector2Array([w2s(a + n), w2s(b + n), w2s(b - n), w2s(a - n)]), Color(1, 0.2, 0.2, al)); ground.draw_line(w2s(a + n), w2s(b + n), Color(1, 0.3, 0.3, 0.9)); ground.draw_line(w2s(a - n), w2s(b - n), Color(1, 0.3, 0.3, 0.9))
	if room == "forest" and flags.has("solo") and not seal_seen():   # зона проверки реальности под печатью: еле заметный круг, только по проходимой земле (не поверх скалы и камней)
		var col := Color(0.85, 0.75, 1.0, 0.16 + 0.06 * sin(tm * 2.0))
		for k in range(1, seal_ring.size()):
			if seal_ring[k] != null and seal_ring[k - 1] != null: ground.draw_line(seal_ring[k - 1], seal_ring[k], col, 1.0)
	for q in all_points():
		if q.has("hide"): continue   # невидимая точка: подсказка появляется, только когда герой встал на неё
		var s := w2s(q.p); _ell(ground, s, 9 + sin(tm * 4), Color(pt_col(q), 0.7))
	if heroes.size() > 0 and not heroes[lead].down: _ell(ground, w2s(heroes[lead].p), 9, Color(C[heroes[lead].key].c, 0.9))
func _draw_fx() -> void:
	if state != "play": return
	for q in points:
		if q.has("hide"): continue
		var o := w2s(q.p) + Vector2(0, -20 + sin(tm * 3 + q.p.x) * 2); fx.draw_colored_polygon(PackedVector2Array([o + Vector2(-3, 0), o + Vector2(0, -4), o + Vector2(3, 0), o + Vector2(0, 4)]), pt_col(q))
	if heroes.size() > 0 and not heroes[lead].down:
		var o := (w2s(heroes[lead].p) + Vector2(0, -46 + int(tm * 3) % 2)).round()
		for k in 3: fx.draw_rect(Rect2(o.x - 2 + k, o.y + k, 5 - k * 2, 1), Color("ffd94a"))
	for q in rings:
		var k: float = q.t / q.m
		if q.has("line"): fx.draw_line(q.line[0], q.line[1], Color(q.c, k), 2.0)
		elif q.has("sl"):
			for i in 9: fx.draw_rect(Rect2((w2s(q.sl + q.d.rotated((i - 4) * 0.28) * q.r * (1.2 - k * 0.3)) + Vector2(0, -11)).floor(), Vector2(2, 2)), Color(q.c, minf(1, k * 1.5)))
		elif q.has("r"): _ell(fx, w2s(q.p), q.r * 0.7071 * (1.0 if q.m > 0.5 else 1.0 - k * 0.4), Color(q.c, k if q.m < 0.5 else 0.5 + 0.5 * sin(tm * 30)), 2.0)
	for m in meteors:
		var s := w2s(m.p) + Vector2(0, -m.t * 170); fx.draw_rect(Rect2(s - Vector2(2, 2), Vector2(5, 5)), m.c); fx.draw_rect(Rect2(s - Vector2(1, 1), Vector2(3, 3)), Color("fff2c8"))
	for q in coinfx:   # монетка крутится: то диск, то ребро
		var s := (w2s(q.p) + Vector2(0, -q.z * 0.866 - 3)).floor(); var w: int = [5, 3, 1, 3][int(tm * 12 + q.vz) % 4]
		fx.draw_rect(Rect2(s - Vector2(w / 2 + 1, 3), Vector2(w + 2, 7)), Color("2a160c")); fx.draw_rect(Rect2(s - Vector2(w / 2, 2), Vector2(w, 5)), Color("efc659"))
		fx.draw_rect(Rect2(s - Vector2(w / 2, -2), Vector2(w, 1)), Color("c98a33"))
		if w >= 3: fx.draw_rect(Rect2(s - Vector2(w / 2, 2), Vector2(1, 2)), Color("fff0a8"))
	for q in parts: fx.draw_rect(Rect2((w2s(q.p) + Vector2(0, -q.z * 0.866)).floor(), Vector2.ONE * (2 if q.t > 0.25 else 1)), Color(q.c, minf(1, q.t * 4)))
	for q in projs:
		var s := (w2s(q.p) + Vector2(0, -11)).floor(); var d: Vector2 = w2s(q.p + q.v.normalized() * 7) - w2s(q.p)
		if q.k in ["arrow", "knife"]: fx.draw_line(s - d * 0.7, s + d * 0.7, pcol(q.k), 1.0)
		else: fx.draw_rect(Rect2(s - Vector2(2, 2), Vector2(4, 4)), pcol(q.k)); fx.draw_rect(Rect2(s - Vector2(1, 1), Vector2(2, 2)), Color.WHITE)
	for u in units:
		if u.dead or u.boss or u.sleep or u.hero or u == guest or (u.hp >= u.maxhp and u.key != "cultpriest"): continue
		if u.key == "cultpriest":
			var b := w2s(u.p).round() + Vector2(-12, -40); fx.draw_rect(Rect2(b - Vector2(1, 1), Vector2(26, 4)), Color("0d0912")); fx.draw_rect(Rect2(b, Vector2(24 * u.hp / u.maxhp, 2)), Color("ff7a2a")); continue
		var s := w2s(u.p).round() + Vector2(-6, -35); fx.draw_rect(Rect2(s - Vector2(1, 1), Vector2(14, 3)), Color("0d0912")); fx.draw_rect(Rect2(s, Vector2(12 * u.hp / u.maxhp, 1)), Color("c8403a") if u.team == 1 else Color("5a8a48"))
	for q in nums: fx.draw_string_outline(ui.font, q.p.round() + Vector2(-60, 0), q.s, HORIZONTAL_ALIGNMENT_CENTER, 120, 8, 2, Color("0d0912")); fx.draw_string(ui.font, q.p.round() + Vector2(-60, 0), q.s, HORIZONTAL_ALIGNMENT_CENTER, 120, 8, q.c)
func cur_point():
	if state != "play" or heroes.is_empty(): return null
	var b = null; var bd := 1e9
	for q in all_points():
		var d: float = q.p.distance_to(heroes[lead].p)
		if d < 30.0 and d < bd: bd = d; b = q
	return b
func interact() -> void:
	var q = cur_point()
	if q == null or fighting(): return
	snd("blip")
	if q.has("mem"): points.erase(q)
	q.f.call()
func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseMotion or ev is InputEventMouseButton: kb_aim = false
	if ui.handle(ev): return
	if busy() or lock: return
	var h = heroes[lead]
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_E: interact()
			KEY_Q: skill(h, 1, auto_aim(h) if kb_aim else aim)
			KEY_K: skill(h, 0, auto_aim(h))
			KEY_TAB: cycle()
			KEY_L: ui.notes_open()
			KEY_SPACE: do_dash()
			KEY_Z: use_pocket(0)
			KEY_C: use_pocket(1)
			KEY_1, KEY_2, KEY_3, KEY_4:
				var n: int = ev.physical_keycode - KEY_1
				if n < heroes.size() and not heroes[n].down and not heroes[n].wait: set_lead(n)
	elif ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT: skill(h, 0, aim)
func set_lead(n: int) -> void: lead = n; ui.toast(Story.NAMES[heroes[n].key]); burst(heroes[n].p, Color("ffd94a"), 8)
func cycle() -> void:
	for k in heroes.size():
		var n := (lead + 1 + k) % heroes.size()
		if not heroes[n].down and not heroes[n].wait: set_lead(n); return
const DASH_CD := 1.0   # перезарядка рывка; зелья ускоряют
func do_dash() -> void:
	var h = heroes[lead]
	if h.dash > 0 or h.inv > 0 or h.down or h.dash_cd > 0: return
	var d := input_dir()
	h.dash_cd = DASH_CD; h.dash = 0.15; h.dashv = (d if d != Vector2.ZERO else aim) * 300; h.inv = 0.4; snd("swing", 0, 0.7)

# ================================================================ автоигрок для проверки
func shot(n: String) -> void:
	shot_i += 1
	if fast_n > 0: shot_q.append([shot_i, n]); return   # ускоренный бот: снимок после отрисовки этого кадра
	get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shot_dir, shot_i, n])
func _bot(dt: float) -> void:
	bot_t += dt; bot_stuck += dt
	if phase != last_phase: print("BOT t=%.0f %s/%s kills=%d party=%.2f" % [tm, room, phase, kills, party() if heroes.size() else 1.0]); last_phase = phase
	if bot_t < 0.3: return
	bot_t = 0
	if tm > (float(OS.get_environment("BOT_T")) if OS.get_environment("BOT_T") != "" else 420.0): print("BOT TIMEOUT"); get_tree().quit(1)
	if OS.get_environment("BOT_NOTE4") != "" and room == "forest" and state == "play" and ui.title_l.is_empty():   # тест: невидимая точка в руинах, записка 4, страницы дешифровки
		match note_k:
			0:
				if ui.active(): ui.bot_next(); return
				flags.decoder = true; place(F_NOTE4 + Vector2(1.6, 1.6), Vector2(-1, -1)); note_k = 1; return
			1: shot("ruins_far"); place(F_NOTE4, Vector2(-1, -1)); note_k = 2; return
			2: note_k = 3; return
			3: shot("ruins_spot"); talk_cd = 0.0; note4_look(); note_k = 4; return
			4:
				if ui.dc_on: shot("disc4_p1"); ui.dc_flip(1); note_k = 5
				elif ui.active(): ui.bot_next()
				return
			5: shot("disc4_p2"); ui.dc_flip(-1); note_k = 6; return
			6:
				if ui.active(): ui.bot_next(); return
				note_k = 7; return
			7: ui.notes_open(); ui.notes_cur = 3; note_k = 8; return
			8: shot("notes4"); print("BOT NOTE4 read=%d found=%d" % [notes_read(), notes_found()]); get_tree().quit(0); return
	if OS.get_environment("BOT_NOTE") != "" and room == "forest" and state == "play" and ui.title_l.is_empty():   # тест: записка 3, окно записок, длинная подсказка
		match note_k:
			0:
				if ui.active(): ui.bot_next(); return
				flags.decoder = true; flags.runes = true; flags.grimoire = true
				place(F_GRAVES + Vector2(0.4, 1.4), Vector2(-1, -1)); note_k = 1; return
			1: shot("wagons"); note_k = 2; talk_cd = 0.0; note3_look(); return
			2:
				if ui.active(): ui.bot_next(); return
				ui.objective = "Найдите логово культа. Лес огромен: ищите подсказки, расспросите сову и водяного, загляните в церквушку"
				note_k = 3; return
			3: shot("objective"); ui.notes_open(); note_k = 4; return
			4: shot("notes_3"); ui.notes_cur = 1; note_k = 5; return
			5: shot("notes_grim"); ui.notes_cur = 0; note_k = 6; return
			6: shot("notes_board"); ui.notes_cur = 4; note_k = 7; return
			7: shot("notes_none"); print("BOT NOTES read=%d found=%d achs=%s" % [notes_read(), notes_found(), achs.keys()]); get_tree().quit(0); return
	if OS.get_environment("BOT_NPC") != "" and room == "square" and state == "play" and not ui.active() and ui.title_l.is_empty():   # тест: герой идёт прямо в NPC
		if npc_q.is_empty() and npc_k < 0:
			npc_q = units.filter(func(o): return o.sleep and not o.ghost and o.patrol.is_empty()); npc_q = [0, 5, 11, 14, 20].filter(func(i): return i < npc_q.size()).map(func(i): return npc_q[i]); npc_k = 0; npc_go = -1.0
		if npc_k >= npc_q.size(): print("BOT NPC DONE"); get_tree().quit(0); return
		var o = npc_q[npc_k]; var h = heroes[lead]
		if npc_go < 0:
			var d := Vector2.from_angle(randf() * TAU)
			for r in [60, 50, 70, 80]:
				if free_at(o.p + d * r) and clear_line(o.p + d * r, o.p): break
				d = d.rotated(1.1)
			for j in heroes.size(): heroes[j].p = near_free(o.p + d * 60 + Vector2(j * 30, j * 30)); heroes[j].path = []
			npc_go = 0.0; npc_min = 1e9
		npc_go += 0.3; npc_min = minf(npc_min, h.p.distance_to(o.p))
		if absf(npc_go - 1.5) < 0.01: shot("npc%d_%s" % [npc_k, o.key])
		if npc_go >= 3.0: print("BOT NPC %s min=%.1f (тело %.0f) %s" % [o.key, npc_min, BODY_R * 2, "OK" if npc_min >= BODY_R * 2 - 1 else "СКВОЗЬ"]); npc_k += 1; npc_go = -1.0
		return
	var tp := OS.get_environment("BOT_TP")   # тест: ставить героев по клеткам "x,y;x,y" (по 3 с на точку) и снимать кадр
	if tp != "" and room == "forest" and state == "play":
		var L := tp.split(";"); var k := int((tm - 3.0) / 3.0)
		if k >= 0 and k < L.size():
			var c := L[k].split(","); var at := Vector2(float(c[0]), float(c[1])) * T
			for j in heroes.size(): heroes[j].p = near_free(at + Vector2(j * 14 - 20, j % 2 * 10)); heroes[j].path = []
			cam.position = w2s(heroes[lead].p)
			if fmod(tm - 3.0, 3.0) > 2.4 and fmod(tm - 3.0, 3.0) < 2.75: shot("tp%d" % k); print("BOT TP %d fps=%d vram=%dMB chunks=%d" % [k, Engine.get_frames_per_second(), Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576, chunks.values().filter(func(c): return c.st == 2).size()])
		return
	if int(tm * 3) % 10 < 1: shot("%s_%s" % [room, phase])
	if state == "menu":
		var p := OS.get_environment("BOT_PARTY")
		if p != "": ui.sel = Array(p.split(","))
		shot("menu")
		if OS.get_environment("BOT_CONT") != "": continue_game(); print("BOT continue ", retry.get_method(), " ", party_ids)
		if OS.get_environment("BOT_VENT") != "": make_heroes(ui.sel); clear_field(); retry = enter_vent; enter_vent(); print("BOT vent")   # тест: сразу вентиляция
		elif OS.get_environment("BOT_LAIR") != "": make_heroes(ui.sel); clear_field(); flags.solo = true; retry = enter_gate; enter_gate(); print("BOT lair")   # тест: сразу караульная логова
		elif OS.get_environment("BOT_CH2") != "": make_heroes(ui.sel); clear_field(); flags.solo = true; retry = enter_solo; enter_solo(); print("BOT ch2 forest")   # тест: сразу лес главы 2
		elif OS.get_environment("BOT_CHURCH") != "":   # тест: сразу в церквушке (BOT_NODEC - без дешифровщика); выход - последним
			make_heroes(ui.sel); clear_field(); flags.solo = true; flags.ch2 = true
			if OS.get_environment("BOT_NODEC") == "": flags.decoder = true
			if OS.get_environment("BOT_RITE") != "": flags.rite = "on"; flags.rite_t = 0.0; flags.rite_n = 1; flags.rite_len = float(OS.get_environment("BOT_RITE"))   # тест: обряд уже идёт
			retry = enter_church; enter_church(); points.push_back(points.pop_front()); points.push_front(points.pop_at(2)); print("BOT church")   # гримуар первым
		else: ui.confirm()
	elif ui.title_l.size() > 0:
		if ui.tshown > 400: shot("title")
		ui.tnext()
	elif state == "end":
		if ui.end_t > 2: shot("end"); print("BOT OK time=%.0f" % tm); get_tree().quit(0)
	elif ui.active():
		if ui.talking and (ui.li == 0 or ui.still != ""): shot("talk")
		ui.bot_next()
	elif not busy() and OS.get_environment("KEYTEST") != "" and kt < 5:
		var ks := [KEY_W, KEY_A, KEY_S, KEY_D]
		if kt > 0: key(ks[kt - 1], false); print("KEY ", "WASD"[kt - 1], " screen move ", (w2s(heroes[lead].p) - kp).round())
		kp = w2s(heroes[lead].p)
		if kt < 4: key(ks[kt], true)
		kt += 1
	elif not busy():
		var h = heroes[lead]; var e = nearest(h, 260.0)
		if OS.get_environment("BOT_BARRACKS") != "" and room == "lair_gate" and phase == "room" and points.size() > 1:   # тест: оба уведомления двери казармы
			var b := "bot_b2" if flags.has("barracks_out") else "bot_b1"
			if not flags.has(b):
				flags[b] = true; h.p = near_free(BARRACKS * T + Vector2(20, 0)); talk_cd = 0.0; barracks_door(); print("BOT barracks ", b); later(0.6, func(): shot("barracks_" + b)); return
		if OS.get_environment("BOT_RITE") != "" and room == "church" and rite_units.size() > 0 and not rite_awake and OS.get_environment("BOT_RITE_WAIT") == "":
			var t = rite_units[1]
			if h.p.distance_to(t.p) > 22: h.p = near_free(t.p + (h.p - t.p).normalized() * 18); shot("rite_before")
			attack(h, (t.p - h.p).normalized()); return
		if e and fighting(): aim = (e.p - h.p).normalized(); skill(h, 1, aim); skill(h, 0, aim)
		if phase == "wave" and OS.get_environment("BOT_WIPE") != "" and not flags.has("wiped"):
			flags.wiped = true; print("BOT wipe")
			for z in heroes: hurt(z, 999, Vector2.ZERO)
		if not fighting() and points.size() > 0 and OS.get_environment("BOT_LOOK") != "" and room in ["lair_dining", "lair_armory"]:   # тест: осмотреть всё в столовой и оружейной, выход последним
			if not flags.has("bot_shot_" + room): flags["bot_shot_" + room] = true; shot("room_" + room)
			var want = null
			for q in points:
				if q.has("keep") and not flags.has("bot_seen_" + q.t): want = q; break
			if want == null:
				for q in points:
					if q.has("exit"): want = q; break
			if want != null and bot_goal != want: bot_goal = want; bot_stuck = 0
		if not fighting() and points.size() > 0:
			if bot_goal == null or not points.has(bot_goal):
				bot_goal = points[0]; bot_stuck = 0
			if cur_point() == bot_goal:
				print("BOT -> ", bot_goal.t); var g = bot_goal
				if g.has("keep"): flags["bot_seen_" + g.t] = true
				interact()
				if not g.has("exit") and (not g.has("keep") or OS.get_environment("BOT_DROP") != ""): points.erase(g)
			elif bot_stuck > 70: print("BOT STUCK ", bot_goal.t, h.p / T); h.p = near_free(bot_goal.p); bot_stuck = 0
var kp := Vector2.ZERO
func key(k: int, on: bool) -> void:
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = on; Input.parse_input_event(e)
var note_k := 0
var npc_q: Array = []; var npc_k := -1; var npc_go := -1.0; var npc_min := 0.0
func bot_move(u, dt: float) -> Vector2:
	if npc_k >= 0 and npc_k < npc_q.size() and npc_go >= 0: return (npc_q[npc_k].p - u.p).normalized()   # тест BOT_NPC: давить прямо в NPC
	if OS.get_environment("KEYTEST") != "" and kt <= 4 and not fighting(): return input_dir()
	var e = nearest(u, 500.0)
	if e and fighting():
		var r: float = C[u.key].r
		if u.p.distance_to(e.p) > r * 0.8: walk_to(u, e.p, dt)
		else: attack(u, (e.p - u.p).normalized())
	elif bot_goal != null and points.has(bot_goal): walk_to(u, near_free(bot_goal.p), dt)
	if u.moving: lead_dir = u.face
	return Vector2.ZERO
