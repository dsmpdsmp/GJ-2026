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
	"skeleton": {"hp": 13, "grow": 2.5, "ac": 12, "atk": 5, "n": 1, "d": 6, "b": 3, "cd": 1.0, "r": 22, "proj": ""}}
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
const AMB := {"square": 0.05, "village": 0.26, "house": 0.5, "house_open": 0.4, "auction": 0.42}
const NPCS := ["guard", "clerk", "scout", "boy", "woman", "woman2", "man", "man2", "merchant"]
const ORDER := ["fighter", "paladin", "barbarian", "rogue", "mage", "cleric", "ranger", "necro"]
const SLOTS := [Vector2(-18, -13), Vector2(-18, 13), Vector2(-36, 0), Vector2(-38, -24), Vector2(-38, 24)]
var R_ := {}
var unit_shader: Shader
var texs := {}
var room := ""
var info := {}
var surf: Image = null   # карта поверхностей (клетка 3 ед.): 0 камень, 1 трава, 2 паркет, 3 лужа, 4 земляная тропинка, 5 ковёр, 6 кровь; делает исходники/surfaces.py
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

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("bot="): bot = true; shot_dir = a.substr(4)
	R_ = JSON.parse_string(FileAccess.get_file_as_string("res://assets/rooms.json"))
	unit_shader = load("res://shaders/unit.gdshader")
	for n in ["hit", "swing", "bolt", "boom", "dice", "ok", "fail", "blip", "door", "amb", "step_concrete1", "step_concrete2", "step_concrete3", "step_concrete4", "step_grass", "step_parquet", "step_puddle", "step_dirt", "step_carpet", "step_blood1", "step_blood2", "step_blood3"]: snds[n] = load("res://assets/%s.wav" % n)
	for i in 18:
		var a := AudioStreamPlayer.new(); add_child(a); pl.append(a)
	var amb := AudioStreamPlayer.new(); amb.stream = snds["amb"]; amb.volume_db = -8; add_child(amb); amb.finished.connect(amb.play); amb.play()
	bg = Sprite2D.new(); bg.centered = false; bg.vframes = 6; add_child(bg)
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
	room = n; info = R_[n]; bg.texture = tex(n)
	walk = (load("res://assets/%s_walk.png" % n) as Texture2D).get_image(); lightm = (load("res://assets/%s_light.png" % n) as Texture2D).get_image()
	surf = null
	if ResourceLoader.exists("res://assets/%s_surf.png" % n):
		surf = (load("res://assets/%s_surf.png" % n) as Texture2D).get_image()
		if surf.is_compressed(): surf.decompress()
	if walk.is_compressed(): walk.decompress()
	if lightm.is_compressed(): lightm.decompress()
	astar = AStarGrid2D.new(); astar.region = Rect2i(0, 0, walk.get_width(), walk.get_height()); astar.cell_size = Vector2(3, 3); astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES; astar.update()
	for y in walk.get_height():
		for x in walk.get_width():
			if walk.get_pixel(x, y).r < 0.5: astar.set_point_solid(Vector2i(x, y))
	for u in units: _room_mat(u)
	ped_patches()
var patches: Array = []
func ped_patches() -> void:   # купленный с постамента товар исчезает: поверх фона кладётся заплатка с пустым постаментом
	for p in patches: p.queue_free()
	patches.clear()
	if room != "auction": return
	for i in info.get("patches", []).size():
		if not sold(i): continue
		var p := Sprite2D.new(); p.texture = tex("auction_ped%d" % i); p.centered = false; p.vframes = 6
		var o: Array = info.patches[i]; p.position = Vector2(o[0], o[1]); p.frame = bg.frame; bg.add_child(p); patches.append(p)
func _room_mat(u) -> void:
	u.mat.set_shader_parameter("depth_tex", tex(room + "_depth")); u.mat.set_shader_parameter("room_size", Vector2(info.w, info.h))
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
	guest = null; dwarf = null; boy = null; grav = null; bosses = []; projs.clear(); parts.clear(); rings.clear(); booms.clear(); meteors.clear(); blood.clear(); corpses.clear(); coinfx.clear(); spawnq.clear(); points = []; cam_to = null; kills = 0; restarting = false; lock = false; groups.clear()
	for h in heroes: h.down = false; h.wait = false; h.hp = h.maxhp; h.path = []; h.rage = 0.0; h.stun = 0.0; h.dash = 0.0; h.kb = Vector2.ZERO
func place(at: Vector2, d: Vector2) -> void:
	lead_dir = d.normalized()
	for i in heroes.size():
		var h = heroes[i]; h.p = near_free(at * T + (Vector2.ZERO if i == lead else slot(i))); h.face = d
	cam.position = w2s(heroes[lead].p)
func slot(i: int) -> Vector2:
	var k := i if i < lead else i - 1
	return SLOTS[clampi(k, 0, 4)].rotated(lead_dir.angle())
func set_phase(p: String) -> void:
	phase = p; phase_t = 0.0
	if p == "wave": art_used.clear()

# ================================================================ сюжет
func start_titles() -> void: state = "titles"; ui.titles(Story.TITLES, func(): start_game(ui.sel))
func make_heroes(ids: Array) -> void:
	state = "play"; flags = {}; level = 1; xp = 0; xp_cp = 0; ui.die.set_value(1); ui.xp_shown = 0.0; party_ids = ids.duplicate()
	for k in ids: heroes.append(add_unit(k, 0, Vector2(9, 9) * T, {"hp": hp_of(k, 1), "hero": true, "spd": 82.0, "mem": 1}))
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
	for a in Story.ACHS:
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
	{"id": "p_mana", "n": "Зелье маны", "d": "Магам: 30 сек. рывок, ЛКМ и ПКМ перезаряжаются в 1,7 раза быстрее.", "p": 45, "use": true},
	# артефакты героев (наработки#7/7.2 артефакты): действуют, пока куплены и герой этого класса в партии
	{"id": "f_gauntlet", "n": "Кулак бастиона", "d": "Обычная атака воина отбрасывает врага в 2,5 раза дальше.", "p": 110, "cls": "fighter"},
	{"id": "f_banner", "n": "Знамя полка", "d": "Герои рядом с воином получают +2 к классу брони.", "p": 130, "cls": "fighter"},
	{"id": "p_chalice", "n": "Чаша присяги", "d": "Раз за бой вместо падения паладин полностью исцеляется.", "p": 150, "cls": "paladin"},
	{"id": "p_helm", "n": "Крылатый шлем", "d": "Святой круг паладина (ПКМ-2) шире на 30%.", "p": 110, "cls": "paladin"},
	{"id": "b_axe", "n": "Секира ярости", "d": "В ярости каждый третий удар варвара - двойной урон.", "p": 130, "cls": "barbarian"},
	{"id": "b_horn", "n": "Рог войны", "d": "Когда варвар впадает в ярость, враги рядом оглушены на 2 сек.", "p": 120, "cls": "barbarian"},
	{"id": "r_vial", "n": "Склянка тихой смерти", "d": "3 удара плута подряд по одной цели отравляют её на 4 сек.", "p": 120, "cls": "rogue"},
	{"id": "r_mask", "n": "Кости шулера", "d": "Раз в 30 сек. промах плута сам перебрасывается.", "p": 110, "cls": "rogue"},
	{"id": "m_tome", "n": "Гримуар бурь", "d": "Цепная молния мага бьёт 6 целей вместо 5.", "p": 130, "cls": "mage"},
	{"id": "m_orb", "n": "Хрустальный шар", "d": "Звездопад мага накрывает врагов на треть дальше.", "p": 120, "cls": "mage"},
	{"id": "c_censer", "n": "Кадило очищения", "d": "В бою герои рядом со жрецом лечатся на 1 ОЗ в секунду.", "p": 140, "cls": "cleric"},
	{"id": "c_candle", "n": "Свеча бдения", "d": "Нежить не может подойти к жрецу вплотную.", "p": 110, "cls": "cleric"},
	{"id": "g_compass", "n": "Компас следопыта", "d": "Стрелы следопыта сами доворачивают к ближайшему врагу.", "p": 130, "cls": "ranger"},
	{"id": "g_feather", "n": "Перо сокола", "d": "Стрелы следопыта летят на 25% быстрее.", "p": 100, "cls": "ranger"},
	{"id": "n_phyl", "n": "Филактерия", "d": "Раз за бой павший некромант встаёт с 1/3 ОЗ.", "p": 150, "cls": "necro"},
	{"id": "n_sickle", "n": "Серп жатвы", "d": "Каждый враг, убитый рядом с некромантом, даёт ему щит на 3 ОЗ (до 9).", "p": 120, "cls": "necro"}]
const UNDEAD := ["skeleton", "wraith"]
var art_used := {}   # артефакты «раз за бой»: сбрасываются в начале схватки
var dice_cd := 0.0   # Кости шулера
var censer_t := 0.0  # Кадило: тик лечения
func has_art(u, id: String) -> bool:   # куплен ли артефакт и подходит ли он этому герою
	if u == null or not is_instance_valid(u) or not u.hero or not flags.get("inv", []).has(id): return false
	for it in SHOP:
		if it.id == id: return it.get("cls", "") == u.key
	return false
func art_holder(id: String):   # живой герой, у которого работает артефакт
	for h in heroes:
		if not h.down and not h.dead and has_art(h, id): return h
	return null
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
func enter_village() -> void:
	load_room("village"); set_phase("room")
	if flags.has("dwarf"):
		place(Vector2(5.2, 6.4), Vector2(1, 0.3)); ui.objective = "Осмотрите второй дом или колодец"
		points = [{"p": Vector2(12, 3.45) * T, "t": "Открыть дверь", "f": ambush, "keep": true}, {"p": Vector2(11.5, 9.8) * T, "t": "Заглянуть в колодец", "f": ambush, "keep": true}]
		say(Story.VILLAGE_2)
	else:
		place(Vector2(18.4, 9.4), Vector2(-1, 0)); ui.objective = "Осмотрите уцелевший дом"
		points = [{"p": Vector2(4.4, 6) * T, "t": "Войти в дом", "f": func(): go(enter_house), "exit": true}]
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
	achieve("ambush")
	if not fell: achieve("standing")
	gain(30); retry = enter_after; after_battle(); save_game()
	if bot: print("BOT battle party=%.2f" % party())
func enter_after() -> void:   # продолжение после засады
	load_room("village"); place(Vector2(13.5, 10.5), Vector2(1, 0.3)); after_battle()
func after_battle() -> void:
	set_phase("room"); revive_all(); ui.objective = ""; nos = 0
	for h in heroes: heal(h, h.maxhp * 0.5)
	grav = add_unit("gravsit", 0, Vector2(18.15, 12.75) * T, {"hp": 60.0, "sleep": true, "spd": 30.0}); grav.face = Vector2(0, 1); cam_to = w2s(grav.p)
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
	load_room("village"); set_phase("room"); place(Vector2(15.0, 11.5), Vector2(-1, 0)); grav = npc("gravano", Vector2(16.2, 12.0), [], 34.0); grav.p = near_free(grav.p); joined()
func joined() -> void:
	guest = grav; guest.sleep = false; guest.spd = 92.0; ui.objective = "Следуйте за Гравано Данте"; ui.toast("ГРАВАНО ДАНТЕ В ПАРТИИ")
	points = [{"p": Vector2(1.4, 9.3) * T, "t": "Идти к базе культа", "f": func(): finish(), "exit": true}]
func finish() -> void:
	if switching: return
	switching = true; set_phase("end"); achieve("chapter")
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
	var d := randi_range(1, 20); var ok: bool = d + mod >= dc or d == 20
	if d == 20: achieve("nat20")
	ui.roll(title, dc, [{"k": heroes[lead].key, "d": d, "m": mod, "ok": ok}], func(): cb.call(ok))

# ================================================================ цикл
func busy() -> bool: return state != "play" or ui.active() or switching
func fighting() -> bool: return phase == "wave"
func _process(dt: float) -> void:
	dt = minf(dt, 0.05); tm += dt; bg.frame = int(tm * 8) % 6; bg.visible = state == "play"
	if bot: _bot(dt)
	if ui.paused: return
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
	_parts(dt); _lights(); fx.queue_redraw(); ground.queue_redraw()
func foes(team: int) -> Array: return units.filter(func(u): return u.team != team and not u.dead and not u.down and not u.sleep)
func nearest(u, r: float, skip_boss := false):
	var best = null; var bd := r
	for e in units:
		if e.team == u.team or e.dead or e.down or e.sleep or (skip_boss and e.inf): continue
		var d: float = e.p.distance_to(u.p)
		if d < bd: bd = d; best = e
	return best
func move(u, v: Vector2, dt: float) -> void:
	var d: Vector2 = v * dt; var n := maxi(1, int(d.length() / 2.0) + 1); d /= n
	for i in n:
		if free_at(u.p + d): u.p += d
		elif free_at(u.p + Vector2(d.x, 0)): u.p.x += d.x
		elif free_at(u.p + Vector2(0, d.y)): u.p.y += d.y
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
		else:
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
	phase_t += dt; talk_cd = maxf(0, talk_cd - dt); dice_cd = maxf(0, dice_cd - dt)
	if fighting():   # Кадило очищения: раз в секунду лечит героев рядом со жрецом
		censer_t -= dt
		if censer_t <= 0:
			censer_t = 1.0; var cl = art_holder("c_censer")
			if cl:
				for h in heroes:
					if not h.down and h.hp < h.maxhp and h.p.distance_to(cl.p) < 90: h.hp = minf(h.maxhp, h.hp + 1); part(h.p, Vector2(0, -10), 0.5, Color("efc659"), 18.0)
	if phase == "dark" and heroes[lead].p.x > 4.0 * T: slam(); return
	for q in points:
		if q.has("u") and is_instance_valid(q.u): q.p = q.u.p
	if heroes[lead].down: cycle()
	var h = heroes[lead]
	if not bot and not kb_aim: aim = (s2w(get_global_mouse_position() + Vector2(0, 8)) - h.p).normalized()
	for u in units.duplicate():
		u.moving = false
		if u.dead or u.down: continue
		if u.poison > 0:   # яд Склянки: 2 урона раз в 0,5 сек
			u.poison -= dt; u.pois_t -= dt
			if u.pois_t <= 0: u.pois_t = 0.5; hurt(u, 2.0, Vector2.ZERO); burst(u.p, Color("6ee05a"), 3)
			if u.dead or u.down: continue
		if u.team == 1 and u.key in UNDEAD:   # Свеча бдения: нежить не подходит к жрецу ближе 40
			var cd_ = art_holder("c_candle")
			if cd_ and u.p.distance_to(cd_.p) < 40: move(u, (u.p - cd_.p).normalized() * 90, dt)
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
	if heroes.all(func(q): return q.down) and not restarting and flags.get("inv", []).has("elixir"):   # Элексир возрождения из аукциона
		flags.inv.erase("elixir"); revive_all(); ui.toast("ЭЛЕКСИР ВОЗРОЖДЕНИЯ!"); snd("ok"); burst(heroes[lead].p, Color("45e06a"), 30)
	if heroes.all(func(q): return q.down) and not restarting:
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
	if phase in ["ambush", "stumble", "dwarf"]: e = null   # призрака оружием не взять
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
	if u == guest:   # проводник идёт впереди и ждёт отставших
		if points.size() > 0 and u.p.distance_to(heroes[lead].p) < 110 and u.p.distance_to(points[0].p) > 24: walk_to(u, points[0].p, dt)
		return
	var c: Dictionary = lv(C.get(u.key, C.skeleton), hl(u))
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
		if d.length() < c.r + (12 if e.boss else 0) and (d.length() < 12 or dir.dot(d.normalized()) > 0.2): strike(c, e, dir * 80 * (2.5 if has_art(u, "f_gauntlet") else 1.0), 1.4 if u.rage > 0 else 1.0, u)
func dice(n: int, d: int, b: int) -> int:
	var s := b
	for i in n: s += randi_range(1, d)
	return s
func strike(c: Dictionary, e, kb: Vector2, mul := 1.0, src = null) -> void:   # 1к20 + бонус против класса брони; src - кто бьёт (для артефактов)
	if e.dead or e.down or e.inv > 0: return
	if e.ghost: hurt(e, 0, kb); return
	var ac: int = e.ac
	if e.hero:   # Знамя полка: +2 КБ героям рядом с воином
		var f = art_holder("f_banner")
		if f and f.p.distance_to(e.p) < 90: ac += 2
	var r := randi_range(1, 20)
	var miss := func(q: int) -> bool: return q == 1 or (q < 20 and q + int(c.atk) < ac)
	if miss.call(r) and dice_cd <= 0 and has_art(src, "r_mask"):   # Кости шулера: промах перебрасывается
		dice_cd = 30.0; r = randi_range(1, 20); nums.append({"p": w2s(e.p) + Vector2(0, -50), "t": 0.8, "s": "ПЕРЕБРОС", "c": Color("c8403a")})
	if miss.call(r):
		nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -34), "t": 0.5, "s": "МИМО", "c": Color("958aa6")}); return
	if r == 20: nums.append({"p": w2s(e.p) + Vector2(0, -44), "t": 0.8, "s": "КРИТ", "c": Color("ffd94a")})
	if src != null and is_instance_valid(src):
		if src.rage > 0 and has_art(src, "b_axe"):   # Секира ярости: каждый третий удар в ярости вдвое сильнее
			src.art_n += 1
			if src.art_n % 3 == 0: mul *= 2.0; nums.append({"p": w2s(e.p) + Vector2(0, -50), "t": 0.7, "s": "x2", "c": Color("ee2c24")})
		if has_art(src, "r_vial"):   # Склянка: 3 удара подряд по одной цели - яд
			if src.art_last == e: src.art_n += 1
			else: src.art_last = e; src.art_n = 1
			if src.art_n >= 3: src.art_n = 0; e.poison = 4.0; nums.append({"p": w2s(e.p) + Vector2(0, -50), "t": 0.7, "s": "ЯД", "c": Color("6ee05a")})
	hurt(e, dice(c.n * (2 if r == 20 else 1), c.d, c.b) * mul, kb)
func shoot(u, dir: Vector2, k: String, dmg: float, sp: float, pierce := false, st = null) -> void:
	if k == "arrow" and has_art(u, "g_feather"): sp *= 1.25   # Перо сокола
	projs.append({"p": u.p + dir * 8, "v": dir * sp, "k": k, "d": dmg, "t": 1.4, "team": u.team, "pierce": pierce, "hit": [], "st": st, "src": u, "home": k == "arrow" and has_art(u, "g_compass")})
func _projs(dt: float) -> void:
	for q in projs.duplicate():
		if q.get("home", false):   # Компас следопыта: стрела доворачивает к ближайшему врагу впереди
			var bt = null; var bd := 130.0
			for e in foes(q.team):
				var dd: float = e.p.distance_to(q.p)
				if dd < bd and not q.hit.has(e) and q.v.normalized().dot((e.p - q.p).normalized()) > 0.3: bd = dd; bt = e
			if bt: q.v = q.v.rotated(clampf(q.v.angle_to(bt.p - q.p), -4.0 * dt, 4.0 * dt))
		q.p += q.v * dt; q.t -= dt
		if randf() < 0.5: part(q.p, Vector2.ZERO, 0.25, pcol(q.k), 11.0)
		if q.t <= 0 or not free_at(q.p): projs.erase(q); burst(q.p, pcol(q.k), 4); continue
		for e in foes(q.team):
			if e.p.distance_to(q.p) < (16 if e.boss else 10) and not q.hit.has(e):
				q.hit.append(e)
				if q.st != null: strike(q.st, e, q.v.normalized() * 50, 1.0, q.get("src"))
				else: hurt(e, q.d, q.v.normalized() * 50)
				if not q.pierce: projs.erase(q); break
func _meteors(dt: float) -> void:
	for m in meteors.duplicate():
		m.t -= dt
		if m.t <= 0:
			meteors.erase(m); booms.append({"p": m.p, "t": 0.35, "c": m.c}); shake = maxf(shake, 3); snd("boom", -6); burst(m.p, m.c, 18)
			for z in units:
				if not z.dead and not z.down and not z.sleep and not z.inf and z.team != m.team and z.p.distance_to(m.p) < m.r: hurt(z, m.d, (z.p - m.p).normalized() * 120)
func pcol(k: String) -> Color: return {"bolt": Color("52a8ff"), "arrow": Color("e8d8a0"), "soul": Color("45e06a"), "ghost": Color("8fdcff"), "knife": Color("d3dee0"), "hex": Color("ff3a28")}.get(k, Color.WHITE)
func gore(q: Vector2, n: int) -> void:
	for i in n: blood.append({"p": w2s(q) + Vector2(randf_range(-9, 9), randf_range(-5, 5)), "c": Color("6b1522") if randf() < 0.6 else Color("47101d")})
	while blood.size() > 900: blood.pop_front()
func hurt(e, dmg: float, kb: Vector2) -> void:
	if e.dead or e.down or e.inv > 0: return
	if e.ghost:
		nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -28), "t": 0.6, "s": "НАСКВОЗЬ", "c": Color("93d8e4")}); burst(e.p, Color("93d8e4"), 4); return
	if e == guest: dmg *= 0.25
	if e.mark > 0: dmg *= 1.5   # метка проклятия
	if e.hero and e.shield > 0:   # щит от Серпа жатвы
		var ab: float = minf(e.shield, dmg); e.shield -= ab; dmg -= ab
		if dmg <= 0: nums.append({"p": w2s(e.p) + Vector2(0, -34), "t": 0.5, "s": "ЩИТ", "c": Color("45e06a")}); return
	e.flash = 0.18 if e.boss else 0.8; e.kb = kb * (0.0 if e.boss else 1.0); snd("hit", -8)
	nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -34), "t": 0.6, "s": str(int(round(dmg))) if not e.inf else "0", "c": Color("ffe274") if e.team == 1 else Color("ff6a50")})
	if e.inf: return
	e.hp -= dmg
	if e.key in ["skeleton", "wraith", "boss"]: burst(e.p, Color("dcc795"), 3)
	else: burst(e.p, Color("a01822"), 4); gore(e.p, 3)
	if e.hp <= 0:
		if e.hero and e.rage > 0: e.hp = 1; return
		if e.hero and not art_used.has("chalice") and has_art(e, "p_chalice"):   # Чаша присяги
			art_used.chalice = true; e.hp = e.maxhp; ui.toast("ЧАША ПРИСЯГИ!"); snd("ok"); burst(e.p, Color("ffe274"), 30); ring(e.p, 40, Color("ffe274")); return
		if e.hero and not art_used.has("phyl") and has_art(e, "n_phyl"):   # Филактерия
			art_used.phyl = true; e.hp = e.maxhp / 3.0; ui.toast("ФИЛАКТЕРИЯ!"); snd("ok"); burst(e.p, Color("45e06a"), 30); ring(e.p, 40, Color("45e06a")); return
		e.hp = 0
		if e.hero: e.down = true; fell = true; ui.toast("%s без сознания" % Story.NAMES[e.key])
		elif e == guest: e.hp = e.maxhp
		else:
			e.dead = true
			if e.team == 1:
				kills += 1; gain(XP_KILL.get(e.key, 0)); loot(e)
				var nc = art_holder("n_sickle")   # Серп жатвы
				if nc and nc.p.distance_to(e.p) < 160: nc.shield = minf(9.0, nc.shield + 3.0); burst(nc.p, Color("45e06a"), 6)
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
			var c: Vector2 = u.p; var rr := 96.0 if has_art(u, "p_helm") else 74.0   # Крылатый шлем
			for k in 6:
				later(0.5 * k, func():
					aoe(c, rr, roll(n, 4, 1), 0, 0.0, Color("ffe274"))
					for h in heroes:
						if not h.down and h.p.distance_to(c) < rr: heal(h, roll(n, 4, 1)))
		["barbarian", 1]:
			u.rage = 6.0; burst(u.p, Color("ee2c24"), 30); u.art_n = 0
			if has_art(u, "b_horn"):   # Рог войны: враги рядом оглушены
				ring(u.p, 120, Color("d98a3d")); snd("boom", -4, 0.6)
				for e in foes(0):
					if not e.boss and e.p.distance_to(u.p) < 120: e.stun = maxf(e.stun, 2.0)
		["rogue", 0]:
			for k in 5: shoot(u, dir.rotated((k - 2) * 0.18), "knife", roll(n, 4, M), 260.0)
		["rogue", 1]:
			var e = nearest(u, 220.0)
			if e: burst(u.p, Color("2c283c"), 20); u.p = near_free(e.p + (e.p - u.p).normalized() * 14); u.inv = 0.8; hurt(e, roll(3 * n, 6, M), Vector2.ZERO); burst(u.p, col, 20)
		["mage", 0]:
			var from: Vector2 = u.p; var hit := []
			for k in (6 if has_art(u, "m_tome") else 5):   # Гримуар бурь: +1 цель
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
				if e.p.distance_to(u.p) < (340 if has_art(u, "m_orb") else 260): aoe(e.p, 22, roll(3 * n, 6, M), 0, 0.8, Color("52a8ff"))   # Хрустальный шар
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
		4: snd("step_dirt", v - 2, pt * randf_range(0.94, 1.06))   # тропинка в парке: мягкая земля с песком
		5: snd("step_carpet", v - 4, pt * randf_range(0.95, 1.05))   # ковёр: глухо и мягко
		6: snd("step_blood%d" % (randi() % 3 + 1), v - 1, pt * randf_range(0.93, 1.07))   # лужа крови: густое липкое хлюпанье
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
		amb = AMB.get(room, 0.3)
		var vis := Rect2(cam.position - Vector2(340, 240), Vector2(680, 480))
		for f in info.fires:
			var s := w2s(Vector2(f[0], f[1])) + Vector2(0, -f[2] * 0.866)
			if vis.has_point(s): L.append([s + Vector2(0, 16), 88.0 + sin(tm * 11 + f[0]) * 4, 0.9, Color("ff7a2a"), 0.05])
		if heroes.size() > 0: L.append([w2s(heroes[lead].p) + Vector2(0, -8), 92.0, 0.9, Color("ffb060"), 0.02])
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
		for p in points: L.append([w2s(p.p), 30.0, 0.7, pt_col(p), 0.06])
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
	for q in all_points():
		var s := w2s(q.p); _ell(ground, s, 9 + sin(tm * 4), Color(pt_col(q), 0.7))
	if heroes.size() > 0 and not heroes[lead].down: _ell(ground, w2s(heroes[lead].p), 9, Color(C[heroes[lead].key].c, 0.9))
func _draw_fx() -> void:
	if state != "play": return
	for q in points:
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
func shot(n: String) -> void: shot_i += 1; get_viewport().get_texture().get_image().save_png("%s/%02d_%s.png" % [shot_dir, shot_i, n])
func _bot(dt: float) -> void:
	bot_t += dt; bot_stuck += dt
	if phase != last_phase: print("BOT t=%.0f %s/%s kills=%d party=%.2f" % [tm, room, phase, kills, party() if heroes.size() else 1.0]); last_phase = phase
	if bot_t < 0.3: return
	bot_t = 0
	if tm > 420: print("BOT TIMEOUT"); get_tree().quit(1)
	if int(tm * 3) % 10 < 1: shot("%s_%s" % [room, phase])
	if state == "menu":
		var p := OS.get_environment("BOT_PARTY")
		if p != "": ui.sel = Array(p.split(","))
		shot("menu")
		if OS.get_environment("BOT_CONT") != "": continue_game(); print("BOT continue ", retry.get_method(), " ", party_ids)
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
		if e and fighting(): aim = (e.p - h.p).normalized(); skill(h, 1, aim); skill(h, 0, aim)
		if phase == "wave" and OS.get_environment("BOT_WIPE") != "" and not flags.has("wiped"):
			flags.wiped = true; print("BOT wipe")
			for z in heroes: hurt(z, 999, Vector2.ZERO)
		if not fighting() and points.size() > 0:
			if bot_goal == null or not points.has(bot_goal):
				bot_goal = points[0]; bot_stuck = 0
			if cur_point() == bot_goal:
				print("BOT -> ", bot_goal.t); var g = bot_goal
				interact()
				if not g.has("exit") and not g.has("keep"): points.erase(g)
			elif bot_stuck > 25: print("BOT STUCK ", bot_goal.t, h.p / T); h.p = near_free(bot_goal.p); bot_stuck = 0
var kp := Vector2.ZERO
func key(k: int, on: bool) -> void:
	var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = on; Input.parse_input_event(e)
func bot_move(u, dt: float) -> Vector2:
	if OS.get_environment("KEYTEST") != "" and kt <= 4 and not fighting(): return input_dir()
	var e = nearest(u, 500.0)
	if e and fighting():
		var r: float = C[u.key].r
		if u.p.distance_to(e.p) > r * 0.8: walk_to(u, e.p, dt)
		else: attack(u, (e.p - u.p).normalized())
	elif bot_goal != null and points.has(bot_goal): walk_to(u, near_free(bot_goal.p), dt)
	if u.moving: lead_dir = u.face
	return Vector2.ZERO
