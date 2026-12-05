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
	"wraith": {"hp": 50, "ac": 12, "atk": 4, "n": 1, "d": 6, "b": 0, "cd": 1.0, "r": 20, "proj": ""},
	"shroom": {"hp": 13, "grow": 2.5, "ac": 12, "atk": 5, "n": 1, "d": 6, "b": 3, "cd": 1.0, "r": 22, "proj": "", "lv": 0, "w": 0.5},   # живой мухомор: миньон уровня партии (баланс_игры.md, лес главы 2)
	"mimic": {"hp": 104, "grow": 20, "ac": 16, "atk": 5, "n": 1, "d": 12, "b": 3, "cd": 1.1, "r": 28, "proj": "", "lv": 0, "w": 4.0},   # сундук-мимик: мини-босс уровня партии (шаблон босса: ОЗ x4, КБ 16, к12, вес 4)
	"leshy": {"hp": 99, "ac": 12, "atk": 0, "n": 1, "d": 1, "b": 0, "cd": 9.0, "r": 0, "proj": ""}}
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
const AMB := {"dungeon": 0.34, "corridor": 0.32, "square": 0.05, "village": 0.26, "house": 0.5, "house_open": 0.4, "auction": 0.42, "forest": 0.3, "lair_gate": 0.34, "lair_dining": 0.36, "lair_armory": 0.3, "lair_hall": 0.3, "lair_lab": 0.32, "vent": 0.3, "altar": 0.28, "church": 0.36}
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
func xp_kill(e) -> int:   # лесные мобы - по формуле баланса: 10 x уровень моба x вес архетипа
	if C.get(e.key, {}).has("w"): return int(round(10.0 * e.lvl * float(C[e.key].w)))
	return XP_KILL.get(e.key, 0)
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
var dn                   # смена дня и ночи (scripts/daynight.gd)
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
var dev_ch3 := false
var dev_at = null   # тест: клетка леса, куда поставить отряд после запуска
func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("bot="):
			bot = true; shot_dir = a.substr(4)
			if OS.get_environment("BOT_SLOW") == "":
				fast_n = int(OS.get_environment("BOT_FAST")) if OS.get_environment("BOT_FAST") != "" else 1000
				Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_physics_steps_per_frame = 1
		if a == "ch3": dev_ch3 = true   # тест: сразу глава 3, без меню (godot --path . -- ch3)
		if a == "forest": dev_forest = true   # тест: запуск сразу в лесу главы 2 (godot --path . -- forest)
		if a == "wagons": dev_forest = true; dev_at = F_GRAVES + Vector2(0, 1.8)   # тест: лес, сразу у брошенных повозок (godot --path . -- wagons)
		if a == "skeleton": dev_forest = true; dev_at = F_SKEL + Vector2(0, 1.4)   # тест: лес, сразу у скелета на краю оврага
	R_ = JSON.parse_string(FileAccess.get_file_as_string("res://assets/rooms.json"))
	unit_shader = load("res://shaders/unit.gdshader")
	for n in ["hit", "swing", "bolt", "boom", "dice", "ok", "fail", "blip", "door", "amb", "step_concrete1", "step_concrete2", "step_concrete3", "step_concrete4", "step_grass", "step_parquet", "step_puddle", "step_dirt", "step_carpet", "step_blood1", "step_blood2", "step_blood3", "horn", "chomp", "squeak", "rustle"]: snds[n] = load("res://assets/%s.wav" % n)
	for n in ["bonk", "flashbang"]: snds[n] = load("res://assets/%s.mp3" % n)
	for b in ["Music", "SFX", "Amb"]:   # шины громкости: музыка, эффекты, окружение
		if AudioServer.get_bus_index(b) < 0: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, b); AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	for i in 18:
		var a := AudioStreamPlayer.new(); a.bus = "SFX"; add_child(a); pl.append(a)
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
	var wl := CanvasLayer.new(); wl.layer = 1; wl.follow_viewport_enabled = true; add_child(wl)   # свет окон поверх ночного затемнения
	dn = load("res://scripts/daynight.gd").new(); dn.main = self; wl.add_child(dn)
	var cl := CanvasLayer.new(); cl.layer = 2; add_child(cl)
	ui = UIS.new(); ui.main = self; cl.add_child(ui)
	RenderingServer.set_default_clear_color(Color8(9, 6, 21))
	load_cfg(); load_achs(); load_room("square"); _migrate_save()
	var bl: int = UIS.take_boot()
	if bl >= 0: continue_game.call_deferred(bl)   # загрузка слота из паузы

func load_room(n: String) -> void:
	room = n; info = R_[n]; bg.texture = null if info.has("chunk") else tex(n)
	decor_clear(); decor.clear(); decor_by.clear()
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
	ped_patches(); room_overlays(); _fire_snd()
var fire_snd: Array = []
func _fire_snd() -> void:   # горящие дома деревни (большие очаги огня): у каждого свой звук пожара, слышен рядом
	for a in fire_snd: a.queue_free()
	fire_snd.clear()
	if room != "village": return
	var st = load("res://assets/fire_loop.mp3")
	if st is AudioStreamMP3: st.loop = true
	for f in info.fires:
		if f[2] < 30: continue   # тлеющие угли - без звука
		var a := AudioStreamPlayer2D.new(); a.stream = st; a.bus = "Amb"; a.volume_db = -6.0   # тише на 50%
		a.max_distance = 520.0; a.attenuation = 1.6; a.position = w2s(Vector2(f[0], f[1])); add_child(a)
		a.play(randf() * 5.0); fire_snd.append(a)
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
	guest = null; dwarf = null; boy = null; grav = null; vod = null; night = false; wave_cb = Callable(); guide = []; bosses = []; projs.clear(); parts.clear(); rings.clear(); booms.clear(); meteors.clear(); blood.clear(); corpses.clear(); coinfx.clear(); spawnq.clear(); rite_units.clear(); rite_awake = false; rite_lit = false; points = []; cam_to = null; kills = 0; restarting = false; lock = false; groups.clear(); cutw.clear(); portal_t = -1.0; lava.clear(); tongues.clear()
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
func set_phase(p: String) -> void:
	phase = p; phase_t = 0.0
	if p == "wave": art_used.clear()

# ================================================================ сюжет
func start_titles() -> void:
	state = "titles"; ui.titles(Story.TITLES, func(): start_game(ui.sel))
func make_heroes(ids: Array) -> void:
	state = "play"; flags = {}; level = 1; xp = 0; xp_cp = 0; ui.die.set_value(1); ui.xp_shown = 0.0; party_ids = ids.duplicate()
	for k in ids: heroes.append(add_unit(k, 0, Vector2(9, 9) * T, {"hp": hp_of(k, 1), "hero": true, "spd": HERO_SPD, "mem": 1}))
func start_game(ids: Array) -> void:
	make_heroes(ids); dn.hour = dn.START_HOUR; retry = enter_board; enter_board(); ui.fade = 1.0
func say(l: Array, cb := Callable()) -> void: ui.say(l, cb)
func go(f: Callable) -> void:
	if switching: return
	switching = true; snd("door")
	ui.fade_out(func(): switching = false; retry = f; xp = xp_cp; level = lvl_of(xp); clear_field(); f.call(); ui.fade = 1.0; save_game())
var party_ids: Array = []
# ---------------- музыка локаций (вместо фонового гула): плавно сменяется при переходе
const MUSIC := {"square": "music_town", "auction": "music_shop", "village": "music_village", "house": "music_village", "house_open": "music_village"}
const MUSIC_V := 0.42
var mus := {}   # имя трека -> {"box": дорожка без шва (musicbox.gd), "v": громкость 0..1}
func music_want() -> String:
	if state != "play" or not ui.trip.is_empty(): return ""
	if room == "village" and fighting(): return "music_fight"   # бой с культистами в деревне
	return MUSIC.get(room, "")
func _music(dt: float) -> void:
	var want := music_want()
	if want != "" and not mus.has(want):
		var mb = load("res://scripts/musicbox.gd").new(); add_child(mb); mus[want] = {"box": mb.setup("res://assets/%s.mp3" % want), "v": 0.0}
	for n in mus:
		var m: Dictionary = mus[n]; m.v = move_toward(m.v, 1.0 if n == want else 0.0, dt * (0.4 if n == want else 0.7))
		m.box.step(dt, m.v * MUSIC_V * (0.6 if ui.paused else 1.0))
# ---------------- управление: всё можно переназначить в настройках (cfg.keys), мышь и стрелки работают всегда
const KEYS_DEF := {"up": KEY_W, "down": KEY_S, "left": KEY_A, "right": KEY_D, "attack": KEY_CTRL, "skill1": KEY_K, "skill2": KEY_Q, "dash": KEY_SPACE,
	"use": KEY_E, "next": KEY_TAB, "pz": KEY_Z, "pc": KEY_C, "radial": KEY_ALT, "h1": KEY_1, "h2": KEY_2, "h3": KEY_3, "h4": KEY_4, "notes": KEY_J, "map": KEY_M}
const KEY_ORDER := ["up", "down", "left", "right", "attack", "skill1", "skill2", "dash", "use", "next", "pz", "pc", "radial", "notes", "map", "h1", "h2", "h3", "h4"]
const KEY_N := {"up": "Вверх", "down": "Вниз", "left": "Влево", "right": "Вправо", "attack": "Атака", "skill1": "Первый навык", "skill2": "Второй навык", "dash": "Рывок",
	"use": "Действие", "next": "Следующий герой", "pz": "Карман 1", "pc": "Карман 2", "radial": "Передать вещь", "h1": "Герой 1", "h2": "Герой 2", "h3": "Герой 3", "h4": "Герой 4", "notes": "Записки", "map": "Карта леса"}
const POCKET_OF := {"pz": 0, "pc": 1}
func key_of(a: String) -> int: return int(cfg.get("keys", {}).get(a, KEYS_DEF[a]))
func held(a: String) -> bool: return Input.is_physical_key_pressed(key_of(a))
func action_of(code: int) -> String:
	for a in KEY_ORDER:
		if key_of(a) == code: return a
	return ""
static func key_name(code: int) -> String:
	match code:
		KEY_SPACE: return "ПРОБЕЛ"
		KEY_CTRL: return "CTRL"
		KEY_ALT: return "ALT"
		KEY_SHIFT: return "SHIFT"
		KEY_ESCAPE: return "ESC"
		KEY_ENTER: return "ENTER"
		KEY_BACKSPACE: return "BACK"
		KEY_CAPSLOCK: return "CAPS"
	return OS.get_keycode_string(code).to_upper()
func kname(a: String) -> String: return key_name(key_of(a))
var save_slot := 1           # последний ручной слот (1-4): на него встаёт курсор в «Сохранить»
var thumb_t := 0.0           # через сколько снять кадр для значка автосохранения
# ---------------- сохранение и настройки: 0 - автосохранение (контрольные точки, выход), 1-4 - ручные слоты из паузы
func slot_path(n: int) -> String: return "user://autosave.json" if n == 0 else "user://slot%d.json" % n
func thumb_path(n: int) -> String: return "user://autosave.png" if n == 0 else "user://slot%d.png" % n
func save_game(extra := {}, n := 0) -> void:
	if phase != "wave": xp_cp = xp   # посреди схватки опыт за убитых ещё не закреплён
	var f := FileAccess.open(slot_path(n), FileAccess.WRITE)
	flags.hour = dn.hour
	var d := {"party": party_ids, "cp": String(retry.get_method()), "flags": flags, "level": level, "xp": xp_cp, "mem": heroes.map(func(h): return h.mem),
		"where": room, "date": Time.get_datetime_string_from_system(false, true)}
	if f: f.store_string(JSON.stringify(d.merged(extra, true)))
	if not bot and n == 0: thumb_t = 1.6   # значок автосохранения - кадр из игры, когда экран уже проявился
func save_manual(n := 0, shot: Image = null) -> String:   # из паузы (слот 1-4) или при выходе (0 - автосохранение): вне схватки запоминает и место, и раны
	if n > 0: save_slot = n
	var msg := ("Игра сохранена в слот %d" % n) if n > 0 else "Автосохранение"
	if phase in ["room", "dark"] and not switching:
		save_game({"room": room, "lead": lead, "pos": heroes.map(func(h): return [h.p.x, h.p.y]), "hp": heroes.map(func(h): return h.hp)}, n)
	else:
		save_game({}, n); msg += ". Схватка начнётся заново"
	if shot != null: save_thumb(shot, n)
	if n > 0: thumb_t = 0.0
	return msg
func save_thumb(img: Image, n := 0) -> void:
	if img == null or img.is_empty(): return
	var c := img.duplicate(); c.resize(96, 54, Image.INTERPOLATE_LANCZOS); c.save_png(thumb_path(n))
func _thumb(dt: float) -> void:
	if thumb_t <= 0: return
	thumb_t -= dt
	if thumb_t > 0: return
	if state == "play" and not ui.active() and ui.fade < 0.05: save_thumb(get_viewport().get_texture().get_image(), 0)
	else: thumb_t = 0.3
func any_save() -> bool:
	for n in range(0, 5):
		if not read_save(n).is_empty(): return true
	return false
func _migrate_save() -> void:   # старое единственное сохранение становится автосохранением
	if FileAccess.file_exists("user://save.json") and not FileAccess.file_exists(slot_path(0)):
		DirAccess.copy_absolute(ProjectSettings.globalize_path("user://save.json"), ProjectSettings.globalize_path(slot_path(0)))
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
func read_save(n: int) -> Dictionary:
	if not FileAccess.file_exists(slot_path(n)): return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(slot_path(n)))
	if d is Dictionary and d.get("party", []).size() == PARTY and has_method(str(d.get("cp", ""))) and d.party.all(func(k): return ORDER.has(k)): return d
	return {}
func continue_game(n := 0) -> void:
	if n > 0: save_slot = n
	var d := read_save(n)
	if d.is_empty(): return
	make_heroes(d.party); flags = d.flags; dn.hour = float(flags.get("hour", dn.START_HOUR)) if dn.ENABLED else dn.START_HOUR
	xp = int(d.get("xp", need(clampi(int(d.get("level", 1)), 1, 20)))); xp_cp = xp; level = lvl_of(xp); ui.die.set_value(level); ui.xp_shown = float(xp); apply_level()
	for h in heroes: h.hp = h.maxhp
	for i in heroes.size(): heroes[i].mem = int(d.mem[i])
	retry = Callable(self, d.cp); retry.call(); ui.fade = 1.0
	if d.has("pos") and d.get("room", "") == room and d.pos.size() == heroes.size():
		for i in heroes.size():
			heroes[i].p = near_free(Vector2(d.pos[i][0], d.pos[i][1])); heroes[i].hp = clampf(d.hp[i], 1, heroes[i].maxhp)
		lead = clampi(int(d.lead), 0, heroes.size() - 1); cam.position = w2s(heroes[lead].p)
		if not ui.cb.is_valid(): ui.talking = false   # вступление сцены уже видели
var cfg := {"mus": 8, "sfx": 8, "amb": 8, "full": false, "res": 2, "keys": {}}
var applied_res := -1
const RES := [Vector2i(960, 540), Vector2i(1280, 720), Vector2i(1440, 810), Vector2i(1600, 900), Vector2i(1920, 1080)]
func load_cfg() -> void:
	if FileAccess.file_exists("user://cfg.json"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("user://cfg.json"))
		if d is Dictionary: cfg.merge(d, true)
	apply_cfg(false)
func apply_cfg(store := true) -> void:
	for b in [["Music", "mus"], ["SFX", "sfx"], ["Amb", "amb"]]:   # три ползунка громкости в настройках
		var i := AudioServer.get_bus_index(b[0]); var v := float(cfg.get(b[1], 8))
		AudioServer.set_bus_mute(i, v <= 0); AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v, 0.5) / 8.0))
	if not bot and (store or cfg.full): DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if cfg.full else DisplayServer.WINDOW_MODE_WINDOWED)
	if not bot and not cfg.full and int(cfg.res) != applied_res:   # размер окна; по центру экрана (1440x810 при запуске уже задан проектом)
		var first := applied_res < 0; applied_res = int(cfg.res)
		if first and applied_res == 2: return
		var sz: Vector2i = RES[clampi(int(cfg.res), 0, RES.size() - 1)]; DisplayServer.window_set_size(sz)
		var sc := DisplayServer.screen_get_usable_rect(DisplayServer.window_get_current_screen()); DisplayServer.window_set_position(sc.position + (sc.size - sz) / 2)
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
		if i % 3 == 0: g.set_meta("torch", true)   # оцепление у провала: ночью у части стражи факелы
	for q in [["scout", 0.75, 7.0], ["clerk", 2.1, 6.8], ["scout", 3.3, 6.6], ["clerk", 4.6, 6.2]]:
		var d := Vector2.from_angle(q[1]); npc(q[0], CR + d * 5.3, [CR + d * 5.3, CR + d * q[2]], randf_range(30, 44))
	dn.fill(WALKERS, SELLERS)   # прохожие, торговцы, мамы с детьми и ночной дозор выходят и уходят по часам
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
	{"id": "chips", "n": "Чухарики со вкусом густой анархии", "d": "Хрустят так громко, что соседи вступают в профсоюз.", "p": 15},
	{"id": "turtle", "n": "Черепэшке «Къш»", "d": "Маленькая, гордая, в бандане. На «кыш» не реагирует принципиально.", "p": 25},
	{"id": "brd", "n": "Брдыщ и шлепшлеп", "d": "Дубина «брдыщ» и тапки «шлепшлеп». Комплект, по отдельности не продаётся.", "p": 30},
	{"id": "elixir", "n": "Элексир возрождения", "d": "Если вся партия падёт, разом поднимет всех на ноги с половиной здоровья. Сработает один раз.", "p": 160, "stats": [["Воскрешает", "всю партию"], ["Здоровье", "50%"], ["Срабатывает", "1 раз"]]},
	{"id": "bless", "n": "Благословение светлоликого", "d": "Тёплое, светится и греет душу. Инструкция к применению не прилагается.", "p": 20},
	{"id": "staff", "n": "Посох папы Румынского", "d": "Подлинный. Почти. Сам папа Румынский им грозил, но так ни разу и не ударил.", "p": 35},
	{"id": "herring", "n": "Селедка правосудия", "d": "Бьёт по морде несправедливости. Пахнет соответственно.", "p": 20},
	{"id": "bracket", "n": "Гибкий кронштейн", "d": "Держит что угодно. А если не держит, то гнётся.", "p": 15},
	{"id": "cheese", "n": "Сирни кубэг", "d": "Ровный кубик сыра с дырками. Твёрдый, пахучий, на вес золота.", "p": 25},
	{"id": "kukich", "n": "Кукич", "d": "Обгрызенное яблоко. Видимо, попало сюда из зазеркалья: там его кто-то и надкусил. Зато дёшево.", "p": 5},
	{"id": "p_regen", "n": "Зелье регенерации", "d": "30 сек. лечит: сперва по капле, к концу потоком. Около 2/3 здоровья. Карман Z/C.", "p": 35, "use": true, "stats": [["Лечение", "~2/3 ОЗ"], ["Длительность", "30 сек."]]},
	{"id": "p_swift", "n": "Зелье стремительности", "d": "Бойцам: 30 сек. рывок, ЛКМ и ПКМ перезаряжаются в 1,7 раза быстрее.", "p": 30, "use": true, "stats": [["Перезарядка", "x1,7 быстрее"], ["Длительность", "30 сек."], ["Кому", "бойцам"]]},
	{"id": "p_dmg", "n": "Элексир урона", "d": "Бутылка в форме меча. 30 сек. все удары героя бьют в 1,5 раза сильнее. Карман Z/C.", "p": 35, "use": true, "stats": [["Урон", "x1,5"], ["Длительность", "30 сек."], ["Кому", "всем"]]},
	{"id": "p_mana", "n": "Зелье маны", "d": "Магам: 30 сек. рывок, ЛКМ и ПКМ перезаряжаются в 1,7 раза быстрее.", "p": 30, "use": true, "stats": [["Перезарядка", "x1,7 быстрее"], ["Длительность", "30 сек."], ["Кому", "магам"]]},
	# артефакты героев (наработки#7/7.2 артефакты): действуют, пока куплены и герой этого класса в партии
	{"id": "f_gauntlet", "n": "Кулак бастиона", "d": "Обычная атака воина отбрасывает врага в 2,5 раза дальше.", "p": 90, "cls": "fighter", "stats": [["Отбрасывание", "x2,5"]]},
	{"id": "f_banner", "n": "Знамя полка", "d": "Герои рядом с воином получают +2 к классу брони.", "p": 120, "cls": "fighter", "stats": [["КБ героев рядом", "+2"], ["Радиус", "90"]]},
	{"id": "p_chalice", "n": "Чаша присяги", "d": "Раз за бой вместо падения паладин поднимается с 60% здоровья.", "p": 160, "cls": "paladin", "stats": [["Встаёт с ОЗ", "60%"], ["Срабатывает", "1 раз за бой"]]},
	{"id": "p_helm", "n": "Крылатый шлем", "d": "Святой круг паладина (ПКМ-2) шире на 30%.", "p": 90, "cls": "paladin", "stats": [["Святой круг", "+30% шире"]]},
	{"id": "b_axe", "n": "Секира ярости", "d": "В ярости каждый третий удар варвара - двойной урон.", "p": 110, "cls": "barbarian", "stats": [["Каждый 3-й удар в ярости", "x2 урон"]]},
	{"id": "b_horn", "n": "Рог войны", "d": "Когда варвар впадает в ярость, враги рядом оглушены на 1,5 сек.", "p": 100, "cls": "barbarian", "stats": [["Оглушение", "1,5 сек."], ["Радиус", "120"]]},
	{"id": "r_vial", "n": "Склянка тихой смерти", "d": "3 удара плута подряд по одной цели отравляют её на 4 сек.", "p": 100, "cls": "rogue", "stats": [["Яд после 3 ударов", "4 сек."]]},
	{"id": "r_mask", "n": "Кости шулера", "d": "Раз в 20 сек. промах плута сам перебрасывается.", "p": 90, "cls": "rogue", "stats": [["Переброс промаха", "раз в 20 сек."]]},
	{"id": "m_tome", "n": "Гримуар бурь", "d": "Цепная молния мага бьёт 6 целей вместо 5.", "p": 90, "cls": "mage", "stats": [["Целей молнии", "6 вместо 5"]]},
	{"id": "m_orb", "n": "Хрустальный шар", "d": "Звездопад мага накрывает врагов на треть дальше.", "p": 90, "cls": "mage", "stats": [["Дальность звездопада", "+30%"]]},
	{"id": "c_censer", "n": "Кадило очищения", "d": "В бою герои рядом со жрецом лечатся на 1 ОЗ в секунду.", "p": 140, "cls": "cleric", "stats": [["Лечение рядом", "1 ОЗ/сек."], ["Радиус", "90"]]},
	{"id": "c_candle", "n": "Свеча бдения", "d": "Нежить не может подойти к жрецу вплотную.", "p": 80, "cls": "cleric", "stats": [["Нежить", "не подходит"]]},
	{"id": "g_compass", "n": "Компас следопыта", "d": "Стрелы следопыта сами доворачивают к ближайшему врагу.", "p": 120, "cls": "ranger", "stats": [["Стрелы", "самонаведение"]]},
	{"id": "g_feather", "n": "Перо сокола", "d": "Стрелы следопыта летят на 35% быстрее.", "p": 70, "cls": "ranger", "stats": [["Скорость стрел", "+35%"]]},
	{"id": "n_phyl", "n": "Филактерия", "d": "Раз за бой павший некромант встаёт с 1/3 ОЗ.", "p": 130, "cls": "necro", "stats": [["Встаёт с ОЗ", "33%"], ["Срабатывает", "1 раз за бой"]]},
	{"id": "n_sickle", "n": "Серп жатвы", "d": "Каждый враг, убитый рядом с некромантом, даёт ему щит на 3 ОЗ (до 9).", "p": 100, "cls": "necro", "stats": [["Щит за убийство", "+3 ОЗ"], ["Предел щита", "9"]]}]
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
const POT_COL := {"p_regen": Color("e0484a"), "p_swift": Color("f0c040"), "p_mana": Color("4a8ae8"), "p_dmg": Color("f07028")}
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
func pockets(h) -> Array:   # два кармана: [Z, C]
	var a := (flags.get("slots", {}).get(h.key, []) as Array).duplicate()
	while a.size() < 2: a.append("")
	if a.size() > 2:   # сохранение с третьим карманом: вещь из него - в свободный, если есть
		for k in 2:
			if a[k] == "" and a[2] != "": a[k] = a[2]; a[2] = ""
		a.resize(2)
	return a
func set_pockets(h, a: Array) -> void:
	var d: Dictionary = flags.get("slots", {}); d[h.key] = a; flags.slots = d
func hero_by(key: String):
	for h in heroes:
		if h.key == key: return h
	return null
func free_pocket(h = null) -> Array:   # [герой, номер кармана]; h - только у этого героя; [] - всё занято
	for x in ([h] if h != null else [heroes[lead]] + heroes):
		var a := pockets(x)
		for k in 2:
			if a[k] == "": return [x, k]
	return []
func pocket_key(k: int) -> String: return kname(["pz", "pc"][k])
func item_name(id: String) -> String: return SHOP.filter(func(q): return q.id == id)[0].n
func move_item(fi: int, k: int, ti: int, k2 := -1) -> bool:   # переложить вещь из кармана героя fi герою ti (k2 - в какой карман, -1 - в свободный); занятый карман - обмен
	var a = heroes[fi]; var b = heroes[ti]; var pa := pockets(a); var id: String = pa[k]
	if id == "" or (fi == ti and (k2 == k or k2 < 0)): return false
	var pb := pockets(b) if fi != ti else pa
	if k2 < 0:
		k2 = pb.find("")
		if k2 < 0: ui.toast("У ГЕРОЯ НЕТ МЕСТА", 1.4); snd("fail", -8); return false
	var other: String = pb[k2]; pb[k2] = id; pa[k] = other
	if fi != ti: set_pockets(b, pb)
	set_pockets(a, pa); snd("blip", -2, 1.2)
	if fi != ti: ui.toast("%s -> %s" % [item_name(id), Story.NAMES[b.key]], 1.4)
	return true
func give_pocket(k: int, t: int) -> void:   # клавишей: из кармана ведущего выбранному герою
	if t == lead: return
	if pockets(heroes[lead])[k] == "": ui.toast("КАРМАН ПУСТ", 1.2); snd("fail", -8); return
	move_item(lead, k, t)
func _put(q: Array, id: String) -> void: var a := pockets(q[0]); a[q[1]] = id; set_pockets(q[0], a)
func use_pocket(k: int) -> void:
	var h = heroes[lead]; var a := pockets(h); var id: String = a[k]
	if id == "" or h.down: snd("fail", -8); return
	if id == "p_swift" and h.key in MAGIC: ui.toast("ЭТО ДЛЯ БОЙЦОВ. МАГУ - ЗЕЛЬЕ МАНЫ"); snd("fail", -6); return
	if id == "p_mana" and not h.key in MAGIC: ui.toast("ЭТО ДЛЯ МАГОВ. БОЙЦУ - СТРЕМИТЕЛЬНОСТЬ"); snd("fail", -6); return
	if id == "p_regen": h.regen_t = 30.0
	elif id == "p_dmg": h.dmg_t = 30.0
	else: h.swift_t = 30.0
	a[k] = ""; set_pockets(h, a); snd("ok", -4, 1.3); burst(h.p, POT_COL[id], 16); ui.toast(SHOP.filter(func(q): return q.id == id)[0].n.to_upper())
# ---------------- барахло из лавки, которое что-то делает
func brd_on() -> bool: return flags.get("inv", []).has("brd")   # Брдыщ и шлепшлеп
func staff_on() -> bool: return flags.get("inv", []).has("staff")   # Посох папы Румынского
func reach(k: String) -> float:   # дальность атаки героя; с посохом стрелки бьют вблизи, а ближний бой - дальше
	var r: float = C[k].r
	if not staff_on(): return r
	return (34.0 if C[k].proj != "" else r) + 26.0   # посох: заметно длиннее руки
func hstat(u) -> Dictionary:
	var c := lv(C[u.key], hl(u))
	if u.hero and staff_on(): c.r = reach(u.key); c.proj = ""
	return c
func bought(id: String) -> void:
	match id:
		"kukich": achieve("poor")
		"bless": ui.smsg = "Светлоликое оно, светит не хуже фонаря. Достаньте его клавишей L, только в глаза не смотрите."
		"turtle": tur_p = Vector2.INF
var lantern := false
func lantern_toggle() -> void:
	lantern = not lantern
	if lantern: snd("flashbang", 2); ui.blind(5.0)
	else: snd("blip", -4, 0.8)
var turtle: Sprite2D = null
var turtle_m: ShaderMaterial = null
var tur_p := Vector2.INF
var tur_mv := 0.0
func _turtle(dt: float) -> void:   # черепэшке Къш бредёт за партией, медленно и гордо
	var on: bool = state == "play" and heroes.size() > 0 and flags.get("inv", []).has("turtle") and room != ""
	if not on:
		if turtle and is_instance_valid(turtle): turtle.visible = false
		return
	if turtle == null or not is_instance_valid(turtle):
		turtle = Sprite2D.new(); turtle.texture = tex("it_turtle"); turtle.offset = Vector2(0, -10); turtle.scale = Vector2(0.7, 0.7)
		turtle_m = ShaderMaterial.new(); turtle_m.shader = unit_shader; turtle.material = turtle_m; ysort.add_child(turtle)
	turtle.visible = true
	var h = heroes[lead]; var want: Vector2 = h.p - lead_dir * 30.0
	if tur_p == Vector2.INF or tur_p.distance_to(h.p) > 180.0: tur_p = near_free(want)   # новая комната или отстала совсем
	var d := want - tur_p
	var walking: bool = not busy() and d.length() > 14.0
	if walking:
		var nx: Vector2 = tur_p + d.normalized() * minf(d.length(), 20.0 * dt)
		if free_at(nx): tur_p = nx; tur_mv += dt; turtle.flip_h = d.x - d.y > 0
	turtle.position = w2s(tur_p).round() + Vector2(0, -1 if walking and int(tur_mv * 4) % 2 == 1 else 0)
	if info.has("chunk"):   # огромный лес: глубина того квадрата, где сейчас черепаха
		var ck := Vector2i((turtle.position / float(info.chunk[0])).floor())
		if chunks.has(ck) and chunks[ck].st == 2:
			var cc: Dictionary = chunks[ck]; turtle_m.set_shader_parameter("depth_tex", cc.m.get_shader_parameter("depth_tex")); turtle_m.set_shader_parameter("room_size", cc.m.get_shader_parameter("room_size")); turtle_m.set_shader_parameter("origin", cc.s.position)
		turtle_m.set_shader_parameter("d_range", float(info.get("drange", 2400.0)))
	else:
		turtle_m.set_shader_parameter("depth_tex", tex(room + "_depth")); turtle_m.set_shader_parameter("room_size", Vector2(info.w, info.h)); turtle_m.set_shader_parameter("origin", Vector2.ZERO); turtle_m.set_shader_parameter("d_range", float(info.get("drange", 2400.0)))
	turtle_m.set_shader_parameter("feet", turtle.position); turtle_m.set_shader_parameter("feet_d", (tur_p.x + tur_p.y) * 0.61237)
	var l = light_at(tur_p); turtle_m.set_shader_parameter("light", Vector3(l.r, l.g, l.b))
var squid: AudioStreamPlayer = null
func _squid() -> void:   # тапки шлепшлеп: свой шаркающий шаг, пока ведущий идёт
	var go_on: bool = state == "play" and heroes.size() > 0 and not busy() and brd_on() and heroes[lead].moving and not heroes[lead].down and heroes[lead].dash <= 0
	if squid == null:
		if not go_on: return
		var st: AudioStreamMP3 = load("res://assets/squidward.mp3"); st.loop = true
		squid = AudioStreamPlayer.new(); squid.stream = st; squid.bus = "SFX"; squid.volume_db = 4.0; add_child(squid)
	if go_on and not squid.playing: squid.play(squid.get_meta("pos", 0.0))
	elif not go_on and squid.playing: squid.set_meta("pos", squid.get_playback_position()); squid.stop()
# ================================================================ лесная живность (глава 2): мухоморы, мимик на дороге, леший, дух вендиго; лесные мелочи
# Листы и мелочи рисует исходники/forest_extra.py (shroom, leshy, fdecor, forest_map; мимик - mimic_iso.py)
const WILD_MAX := 3        # живых мухоморов одновременно
const WILD_VISIT := 9      # мухоморов за один заход в лес
const EGG_P := 0.3         # шанс лешего при входе в лес
const MIMIC_P := 0.5       # шанс мимика при входе в лес: один, у повозки в город, у церквушки или у хижины
var wild_t := 0.0          # до следующей стайки мухоморов
var wild_n := 0
func wild_off() -> bool: return bot and OS.get_environment("BOT_WILD") == ""   # боты глав проходят лес без живности
func wild_build() -> void:   # при каждом входе в лес
	wild_t = randf_range(14.0, 24.0); wild_n = 0
	decor_build()
	if not flags.has("map_tip"): later(9.0, func(): if room == "forest" and not flags.has("map_tip"): flags.map_tip = true; ui.toast("%s - карта леса" % kname("map"), 3.0))
	if wild_off(): return
	if randf() < MIMIC_P: mimic_spawn()
	if randf() < EGG_P: leshy_spawn()   # пасхалка: без надписей, шанс 30% при входе в лес
func ring_spot(c: Vector2, r0: float, r1: float, off_screen := false) -> Vector2:   # свободная точка на кольце вокруг c, не в болоте; INF - не нашлось
	for i in 40:
		var q := c + Vector2.from_angle(randf() * TAU) * randf_range(r0, r1)
		if not free_at(q) or surface(q) == 3: continue
		if off_screen:
			var s := w2s(q) - cam.get_screen_center_position()
			if absf(s.x) < 260 and absf(s.y) < 160: continue
		return q
	return Vector2.INF
func wild_tick(dt: float) -> void:
	decor_step()
	if wild_off() or phase != "room" or night or lock or heroes[lead].down: return
	var h = heroes[lead]
	wild_t -= dt
	if wild_t <= 0:   # живые мухоморы: по одному-два из чащи, не больше трёх сразу
		wild_t = randf_range(18.0, 32.0)
		var alive := units.filter(func(o): return o.key == "shroom" and not o.dead).size()
		if alive < WILD_MAX and wild_n < WILD_VISIT:
			var q := ring_spot(h.p, 270.0, 340.0, true)
			if q != Vector2.INF:
				for i in mini(randi_range(1, 2), WILD_MAX - alive):
					var u = add_unit("shroom", 1, q + Vector2(i * 14, i * 9), {"hp": hp_of("shroom", level), "lvl": level, "spd": 66.0}); u.ac = ac_of("shroom", level); u.face = Vector2.from_angle(randf() * TAU); u.set_meta("calm", u.p); wild_n += 1
const SHROOM_NEAR := 62.0   # мухоморы нейтральны: нападают, только если герой подошёл ближе или их ударили
func shroom_calm(u, dt: float) -> void:   # мирно топчется у места, где вырос
	if u.p.distance_to(heroes[lead].p) > 650.0: kill_node(u); wild_n -= 1; return   # отряд ушёл далеко - мухомор незаметно пропадает
	for o in heroes:
		if not o.down and o.p.distance_to(u.p) < SHROOM_NEAR: shroom_wake(u); return
	u.ti -= dt
	var home: Vector2 = u.get_meta("calm")
	if u.ti > 0:
		var q: Vector2 = u.get_meta("to", u.p)
		if u.p.distance_to(q) > 3: walk_to(u, q, dt, 0.25)
		return
	u.ti = randf_range(2.0, 5.0); u.set_meta("to", near_free(home + Vector2.from_angle(randf() * TAU) * randf_range(0, 18)))
func shroom_wake(u) -> void:   # тронули одного - просыпаются все мухоморы рядом
	for o in units:
		if o.key == "shroom" and o.has_meta("calm") and o.p.distance_to(u.p) < 90:
			o.remove_meta("calm"); o.cd = randf_range(0.3, 0.8); snd("squeak", -2, randf_range(0.9, 1.2))
# ---------------- мимик - мини-босс леса (баланс_игры.md, «Лес главы 2»): укус, бросок сундука, язык, в ярости - град монет и захлоп крышки
var tongues: Array = []   # язык мимика: {"a": от, "b": до, "t": осталось}
func md(L: int, n: int, d: int) -> float: return roll(n * dice_l(L), d, mod_l(L))   # урон мимика: n x кость + M, как у героев
func mimic_ai(u, e, dt: float) -> void:
	var L: int = u.lvl; var d: float = u.p.distance_to(e.p); var to_e: Vector2 = (e.p - u.p).normalized()
	var rage: bool = u.hp < u.maxhp * 0.5; var k := 0.75 if rage else 1.0
	if rage and not u.has_meta("raged"):   # фаза 2: сундук звереет - быстрее, чаще бьёт, плюётся монетами
		u.set_meta("raged", true); u.spd = 80.0; shake = 6; snd("chomp", 4, 0.7); snd("boom", -4, 0.8)
		nums.append({"p": w2s(u.p) + Vector2(0, -48), "t": 1.6, "s": "МИМИК В ЯРОСТИ!", "c": Color("ff6a50")}); burst(u.p, Color("ffd24a"), 26)
	if u.st != "":   # замах: удар приходит после телеграфа, от него можно уйти
		u.st_t -= dt
		if u.st_t > 0: return
		var s: String = u.st; u.st = ""; u.play_attack()
		match s:
			"leap":   # приземление броска: всех рядом
				shake = 6; snd("chomp", 3, 0.75); snd("boom", -6, 0.9); hz_tag = "m_leap"; aoe(u.p, 44, md(L, 2, 12), 1, 0.5, Color("ffb03a")); hz_tag = ""
			"slam":   # захлоп крышки: короткая волна вокруг, оглушает
				shake = 5; snd("boom", -2, 1.2); hz_tag = "m_slam"; aoe(u.p, 56, md(L, 1, 10), 1, 0.9, Color("ffd24a")); hz_tag = ""
			"tongue":   # язык: если цель ещё на линии - подтаскивает к пасти и сразу кусает
				var t = u.get_meta("tg", null)
				if t != null and is_instance_valid(t) and not t.down and t.p.distance_to(u.p) < 230 and clear_line(u.p, t.p):
					tongues.append({"a": u.p, "b": t.p, "t": 0.25}); snd("squeak", 2, 0.5)
					t.p = near_free(u.p + (t.p - u.p).normalized() * 24); t.stun = maxf(t.stun, 0.6); u.face = (t.p - u.p).normalized()
					var c2 := lv(C.mimic, L); hz_tag = "m_tongue"; strike(c2, t, u.face * 40); hz_tag = ""
				else: tongues.append({"a": u.p, "b": u.p + u.face * 200, "t": 0.2})
		u.cd = 1.0 * k; return
	u.face = to_e
	if u.cd > 0:
		if d > 30: walk_to(u, e.p, dt)
		return
	var near := 0
	for h in heroes:
		if not h.down and h.p.distance_to(u.p) < 52: near += 1
	if rage and u.get_meta("slam_cd", 0.0) < tm and near >= 2:   # обступили - захлопывает крышку
		u.set_meta("slam_cd", tm + 7.0); u.st = "slam"; u.st_t = 0.7; u.tele = u.st_t; ring(u.p, 56, Color("ffd24a"), u.st_t); snd("swing", -4, 0.5); return
	var far = null   # дальний герой (стрелок, маг) на линии - цель для языка
	for h in heroes:
		var hd: float = h.p.distance_to(u.p)
		if not h.down and hd > 60 and hd < 200 and clear_line(u.p, h.p) and (far == null or hd > far.p.distance_to(u.p)): far = h
	if far != null and u.get_meta("tongue_cd", 0.0) < tm:
		u.set_meta("tongue_cd", tm + 10.0 * k); u.set_meta("tg", far); u.face = (far.p - u.p).normalized()
		u.st = "tongue"; u.st_t = 0.6; u.tele = u.st_t; tongues.append({"a": u.p, "b": far.p, "t": 0.6, "warn": true}); snd("squeak", -2, 0.6); return
	if rage and d > 60 and u.get_meta("coin_cd", 0.0) < tm:   # град монет веером
		u.set_meta("coin_cd", tm + 6.0); u.play_attack(); snd("dice", 2, 0.6); u.cd = 1.4
		for i in 5: shoot(u, to_e.rotated((i - 2) * 0.28), "coin", md(L, 1, 6), 140.0)
		return
	if u.dash_cd <= 0 and d > 40 and d < 140 and clear_line(u.p, e.p):   # бросок сундука: место приземления видно заранее
		var q: Vector2 = near_free(e.p); u.dash_cd = 8.0 * k; u.dash = 0.4; u.dashv = (q - u.p) / 0.4; u.inv = 0.4
		u.st = "leap"; u.st_t = 0.42; ring(q, 44, Color("ffb03a"), 0.5); snd("chomp", 0, 0.85); return
	if d > C.mimic.r * 0.85 + 4: walk_to(u, e.p, dt); return
	u.cd = C.mimic.cd * k * randf_range(1.0, 1.3); u.play_attack(); slash(u.p + to_e * 10, to_e); snd("chomp", -4, randf_range(0.9, 1.1))
	strike(lv(C.mimic, L), e, to_e * 60)
func mimic_spawn() -> void:   # один сундук на заход: у повозки в город, у церквушки или у хижины; стоит закрытым и ждёт, пока герой подойдёт
	var h = heroes[lead]; var at: Vector2 = [F_TOWN + Vector2(-1.6, -1.2), F_CHURCH + Vector2(-1.8, 1.4), F_HUT + Vector2(1.8, 2.0)].pick_random()
	for i in 30:
		var q: Vector2 = at * T + Vector2.from_angle(randf() * TAU) * randf_range(0.0, 0.6 * T)
		if free_at(q) and surface(q) != 3 and q.distance_to(h.p) > 140.0:
			var u = add_unit("mimic", 1, q, {"hp": hp_of("mimic", level), "lvl": level, "sleep": true, "spd": 62.0, "boss": true}); u.ac = ac_of("mimic", level); u.dash_cd = 4.0
			u.face = Vector2(1, 1).normalized(); u.set_meta("wild", "mimic"); return
func leshy_spawn() -> void: egg_spawn("leshy")   # леший стоит у тропы или у одной из лесных примет
func egg_spawn(k: String) -> void:
	var h = heroes[lead]; var at: Array = F_ROAD.slice(4) + [F_CAMP, F_SKEL, F_RUINS, F_GRAVES, F_SWAMP, F_OWL, F_WEST, F_CHURCH]
	for i in 40:
		var q: Vector2 = at.pick_random() * T + Vector2.from_angle(randf() * TAU) * randf_range(55.0, 110.0)
		if free_at(q) and surface(q) != 3 and q.distance_to(h.p) > 400.0:
			var u = add_unit(k, 2, q, {"hp": 99.0, "sleep": true, "spd": 0.0}); u.set_meta("wild", k)
			u.set_meta("t", -1.0)
			return
func wild_ai(u, dt: float) -> void:
	var h = heroes[lead]
	match u.get_meta("wild"):
		"mimic":
			for o in heroes:
				if not o.down and o.p.distance_to(u.p) < 58.0:   # подошли вплотную: крышка-пасть распахивается
					u.sleep = false; u.remove_meta("wild"); u.face = (o.p - u.p).normalized(); u.cd = 0.35; u.play_attack(); bosses.append(u)
					u.set_meta("tongue_cd", tm + 3.0); u.set_meta("coin_cd", tm); u.set_meta("slam_cd", tm)
					snd("chomp", 3); shake = 3.0; nums.append({"p": w2s(u.p) + Vector2(0, -40), "t": 1.2, "s": "МИМИК!", "c": Color("ff6a50")})
					return
		"leshy": leshy_ai(u, h, dt)
func leshy_ai(u, h, dt: float) -> void:   # пошли в его сторону - рассыпается кучей мха и трухлявых веток (кадры 10-14) и так и лежит
	var t: float = u.get_meta("t")
	if t < 0.0:
		var d: float = h.p.distance_to(u.p); var d0: float = u.get_meta("d0", d); u.set_meta("d0", d)
		u.face = (h.p - u.p).normalized()   # стоит и смотрит на отряд
		if (d < 180.0 and d < d0 - 0.05) or d < 70.0: u.set_meta("t", 0.0); snd("rustle", 2)
		return
	if t > 2.0: return
	t += dt; u.set_meta("t", t); u.fix_fr = 10 + mini(4, int(t / 0.26))
# ---------------- лесные мелочи: ветки, палки, мох, грибы, шишки, камни, валуны (атлас assets/fdecor.png, 16 штук по 40x40, якорь 20,36)
# Раскладка одна и та же при каждом входе (зерно). Спрайты живут только на загруженных квадратах леса и прячутся за деревьями фона по глубине.
const DECOR_W := [4, 3, 3, 4, 3, 2, 3, 2, 3, 1, 1, 2, 1, 1, 2, 3]   # частота каждой мелочи
const DECOR_FLAT := [0, 1, 2, 3, 4, 5, 8, 15]   # лежат на земле (под героями), остальные стоят в ysort
const DECOR_BIG := [9, 10, 12, 13]              # валуны, пень, хворост - только у деревьев, не посреди тропы
var decor: Array = []       # [точка на полу, кадр, отразить]
var decor_by := {}          # квадрат -> индексы decor
var decor_ck := {}          # квадрат -> [спрайты]
var decor_sh: Shader = null
func decor_build() -> void:
	decor_clear(); decor.clear(); decor_by.clear()
	if decor_sh == null: decor_sh = load("res://shaders/decor.gdshader")
	var g := RandomNumberGenerator.new(); g.seed = 2026
	var tot := 0
	for w in DECOR_W: tot += w
	var keep := [F_START, F_TOWN, F_HUT, F_CAMP, F_SWAMP, F_OWL, F_SKEL, F_RUINS, F_GRAVES, F_CHURCH, F_WEST, F_NOTE4, SEAL_ZONE]
	var sz := float(info.chunk[0])
	for i in 4200:
		var q := Vector2(g.randf() * walk.get_width() * 3.0, g.randf() * walk.get_height() * 3.0)
		var r := g.randi() % tot; var k := 0
		while r >= DECOR_W[k]: r -= DECOR_W[k]; k += 1
		var fl := g.randf() < 0.5
		if not free_at(q) or surface(q) == 3: continue
		var bad := false
		for c in keep:
			if q.distance_to(c * T) < 2.4 * T: bad = true; break
		if bad: continue
		if k in DECOR_BIG:
			var near := false
			for a in 6:
				if not free_at(q + Vector2.from_angle(a * TAU / 6) * 16.0): near = true
			if not near: continue
		decor.append([q, k, fl])
		var ck := Vector2i((w2s(q) / sz).floor())
		if not decor_by.has(ck): decor_by[ck] = []
		decor_by[ck].append(decor.size() - 1)
func decor_clear() -> void:
	for k in decor_ck:
		for s in decor_ck[k]: s.queue_free()
	decor_ck.clear()
func decor_step() -> void:
	if decor.is_empty(): return
	for k in chunks:
		var on: bool = chunks[k].st == 2
		if on and not decor_ck.has(k): decor_ck[k] = _decor_make(k)
		elif not on and decor_ck.has(k):
			for s in decor_ck[k]: s.queue_free()
			decor_ck.erase(k)
func _decor_make(k: Vector2i) -> Array:
	var out := []; var c: Dictionary = chunks[k]; var t := tex("fdecor")
	for i in decor_by.get(k, []):
		var d: Array = decor[i]; var flat: bool = d[1] in DECOR_FLAT
		var s := Sprite2D.new(); s.texture = t; s.hframes = 16; s.frame = d[1]; s.centered = false; s.offset = Vector2(-20, -36); s.flip_h = d[2]
		s.position = w2s(d[0]).round()
		var m := ShaderMaterial.new(); m.shader = decor_sh; s.material = m
		m.set_shader_parameter("depth_tex", c.m.get_shader_parameter("depth_tex")); m.set_shader_parameter("room_size", c.m.get_shader_parameter("room_size")); m.set_shader_parameter("origin", c.s.position)
		m.set_shader_parameter("d_range", float(info.get("drange", 2400.0))); m.set_shader_parameter("feet", s.position); m.set_shader_parameter("feet_d", (d[0].x + d[0].y) * 0.61237)
		m.set_shader_parameter("is_flat", flat); var l := light_at(d[0]); m.set_shader_parameter("light", Vector3(l.r, l.g, l.b))
		(ground if flat else ysort).add_child(s); out.append(s)
	return out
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
	var sh = hero_by(ui.sfilt())   # зелье кладётся выбранному в магазине герою
	if it.get("use", false) and (sh == null or free_pocket(sh).is_empty()): ui.smsg = "Некуда сложить: у героя заняты оба кармана."; snd("fail", -6); return
	if it.get("cls", "") != "" and not heroes.any(func(h): return h.key == it.cls): ui.smsg = "Это для героя, которого нет в отряде."; snd("fail", -6); return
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
		if it.get("use", false):   # куда положить зелье - выбирает игрок
			var sh = hero_by(ui.sfilt()); var fr := []
			for k in 2:
				if pockets(sh)[k] == "": fr.append([sh, k])
			if fr.size() == 1: _put(fr[0], it.id)
			elif fr.size() > 1:
				ui.choose("%s: в какой карман?" % Story.NAMES[sh.key], fr.map(func(q): return "Карман " + pocket_key(q[1])), func(c: int): _put(fr[c], it.id); save_game())
		else: var inv: Array = flags.get("inv", []); inv.append(it.id); flags.inv = inv; ped_patches()
		gain(HAGGLE_XP)
		ui.smsg = ("Ох, глаза у вас какие... Ладно, по базовой цене." if nat == 20 else Story.TRADER_WIN.pick_random()); ui.toast("Куплено: %s за %d" % [it.n, pay]); snd("ok")
		if not it.get("use", false): bought(it.id)
	else:
		p[it.id] = price(i) + up; flags.price = p
		if nat == 1: flags.confuse = true
		ui.smsg = Story.TRADER_LOSE.pick_random() % price(i) + (" Вы что-то растерялись." if nat == 1 else "")
	save_game()
func loot(e) -> void:   # монеты за врага
	var c: int = COIN_KILL.get(e.key, 0)
	if C.get(e.key, {}).has("w"): c = int(round(5.0 * e.lvl * float(C[e.key].w))) + (30 if e.key == "mimic" else 0)   # лесные мобы: 5 x уровень x вес; у мимика ещё и то, что лежало в сундуке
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
	points = [{"p": Vector2(26.2, 18.2) * T, "t": "Ехать к базе культистов", "f": func(): say(Story.ROAD, func(): ui.travel(dn.ROAD_H, "Дорога к базе культистов", func(): go(enter_village))), "exit": true}]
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
	u.ti = 1.15 if phase == "ambush" else 3.4; strikes += 1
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
	var dc := 15 if razor else 10; var o := [Story.DWARF_OPT[0] % [sg.call(C[k].cha), dc]]; var act := ["talk"]
	if razor: o.append(Story.DWARF_OPT[1] % [sg.call(C[k].dex), 10]); act.append("razor")
	o.append(Story.DWARF_OPT[2]); act.append("no")
	ui.choose("Бросает %s" % Story.NAMES[k], o, func(i):
		talk_cd = 1.2
		if act[i] == "talk":
			check("УБЕЖДЕНИЕ", dc, C[k].cha, func(ok):
				if ok: dwarf_calm()
				else: say(Story.DWARF_FAIL, rampage))
		elif act[i] == "razor":
			check("ЛОВКОСТЬ РУК", 10, C[k].dex, func(ok):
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
	if bot and OS.get_environment("BOT_UNLUCK") != "": d = 1   # тест: бот проваливает проверки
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
	flags.ch2 = true; load_room("forest"); set_phase("room"); place(at, d); seal_build(); wild_build()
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
func enter_end2() -> void:   # "продолжить" после конца главы 2: снова экран конца (с него - глава 3)
	lair("lair_lab", Vector2(8.6, 4.4), Vector2(0, -1)); later(0.1, finish2)
# ================================================================ глава 3 "Тиран"
# Темница (исходники/lore5.py dungeon, 14 x 10): клетки вдоль стены y=0, в средней - герцог Арион за невидимым барьером.
# Варвар и заклинатель пробуют снять барьер - всегда ПРОВАЛ. Красная арка в стене x=0 ведёт в огромный коридор (lore5.py corridor):
# дорожка, статуи первых культистов и Бафомета. В конце у врат сидит культист Карпо де Бронтон (листы karposit - сидит, karpo - ходит):
# встаёт, ковыляет навстречу, отговаривает. Проверка удачи - послушать его (огонь сам переносит к Бафомету) или убить и войти.
# Дальше зал Бафомета (комната altar из главы 2).
const D_ARION := Vector2(6.0, 1.05)    # герцог в клетке (за решёткой: ставится без near_free)
const D_CELL := Vector2(6.0, 3.0)      # перед его клеткой
const D_BARRIER := [Vector2(5.0, 2.2), Vector2(7.0, 2.2)]   # линия решётки клетки Ариона: на ней рисуется барьер
const D_START := Vector2(1.4, 7.8)     # вход из лаборатории
const D_DOOR := Vector2(0.9, 4.2)      # красная арка в коридор
const D_SKELS := [Vector2(2.0, 3.0), Vector2(10.0, 3.0)]   # клетки со скелетами (перед решёткой)
const D_EMPTY := Vector2(12.0, 3.0)
const BARRIER_H := 46.0
var arion = null
var barrier_a := 0.0       # вспышка барьера: 1 при ударе, гаснет
func start_ch3() -> void:   # с экрана конца второй главы
	state = "titles"; clear_field(); end_kind = 2
	ui.titles(Story.TITLES3, func(): state = "play"; retry = enter_c3; enter_c3(); ui.fade = 1.0; save_game())
func dungeon() -> void:
	flags.ch3 = true; load_room("dungeon"); set_phase("room"); barrier_a = 0.0
	arion = npc("arion", D_ARION, []); arion.p = D_ARION * T; arion.face = Vector2(0, 1)
func enter_c3() -> void:
	dungeon(); place(D_START, Vector2(1, -0.4)); ui.objective = "Темница. Осмотритесь"
	points = [{"p": pt(D_CELL.x, D_CELL.y), "t": "Подойти к живому", "f": arion_talk}]
	cell_points(); say(Story.DUNGEON_IN)
func cell_points() -> void:
	for i in D_SKELS.size():
		var v: Vector2 = D_SKELS[i]; points.append({"p": pt(v.x, v.y), "t": "Клетка со скелетом", "f": look.bind("cell%d" % i, Story.CELL_SKEL[i]), "keep": true})
	points.append({"p": pt(D_EMPTY.x, D_EMPTY.y), "t": "Пустая клетка", "f": look.bind("cell_e", Story.CELL_EMPTY), "keep": true})
func arion_talk() -> void:
	points = []; achieve("arion"); arion.face = (heroes[lead].p - arion.p).normalized(); cam_to = w2s(arion.p)
	say(Story.ARION_HI, func(): cam_to = null; barb_try())
func hero_of(k: String):
	for h in heroes:
		if h.key == k: return h
	return null
func doomed_roll(title: String, h, mod: int, cb: Callable) -> void:   # бросок, который всегда проваливается: барьер не снять
	var d := randi_range(1, 20)
	ui.roll(title, -1, [{"k": h.key, "d": d, "m": mod, "ok": false, "t1": "%d + %d = %d" % [d, mod, d + mod], "t2": "ПРОВАЛ"}], cb)
func barrier_hit(h, cb: Callable) -> void:   # герой подлетает к решётке, барьер вспыхивает и отбрасывает его
	var tgt := Vector2(clampf(h.p.x, D_BARRIER[0].x * T + 6, D_BARRIER[1].x * T - 6), D_BARRIER[0].y * T + 12)
	var dir: Vector2 = (tgt - h.p).normalized(); h.face = dir; h.dash = 0.3; h.dashv = dir * maxf(160.0, h.p.distance_to(tgt) / 0.3); h.play_attack(); snd("swing", 0, 0.9)
	later(0.3, func():
		barrier_a = 1.0; snd("bolt", 0, 0.5); snd("boom", -6, 1.6); shake = 6; ui.flash = 0.35
		for k in 2: ring(tgt, 26 + k * 22, Color("7fd8ff"), 0.5 + k * 0.2)
		burst(tgt, Color("9fe6ff"), 26); h.dash = 0.0; h.kb = Vector2(0, 1) * 260; h.stun = 0.8; h.flash = 0.6
		later(1.0, cb))
func barb_try() -> void:
	var b = hero_of("barbarian")
	if b == null: magic_try(); return
	say([["barbarian", Story.BARB_SHOUT]], func():
		doomed_roll("СИЛА: %s" % Story.NAMES["barbarian"], b, int(C.barbarian.b), func():
			say(Story.BARB_RUN, func(): barrier_hit(b, func(): say([["barbarian", Story.BARB_OUCH]], magic_try)))))
func magic_caster():   # кто пробует снять барьер магией: маг, жрец, некромант или носитель книги о рунах
	for k in ["mage", "cleric", "necro"]:
		var h = hero_of(k)
		if h != null: return h
	if flags.has("book"): return heroes[lead]
	return null
func magic_try() -> void:
	var m = magic_caster()
	if m == null: say(Story.NOMAGIC_SEAL, arion_left); return
	var bk: bool = not (m.key in ["mage", "cleric", "necro"])
	say([[m.key, Story.MAGIC_FEEL_BOOK if bk else Story.MAGIC_FEEL]], func():
		doomed_roll("МАГИЯ: %s" % Story.NAMES[m.key] + (" (книга)" if bk else ""), m, prof(), func():
			barrier_hit(m, func(): say(Story.MAGIC_BOOM + [[m.key, Story.MAGIC_CURSE], [m.key, Story.MAGIC_SEAL]], arion_left))))
func arion_left() -> void:
	say(Story.ARION_LEFT, func(): flags.arion_met = true; gain(40); retry = enter_c3_met; save_game(); dungeon_free())
func enter_c3_met() -> void:   # продолжение после разговора с герцогом
	dungeon(); place(D_CELL + Vector2(0, 1.2), Vector2(-1, 0)); dungeon_free()
func dungeon_free() -> void:
	ui.objective = "Красная арка в конце темницы"
	points = [{"p": pt(D_DOOR.x + 0.5, D_DOOR.y), "t": "Идти дальше", "f": func(): say(Story.DUNGEON_OUT, func(): go(enter_corridor)), "exit": true},
		{"p": pt(D_CELL.x, D_CELL.y), "u": arion, "t": "Поговорить с герцогом", "f": func(): say(Story.ARION_AGAIN), "keep": true}]
	cell_points()
# ---------------- огромный коридор: вход с открытого края (x=26), врата в стене x=0, у них на плите сидит Карпо
const C_START := Vector2(24.6, 3.5)
const C_KARPO := Vector2(2.0, 1.9)      # на каменной плите (lore5.py KARPO)
const C_MEET := Vector2(6.0, 3.5)       # отсюда его видно: он встаёт
const C_GATE := Vector2(1.0, 3.5)
var karpo = null
func enter_corridor() -> void:
	flags.ch3 = true; load_room("corridor"); set_phase("room"); place(C_START, Vector2(-1, 0)); retry = enter_corridor; save_game()
	ui.objective = "Идите по дорожке к вратам"
	karpo = add_unit("karposit", 0, C_KARPO * T, {"hp": 50.0, "sleep": true, "spd": 26.0}); karpo.p = C_KARPO * T; karpo.face = Vector2(1, 0.5).normalized()
	points = [{"p": pt(C_MEET.x, C_MEET.y), "t": "Подойти к старику", "f": karpo_rise},
		{"p": pt(4.4, 2.2), "t": "Статуя культиста", "f": look.bind("st_cult", Story.STATUE_CULT), "keep": true},
		{"p": pt(7.8, 2.2), "t": "Статуя Бафомета", "f": look.bind("st_baph", Story.STATUE_BAPH), "keep": true}]
	if not flags.has("corridor"): flags.corridor = true; say(Story.CORRIDOR_IN)
func karpo_rise() -> void:   # сидел - встаёт (лист karpo) и ковыляет к отряду
	points = []; ui.objective = ""; cam_to = w2s(karpo.p)
	say(Story.TRAMP_IN, func():
		var q: Vector2 = karpo.p; kill_node(karpo); snd("swing", -10, 0.6)
		karpo = npc("karpo", q / T, [], 26.0); karpo.p = near_free(q + Vector2(14, 6)); karpo.face = (heroes[lead].p - karpo.p).normalized()
		karpo.chase = func(): karpo.chase = Callable(); tramp_talk())
func tramp_talk() -> void:
	cam_to = w2s(karpo.p)
	say(Story.TRAMP, func():
		cam_to = null
		check(Story.LUCK_TITLE, Story.LUCK_DC, 0, func(ok):
			flags.tramp_done = true; flags.tramp_ok = ok
			if ok: achieve("listen"); say(Story.LUCK_OK, func(): hell_fire(enter_throne))
			else: say(Story.LUCK_FAIL, tramp_kill)))
func tramp_kill() -> void:
	achieve("tramp"); var h = heroes[lead]; var g = karpo
	h.p = near_free(g.p + (h.p - g.p).normalized() * 18); h.face = (g.p - h.p).normalized(); h.play_attack(); snd("swing", 0, 0.8)
	later(0.15, func(): snd("hit", 0, 0.7); slash(g.p, h.face); gore(g.p, 16); burst(g.p, Color("a01822"), 12); g.flash = 0.8; g.dead = true)
	later(1.4, func(): say(Story.LUCK_KILL, func(): hell_fire(enter_throne)))
func hell_fire(f: Callable) -> void:   # адский огонь накрывает отряд и переносит в зал Бафомета
	set_phase("cut"); snd("boom", 2, 0.5); snd("bolt", -2, 0.4); shake = 10; ui.flash = 0.8
	for h in heroes: burst(h.p, Color("ff6a2a"), 24); ring(h.p, 30, Color("ff9a3a"), 0.6)
	later(0.9, func(): go(f))
var baph = null
func enter_throne() -> void:   # зал Бафомета: он на троне у стены x=0 (исходники/lore4.py altar)
	flags.ch3 = true; load_room("altar"); set_phase("cut"); ui.objective = ""; points = []
	baph = add_unit("baphomet", 0, Vector2(2.3, 7.0) * T, {"hp": 999.0, "sleep": true, "boss": true}); baph.face = Vector2(1, 0)
	place(Vector2(7.0, 7.2), Vector2(-1, 0)); cam_to = w2s(Vector2(4.6, 7.0) * T)
	for h in heroes: h.face = (baph.p - h.p).normalized()
	ui.flash = 0.6; shake = 4
	var ok: bool = flags.get("tramp_ok", true)
	later(0.8, func(): say(Story.BAPH_LUCK if ok else Story.BAPH_FAIL, func():
		if not ok: kneel()
		say(Story.BAPH_INTRO, baph_talk)))
func baph_talk() -> void:   # общий разговор обеих веток: кто вы такие, зачем герцог, сделка
	achieve("tyrant"); retry = enter_baph_talk; save_game()
	say(Story.BAPH_TALK, func(): ui.choose("КТО ВЫ?", Story.BAPH_WHO, func(i):
		achieve("merc" if i == 0 else "guard")
		say(Story.BAPH_MERC if i == 0 else Story.BAPH_GUARD, func(): say(Story.BAPH_WHY, func():
			ui.choose("СДЕЛКА С БАФОМЕТОМ", Story.BAPH_DEAL, func(j):
				for h in heroes: h.stun = 0.0
				if bot and OS.get_environment("BOT_DEAL") != "": j = 0
				if j == 0: baph_deal()
				else: say(Story.BAPH_REFUSE, func(): retry = enter_bossfight; save_game(); baph_rise()))))))
func enter_baph_talk() -> void:   # чекпойнт: снова перед троном, сразу к разговору
	throne_room(); later(0.6, baph_talk)
func throne_room() -> void:
	flags.ch3 = true; load_room("altar"); set_phase("cut"); ui.objective = ""; points = []
	baph = add_unit("baphomet", 0, Vector2(2.3, 7.0) * T, {"hp": 999.0, "sleep": true, "boss": true}); baph.face = Vector2(1, 0)
	place(Vector2(7.0, 7.2), Vector2(-1, 0)); cam_to = w2s(Vector2(4.6, 7.0) * T)
	for h in heroes: h.face = (baph.p - h.p).normalized()
# ---------------- ПРИНЯТЬ: рукопожатие, портал в ад, плохая концовка
var cutw: Array = []   # постановочная ходьба: [{u, q, cb}]
func walk_cut(u, q: Vector2, cb: Callable, free := false) -> void: cutw.append({"u": u, "q": q, "cb": cb, "free": free})
func _cutw(dt: float) -> void:
	for w in cutw.duplicate():
		var u = w.u
		if not is_instance_valid(u): cutw.erase(w); continue
		if u.p.distance_to(w.q) < 5: cutw.erase(w); u.moving = false; w.cb.call(); continue
		if w.free: u.face = (w.q - u.p).normalized(); u.p += u.face * minf(28.0 * dt, u.p.distance_to(w.q))   # сквозь открытую решётку, без поиска пути
		else: walk_to(u, w.q, dt, 0.8)
		u.moving = true
func baph_deal() -> void:
	achieve("deal"); lock = true; var h = heroes[lead]
	say(Story.BAPH_ACCEPT)
	walk_cut(h, near_free(baph.p + Vector2(24, 0)), func():
		h.face = (baph.p - h.p).normalized(); baph.face = -h.face; baph.play_attack(); h.play_attack(); snd("hit", -6, 0.5); burst(h.p.lerp(baph.p, 0.5), Color("ff4a2a"), 10)
		later(1.0, func(): say(Story.BAPH_PORTAL, hell_portal)))
var portal := Vector2.ZERO
var portal_t := -1.0
func hell_portal() -> void:   # пол разверзается под отрядом: кольца огня, героев затягивает в центр
	var c := Vector2.ZERO
	for h in heroes: c += h.p
	portal = c / heroes.size(); portal_t = 0.0; shake = 8; snd("boom", 2, 0.4); ui.flash = 0.5
	for k in 4: later(0.35 * k, func(): ring(portal, 30 + 22 * k, Color("ff3a1a"), 0.9); snd("bolt", -4, 0.3 + 0.1 * k))
	for h in heroes: h.stun = 999.0
	if bot: later(1.0, func(): shot("portal"))
	later(2.4, func(): ui.flash = 1.0; snd("boom", 4, 0.3); later(0.3, bad_end))
func _portal(dt: float) -> void:
	if portal_t < 0: return
	portal_t += dt
	if randf() < dt * 40: part(portal + Vector2.from_angle(randf() * TAU) * randf_range(4, 60), Vector2.ZERO, 0.6, [Color("ff3a1a"), Color("ff9a3a"), Color("2a0a0a")].pick_random(), 6.0, 50.0)
	for h in heroes:   # затягивает по спирали, тела темнеют и исчезают
		var d: Vector2 = portal - h.p
		h.p += (d * 0.9 + d.orthogonal() * 1.4) * dt * minf(1.0, portal_t * 0.5)
		h.modulate.a = clampf(1.0 - (portal_t - 1.5) * 1.2, 0.0, 1.0)
func bad_end() -> void:
	if switching: return
	retry = enter_bad_end; save_game(); portal_t = -1.0
	switching = true; set_phase("end"); end_kind = 5
	ui.fade_out(func():
		switching = false; state = "end"
		for h in heroes: h.modulate.a = 1.0; h.stun = 0.0
		ui.titles(Story.END_BAD, func(): ui.end_t = 0.01))
func enter_bad_end() -> void: enter_throne_quiet(); later(0.1, bad_end)
# ---------------- ОТКАЗАТЬСЯ: бой с Бафометом
func enter_bossfight() -> void:   # чекпойнт перед боем
	throne_room(); say(Story.BAPH_AGAIN, baph_rise)
func baph_rise() -> void:
	for h in heroes: h.stun = 0.0
	say(Story.BAPH_RISE, func():
		var m := baph_mod(); var L := level + 1
		baph.sleep = false; baph.team = 1; baph.lvl = L; baph.maxhp = (520.0 + 90.0 * level) * m.hp * (float(OS.get_environment("BOT_BOSSHP")) if bot and OS.get_environment("BOT_BOSSHP") != "" else 1.0); baph.hp = baph.maxhp; baph.ac = 15 + level / 4; baph.spd = 46.0
		baph.set_meta("dmg", m.dmg); baph.cd = 1.5; baph.st = ""; baph.st_t = 0.0; baph.dash_cd = 4.0; baph_hazards_reset()
		bosses.append(baph); snd("horn", 0, 0.7); shake = 8; ui.flash = 0.4; burst(baph.p, Color("ff4a2a"), 40); ring(baph.p, 70, Color("ff6a2a"), 0.6)
		if bot: print("BOSS baph hp=%d lvl=%d" % [baph.hp, L]); later(5.0, func(): shot("boss_fight")); later(9.0, func(): shot("boss_fight2"))
		cam_to = null; fight([], baph_won); ui.objective = "Победите Бафомета")
func baph_threat(u) -> bool:   # спутники видят замах косы Бафомета и отходят из круга, выходят из лавы
	if lava.size() > 0 and lava_away(u): return true
	if baph_live() and u.p.distance_to(baph.p) < HOT_R * T + 14 and (u.get_meta("heat", 0.0) >= HOT_T * 0.8 or u.get_meta("cool", false)):   # жар почти полный: отойти и остыть
		u.set_meta("cool", u.get_meta("heat", 0.0) > 0.8); walk_to(u, baph.p + (u.p - baph.p).normalized() * (HOT_R * T + 30), get_process_delta_time(), 1.3); return true
	if u.get_meta("cool", false) and u.get_meta("heat", 0.0) <= 0.8: u.set_meta("cool", false)
	if baph == null or not is_instance_valid(baph) or baph.dead or baph.st != "sweep" or u.p.distance_to(baph.p) > 72: return false
	walk_to(u, baph.p + (u.p - baph.p).normalized() * 90, get_process_delta_time(), 1.3); return true
func bd(L: int, n: int, d: int) -> float: return roll(n * dice_l(L), d, mod_l(L)) * 0.7 * float(baph.get_meta("dmg", 1.0))
func baph_ai(u, dt: float) -> void:   # Бафомет: взмах косы, когти, огненный залп, прыжок (обвал, жар, лава и орда - в baph_hazards)
	var e = nearest(u, 900.0)
	if e == null: return
	var L: int = u.lvl; var d: float = u.p.distance_to(e.p); var to_e: Vector2 = (e.p - u.p).normalized()
	var rage: bool = u.hp < u.maxhp * 0.5; var k := 0.7 if rage else 1.0
	if rage and not u.has_meta("raged"):
		u.set_meta("raged", true); nums.append({"p": w2s(u.p) + Vector2(0, -70), "t": 1.6, "s": Story.BAPH_HALF, "c": Color("ff5a3a")}); shake = 8; snd("horn", 0, 0.6); aoe(u.p, 80, bd(L, 1, 8), 1, 0.6, Color("ff4a2a")); u.spd = 58.0
	if u.st != "":   # замах: удар приходит после телеграфа, от него можно уйти
		u.st_t -= dt
		if u.st_t > 0: return
		var s: String = u.st; u.st = ""; u.play_attack()
		match s:
			"sweep":   # коса: круг вокруг себя
				snd("swing", 2, 0.5); shake = 5
				for a in 10: slash(u.p + Vector2.from_angle(a * TAU / 10) * 30, Vector2.from_angle(a * TAU / 10))
				hz_tag = "sweep"; aoe(u.p, 58, bd(L, 1, 10), 1, 0.5, Color("ff3a28")); hz_tag = ""
			"leap":   # приземление после прыжка
				shake = 9; snd("boom", 0, 0.5); hz_tag = "leap"; aoe(u.p, 64, bd(L, 2, 8), 1, 0.8, Color("ff6a2a")); hz_tag = ""
		u.cd = 1.6 * k; return
	u.face = to_e
	if u.cd > 0:
		if d > 46: walk_to(u, e.p, dt)
		return
	var r := randf()
	if d < 56:   # вблизи: взмах косы по кругу или удар когтями по одному
		if r < 0.45: u.st = "sweep"; u.st_t = 0.9 * k; u.tele = u.st_t; ring(u.p, 58, Color("ff2a1a"), u.st_t); snd("swing", -4, 0.4)
		else:
			u.play_attack(); snd("swing", -2, 0.6); slash(u.p + to_e * 14, to_e)
			var c := lv({"atk": 5, "n": 1, "d": 8, "b": 3}, L); c.b = int(c.b * float(u.get_meta("dmg", 1.0))); hz_tag = "claw"; strike(c, e, to_e * 120); hz_tag = ""
			u.cd = 1.7 * k
		return
	elif d > 110 and u.dash_cd <= 0 and r < 0.5:   # прыжок к дальней цели: место приземления видно заранее
		var q: Vector2 = near_free(e.p); u.dash_cd = 7.0 * k; u.dash = 0.45; u.dashv = (q - u.p) / 0.45; u.inv = 0.45; u.st = "leap"; u.st_t = 0.08; ring(q, 64, Color("ff2a1a"), 0.9); snd("swing", 0, 0.4)
	else:   # огненный залп веером (только издалека: вблизи все сгустки достались бы одному)
		u.play_attack(); snd("bolt", 0, 0.5)
		var n := 7 if rage else 5
		for i in n: shoot(u, to_e.rotated((i - (n - 1) * 0.5) * 0.3), "fire", bd(L, 1, 4), 130.0)
		u.cd = 2.2 * k
func baph_won() -> void:
	achieve("slayer"); gain(300); flags.baph_dead = true; set_phase("cut"); ui.objective = ""; shake = 10; snd("boom", 2, 0.4)
	cam_to = w2s(baph.p); burst(baph.p, Color("ff6a2a"), 60); ring(baph.p, 90, Color("ff9a3a"), 0.8)
	if bot: shot("boss_dead")
	later(1.2, func(): say(Story.BAPH_DOWN, func(): lava.clear(); go(enter_rescue)))
# ---------------- хорошая концовка: возвращение в темницу, герцог свободен, кадры-затычки, ФИНАЛ
func enter_rescue() -> void:
	dungeon(); set_phase("cut"); ui.objective = ""; points = []; place(D_CELL + Vector2(0, 1.4), Vector2(0, -1)); retry = enter_rescue; save_game()
	cam_to = w2s(D_CELL * T)
	later(0.6, func(): say(Story.RESCUE_IN, func(): say(Story.RESCUE_OPEN, func():
		snd("swing", -4, 0.5); burst(D_CELL * T + Vector2(0, -0.8 * T), Color("c8b89a"), 14)
		walk_cut(arion, D_CELL * T, arion_out, true))))
func arion_out() -> void:   # герцог вышел из клетки
	arion.face = (heroes[lead].p - arion.p).normalized(); achieve("rescue"); gain(100)
	say(Story.ARION_FREE, finale)
func finale() -> void:
	if switching: return
	retry = enter_finale; save_game()
	switching = true; set_phase("end"); end_kind = 6
	ui.fade_out(func(): switching = false; state = "end"; ui.titles(Story.FINAL_SLIDES + Story.END_WIN, func(): ui.end_t = 0.01))
func enter_finale() -> void: dungeon(); set_phase("cut"); place(D_CELL + Vector2(0, 1.4), Vector2(0, -1)); later(0.1, finale)
func kneel() -> void:   # героев насильно ставят на колени
	snd("boom", 0, 0.6); shake = 6
	for h in heroes: h.stun = 999.0; h.flash = 0.5; burst(h.p, Color("ff4a2a"), 10)
func finish3() -> void:
	if switching: return
	retry = enter_end3; save_game(); achieve("tyrant")
	switching = true; set_phase("end"); end_kind = 4
	ui.fade_out(func(): switching = false; state = "end"; ui.titles(Story.END3, func(): ui.end_t = 0.01))
func enter_end3() -> void:   # "продолжить" после встречи с Бафометом: снова экран "продолжение следует"
	enter_throne_quiet(); later(0.1, finish3)
func enter_throne_quiet() -> void: flags.ch3 = true; load_room("altar"); set_phase("cut"); place(Vector2(7.0, 7.2), Vector2(-1, 0))
# ---------------- механики боя с Бафометом (тз «БАФОМЕТ. ГЛАВА 3»)
# 1. обвал с потолка: снаряды падают по областям (у героев и по залу)
# 2. ГОРЯЧИЕ РУКИ: рядом с боссом (5 м = 3,3 клетки) копится жар; от 5 с подряд - небольшой урон каждую секунду
# 3. ЛАВА: раз в секунду 20% - лужа лавы у края или в углу зала, 5% - у босса или в центре; живёт 12 с, потом гаснет и появляется в другом месте
# 4. ОРДА-ЧЕХАРДА: раз в 25 с встают двое случайных: культист, маг культа, жрец, скелет или призрак
const HOT_R := 3.3          # клеток: 5 метров (клетка ~1,5 м по росту героя)
const HOT_T := 5.0          # с до первого ожога
const LAVA_LIFE := 12.0
const HORDE_CD := 25.0
const HORDE := ["cultist", "cultmage", "cultpriest", "skeleton", "wraith"]
var lava: Array = []        # {p, r, t, edge}
var lava_roll := 0.0
var horde_cd := 0.0
var drop_cd := 0.0
func baph_hazards_reset() -> void:
	lava.clear(); lava_roll = 1.0; horde_cd = 15.0; drop_cd = 5.0
	for h in heroes: h.set_meta("heat", 0.0); h.set_meta("burn", 1.0); h.set_meta("lava_t", 0.0)
func baph_live() -> bool: return baph != null and is_instance_valid(baph) and not baph.dead and baph.team == 1 and phase == "wave"
func baph_hazards(dt: float) -> void:
	if not baph_live(): return
	var rage: bool = baph.hp < baph.maxhp * 0.5; var L: int = baph.lvl
	# 2. горячие руки
	for h in heroes:
		if h.down or h.dead: continue
		var heat: float = h.get_meta("heat", 0.0)
		if h.p.distance_to(baph.p) < HOT_R * T:
			heat += dt
			if heat >= HOT_T:
				var b: float = h.get_meta("burn", 1.0) - dt
				if b <= 0: b = 1.0; hz_tag = "hot"; hurt(h, 2.0, Vector2.ZERO); hz_tag = ""; nums.append({"p": w2s(h.p) + Vector2(0, -46), "t": 0.6, "s": "ЖАР", "c": Color("ff8a2a")})
				h.set_meta("burn", b)
			if heat > HOT_T * 0.6 and randf() < dt * 10: part(h.p + Vector2(randf_range(-6, 6), randf_range(-4, 4)), Vector2.ZERO, 0.5, Color("ff7a2a"), 8.0, 40.0)
		else: heat = maxf(0.0, heat - dt * 2.0); h.set_meta("burn", 1.0)
		h.set_meta("heat", minf(heat, HOT_T + 1.0))
	# 3. лава
	lava_roll -= dt
	if lava_roll <= 0:
		lava_roll = 1.0
		if randf() < 0.20 and lava.filter(func(q): return q.edge).size() < 4: lava_add(true)
		if randf() < 0.05 and lava.filter(func(q): return not q.edge).size() < 2: lava_add(false)
	for q in lava:
		q.t -= dt
		if q.t <= 0: q.p = lava_spot(q.edge); q.t = LAVA_LIFE   # гаснет и поднимается в другом месте
		if randf() < dt * 6: part(q.p + Vector2.from_angle(randf() * TAU) * randf() * q.r * 0.8, Vector2.ZERO, 0.5, Color("ffb040") if randf() < 0.5 else Color("ff4a1a"), 2.0, 30.0)
	for h in heroes:
		if h.down or h.dead: continue
		var t: float = h.get_meta("lava_t", 0.0) - dt
		if in_lava(h.p) and lava_hot(h.p) and t <= 0: t = 0.5; hz_tag = "lava"; hurt(h, 2.0, Vector2.ZERO); hz_tag = ""; burst(h.p, Color("ff6a1a"), 4)
		h.set_meta("lava_t", maxf(t, 0.0))
	# 1. обвал с потолка
	drop_cd -= dt
	if drop_cd <= 0:
		drop_cd = randf_range(5.0, 8.0) * (0.7 if rage else 1.0); snd("boom", -8, 0.4); shake = maxf(shake, 2)
		var n := 4 if rage else 3
		var up := heroes.filter(func(o): return not o.down); up.shuffle()
		for h in up.slice(0, 2 if rage else 1): meteors.append({"p": near_free(h.p + Vector2.from_angle(randf() * TAU) * randf_range(0, 20)), "t": 1.2, "c": Color("ff5a2a"), "r": 28.0, "d": bd(L, 1, 6), "team": 1})
		for i in n: meteors.append({"p": near_free(Vector2(randf_range(1.5, info.wx / T - 1.5), randf_range(1.5, info.wy / T - 1.5)) * T), "t": 1.2 + randf() * 0.6, "c": Color("c8b89a"), "r": 26.0, "d": bd(L, 1, 6), "team": 1})
	# 4. орда-чехарда
	horde_cd -= dt
	if horde_cd <= 0:
		horde_cd = HORDE_CD; nums.append({"p": w2s(baph.p) + Vector2(0, -70), "t": 1.4, "s": Story.BAPH_CALL, "c": Color("ff9a5a")}); snd("horn", -2, 0.8); baph.play_attack()
		for i in 2:
			var k: String = HORDE.pick_random(); var c = spawn(k, 0.0, -1, 60.0)
			c.p = near_free(baph.p + Vector2.from_angle(randf() * TAU) * randf_range(40, 70)); burst(c.p, Color("b25cff") if k in ["skeleton", "wraith"] else Color("ff5a2a"), 16); ring(c.p, 20, Color("ff5a2a"), 0.4)
			if bot: print("HORDE %s" % k)
func lava_add(edge: bool) -> void: lava.append({"p": lava_spot(edge), "r": 30.0 if edge else 22.0, "t": LAVA_LIFE, "edge": edge})
func lava_spot(edge: bool) -> Vector2:   # у края или в углу зала - или рядом с боссом / в центре
	var W: float = info.wx; var H: float = info.wy
	for i in 40:
		var q: Vector2
		if edge:
			var s := randi() % 6
			if s == 0: q = Vector2(randf_range(1.0, 2.0) * T, randf_range(T, H - T))
			elif s == 1: q = Vector2(W - randf_range(1.0, 2.0) * T, randf_range(T, H - T))
			elif s == 2: q = Vector2(randf_range(T, W - T), randf_range(1.0, 2.0) * T)
			elif s == 3: q = Vector2(randf_range(T, W - T), H - randf_range(1.0, 2.0) * T)
			else: q = Vector2([1.6 * T, W - 1.6 * T].pick_random(), [1.6 * T, H - 1.6 * T].pick_random())   # углы
		else:
			var c: Vector2 = baph.p if baph_live() and randf() < 0.5 else Vector2(W, H) * 0.5
			q = c + Vector2.from_angle(randf() * TAU) * randf_range(0.6, 1.6) * T
		if free_at(q) and q.distance_to(heroes[lead].p) > 30: return q
	return Vector2(W, H) * 0.5
func in_lava(p: Vector2) -> bool:
	for q in lava:
		if p.distance_to(q.p) < q.r: return true
	return false
func lava_hot(p: Vector2) -> bool:   # лужа только появилась или уже гаснет - не жжёт
	for q in lava:
		if p.distance_to(q.p) < q.r and q.t < LAVA_LIFE - 0.6 and q.t > 0.4: return true
	return false
func lava_away(u) -> bool:   # спутники и бот выходят из лавы
	for q in lava:
		if u.p.distance_to(q.p) < q.r + 6: walk_to(u, q.p + (u.p - q.p).normalized() * (q.r + 24), get_process_delta_time(), 1.3); return true
	return false
func _hazards_ground() -> void:
	if room != "altar": return
	if baph_live(): _ell(ground, w2s(baph.p), HOT_R * T * 0.707, Color(1.0, 0.45, 0.1, 0.18 + 0.06 * sin(tm * 4)), 1.0)   # граница горячих рук
	for q in lava:
		var a := clampf(minf(LAVA_LIFE - q.t, q.t) / 0.6, 0.0, 1.0); var s := w2s(q.p)
		_fell(ground, s, q.r * 0.707 + 3, Color(0.3, 0.04, 0.0, 0.7 * a)); _fell(ground, s, q.r * 0.707, Color(1.0, 0.32, 0.05, 0.85 * a)); _fell(ground, s, q.r * 0.45, Color(1.0, 0.7, 0.2, (0.5 + 0.3 * sin(tm * 5 + q.p.x)) * a))
func _heat_bars() -> void:   # над героем полоска жара: полная - начинает жечь
	if not baph_live(): return
	for h in heroes:
		var heat: float = h.get_meta("heat", 0.0)
		if h.down or heat < 0.3: continue
		var s := w2s(h.p).round() + Vector2(-6, -40); fx.draw_rect(Rect2(s - Vector2(1, 1), Vector2(14, 3)), Color("0d0912")); fx.draw_rect(Rect2(s, Vector2(12 * minf(1.0, heat / HOT_T), 1)), Color("ffd04a") if heat < HOT_T else Color("ff3a1a"))
func _barrier_draw() -> void:   # невидимый барьер на решётке клетки герцога: еле заметное мерцание, при ударе - вспышка
	if room != "dungeon" or state != "play" or flags.has("baph_dead"): return
	var a := 0.09 + 0.04 * sin(tm * 2.3) + barrier_a * 0.6
	var p0 := w2s(D_BARRIER[0] * T); var p1 := w2s(D_BARRIER[1] * T); var up := Vector2(0, -BARRIER_H * 0.866)
	fx.draw_colored_polygon(PackedVector2Array([p0, p1, p1 + up, p0 + up]), Color(0.5, 0.85, 1.0, a * 0.5))
	for k in 7:   # бегущие по барьеру руны-искры
		var t := fposmod(tm * 0.35 + k / 7.0, 1.0); var q := p0.lerp(p1, fposmod(k * 0.37 + tm * 0.05, 1.0)) + up * t
		fx.draw_rect(Rect2(q.round(), Vector2(1, 2)), Color(0.75, 0.95, 1.0, (a + 0.08) * sin(t * PI)))
	fx.draw_line(p0 + up, p1 + up, Color(0.6, 0.9, 1.0, a), 1.0)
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
	if dev_ch3 and state == "menu":   # тест: сразу глава 3, без меню. Отряд - из сохранения, иначе варвар, маг, плут, жрец
		dev_ch3 = false; var d := read_save(0); make_heroes(d.party if not d.is_empty() else ["barbarian", "mage", "rogue", "cleric"]); start_ch3()
	if dev_forest and state == "menu":
		dev_forest = false; continue_game(); clear_field(); flags.solo = true; retry = enter_solo; enter_solo()
		if dev_at != null: place(dev_at, Vector2(0, -1)); cam.position = w2s(heroes[lead].p)
	if bot: _bot(dt)
	_music(dt)
	_thumb(dt)
	if ui.paused: return
	if state == "play" and not switching: rite_tick(dt); seal_tick(dt)
	barrier_a = maxf(0.0, barrier_a - dt * 0.9)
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
	if state == "play" and not ui.paused and not ui.active() and not switching: dn.tick(dt); dn.update(dt)
	dn.sounds(dt); dn.queue_redraw()
	if state == "play" and heroes.size() > 0 and not busy(): _steps(dt)
	if bot and OS.get_environment("BOT_PERF") != "" and int(tm * 2) != int((tm - dt) * 2): print("PERF fps=%d proc=%.1fms" % [Engine.get_frames_per_second(), Performance.get_monitor(Performance.TIME_PROCESS) * 1000])
	_turtle(dt); _squid()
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
	kb_aim = true; var e = nearest(u, maxf(reach(u.key) * 1.3, 60))
	aim = (e.p - u.p).normalized() if e else u.face
	return aim
func input_dir() -> Vector2:
	var i := Vector2(int(held("right") or Input.is_physical_key_pressed(KEY_RIGHT)) - int(held("left") or Input.is_physical_key_pressed(KEY_LEFT)), int(held("down") or Input.is_physical_key_pressed(KEY_DOWN)) - int(held("up") or Input.is_physical_key_pressed(KEY_UP)))
	if i == Vector2.ZERO: return i
	return (Vector2(1, -1) * i.x * 0.7071 + Vector2(1, 1) * i.y * 0.9).normalized()
func party() -> float:
	var a := 0.0; var b := 0.0
	for h in heroes: a += h.hp if not h.down else 0.0; b += h.maxhp
	return a / b
func _sim(dt: float) -> void:
	phase_t += dt; talk_cd = maxf(0, talk_cd - dt); dice_cd = maxf(0, dice_cd - dt)
	for g in tongues.duplicate():
		g.t -= dt
		if g.t <= 0: tongues.erase(g)
	if fighting():   # Кадило очищения: раз в секунду лечит героев рядом со жрецом
		censer_t -= dt
		if censer_t <= 0:
			censer_t = 1.0; var cl = art_holder("c_censer")
			if cl:
				for h in heroes:
					if not h.down and h.hp < h.maxhp and h.p.distance_to(cl.p) < 90: h.hp = minf(h.maxhp, h.hp + 1); part(h.p, Vector2(0, -10), 0.5, Color("efc659"), 18.0)
	if phase == "dark" and heroes[lead].p.x > 4.0 * T: slam(); return
	if phase == "vent" and vent_i < VENT_G.size() and heroes[lead].p.x > (VENT_G[vent_i] - 0.7) * T: vent_check(); return
	if vod != null and is_instance_valid(vod) and not flags.has("vod_ok") and phase == "room": vod_ai(dt)
	if room == "forest": wild_tick(dt)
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
			elif held("attack"): attack(u, auto_aim(u))
		elif u.hero: follower(u, dt)
		elif u == dwarf: dwarf_ai(u, dt)
		else: soldier(u, dt)
	_projs(dt); _meteors(dt); _cutw(dt); _portal(dt); baph_hazards(dt)
	if spawnq.size() > 0 and foes(0).size() <= 1:   # следующий отряд, когда от прошлого почти никого не осталось
		spawn_t -= dt
		if spawn_t <= 0: spawn_t = 3.0; squad(spawnq.pop_front())
	if phase == "wave" and spawnq.is_empty() and foes(0).is_empty(): battle_done()
	if heroes.all(func(q): return q.down) and not restarting and phase != "cut" and flags.get("inv", []).has("elixir"):   # Элексир возрождения из аукциона
		flags.inv.erase("elixir"); revive_all(); ui.toast("ЭЛЕКСИР ВОЗРОЖДЕНИЯ!"); snd("ok"); burst(heroes[lead].p, Color("45e06a"), 30)
	if heroes.all(func(q): return q.down) and not restarting and phase != "cut":
		restarting = true; ui.toast("ПАРТИЯ ПАЛА. ЕЩЁ РАЗ")
		if bot and baph != null and is_instance_valid(baph): print("WIPE baph hp=%d/%d lvl=%d dmg=%s" % [baph.hp, baph.maxhp, level, dmg_log]); dmg_log.clear()
		later(2.0, func(): go(retry))
func npc_ai(u, dt: float) -> void:
	if u.has_meta("wild"): wild_ai(u, dt); return
	if u.has_meta("dn"): dn.ai(u, dt); return
	if u.chase.is_valid():   # NPC сам подходит к отряду; разговор начинается у любого героя группы, а не только у ведущего (иначе софтлок, если путь к ведущему перекрыт)
		var h = heroes[lead]; var hd := INF
		for o in heroes:
			if not o.down and o.p.distance_to(u.p) < hd: hd = o.p.distance_to(u.p); h = o
		lock = true; cam_to = w2s(u.p) + Vector2(0, -10)
		var ct: float = u.get_meta("chase_t", 0.0) + dt; u.set_meta("chase_t", ct)
		if hd < 30 or ct > 7.0:   # страховка: застрял дольше 7 с - всё равно начинаем разговор
			u.remove_meta("chase_t"); u.face = (h.p - u.p).normalized(); h.face = -u.face; lock = false; cam_to = null; u.chase.call()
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
	var h = heroes[lead]; var rng: float = reach(u.key)
	var e = nearest(u, rng if rng > 60 else 62.0)
	var q := h.p + slot(heroes.find(u)) if not h.down else u.p as Vector2
	if room == "vent" and not h.down:   # в вентиляции цепочкой: каждый ползёт за тем, кто впереди, вдоль короба
		var line := heroes.filter(func(o): return o != h and not o.down and not o.dead); var k := line.find(u)
		var ahead = h if k <= 0 else line[k - 1]
		q = Vector2(ahead.p.x - VENT_GAP, VENT_Y * T)
		if absf(u.p.x - q.x) > 4 or absf(u.p.y - q.y) > 6: walk_to(u, q, dt, 1.0 if u.p.distance_to(q) < 30 else 1.3)
		return
	if phase in ["ambush", "stumble", "dwarf"]: e = null   # призрака оружием не взять
	if baph_threat(u): return
	if e and (e.has_meta("rite") or e.has_meta("calm")): e = null   # культистов в трансе спутники сами не трогают: сорвать обряд решает игрок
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
	if u.has_meta("calm"): shroom_calm(u, dt); return
	var e = nearest(u, 420.0, u.team == 0)
	if not e:
		if u.team == 0 and not heroes[lead].down and u.p.distance_to(heroes[lead].p) > 40: walk_to(u, heroes[lead].p, dt, 1.1)
		return
	if u.key == "baphomet": baph_ai(u, dt); return
	if u.team == 1 and u.key == "cultpriest": priest_ai(u, dt); return
	if u.team == 1 and u.key == "cultist" and u.grp >= 0: cultist_ai(u, dt); return
	var d: float = u.p.distance_to(e.p)
	if u.key == "cultmage" and d > 26:
		if d > 130 or not clear_line(u.p, e.p): walk_to(u, e.p, dt)
		elif u.cd <= 0: u.face = (e.p - u.p).normalized(); u.cd = 1.6 * randf_range(0.9, 1.3); u.play_attack(); snd("bolt", -4, 0.7); shoot(u, u.face, "hex", 0, 120.0, false, lv(C.cultmage.spell, hl(u)))
		return
	if u.key == "mimic": mimic_ai(u, e, dt); return
	if d > c.r * 0.85 + (8 if e.boss else 0): walk_to(u, e.p, dt)
	elif u.cd <= 0:
		u.face = (e.p - u.p).normalized(); u.cd = c.cd * randf_range(1.0, 1.4); u.play_attack(); snd("swing", -8); slash(u.p + u.face * 8, u.face); strike(c, e, u.face * 60)
		if u.key == "shroom": snd("squeak", -6, randf_range(0.85, 1.2))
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
	var c: Dictionary = hstat(u); u.cd = c.cd * slow * (0.714 if u.rage > 0 else 1.0); u.face = dir; u.play_attack()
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
		dice_cd = 20.0; r = randi_range(1, 20); nums.append({"p": w2s(e.p) + Vector2(0, -50), "t": 0.8, "s": "ПЕРЕБРОС", "c": Color("c8403a")})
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
	if src != null and is_instance_valid(src) and src.hero:
		if src.dmg_t > 0: mul *= 1.5   # Элексир урона
		if brd_on(): snd("bonk", -4, randf_range(0.95, 1.08))   # брдыщ: каждое попадание - бонк
	hurt(e, dice(c.n * (2 if r == 20 else 1), c.d, c.b) * mul, kb)
func shoot(u, dir: Vector2, k: String, dmg: float, sp: float, pierce := false, st = null) -> void:
	if k == "arrow" and has_art(u, "g_feather"): sp *= 1.35   # Перо сокола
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
				hz_tag = "proj_" + q.k
				if q.st != null: strike(q.st, e, q.v.normalized() * 50, 1.0, q.get("src"))
				else: hurt(e, q.d, q.v.normalized() * 50)
				hz_tag = ""
				if not q.pierce: projs.erase(q); break
func _meteors(dt: float) -> void:
	for m in meteors.duplicate():
		m.t -= dt
		if m.t <= 0:
			meteors.erase(m); booms.append({"p": m.p, "t": 0.35, "c": m.c}); shake = maxf(shake, 3); snd("boom", -6); burst(m.p, m.c, 18)
			for z in units:
				if not z.dead and not z.down and not z.sleep and not z.inf and z.team != m.team and z.p.distance_to(m.p) < m.r: hz_tag = "drop"; hurt(z, m.d, (z.p - m.p).normalized() * 120); hz_tag = ""
func pcol(k: String) -> Color: return {"fish": Color("9fc8d8"), "bolt": Color("52a8ff"), "arrow": Color("e8d8a0"), "soul": Color("45e06a"), "ghost": Color("8fdcff"), "knife": Color("d3dee0"), "hex": Color("ff3a28"), "fire": Color("ff8a2a"), "coin": Color("ffd24a")}.get(k, Color.WHITE)
func gore(q: Vector2, n: int) -> void:
	for i in n: blood.append({"p": w2s(q) + Vector2(randf_range(-9, 9), randf_range(-5, 5)), "c": Color("6b1522") if randf() < 0.6 else Color("47101d")})
	while blood.size() > 900: blood.pop_front()
var hz_tag := ""   # бот: откуда урон по героям (для баланса боя с Бафометом)
var dmg_log := {}
func hurt(e, dmg: float, kb: Vector2) -> void:
	if e.dead or e.down or e.inv > 0: return
	if e.ghost:
		nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -28), "t": 0.6, "s": "НАСКВОЗЬ", "c": Color("93d8e4")}); burst(e.p, Color("93d8e4"), 4); return
	if e == guest: dmg *= 0.25
	if e.has_meta("rite"): rite_wake()
	if e.has_meta("calm"): shroom_wake(e)
	if e.mark > 0: dmg *= 1.5   # метка проклятия
	if e.hero and e.shield > 0:   # щит от Серпа жатвы
		var ab: float = minf(e.shield, dmg); e.shield -= ab; dmg -= ab
		if dmg <= 0: nums.append({"p": w2s(e.p) + Vector2(0, -34), "t": 0.5, "s": "ЩИТ", "c": Color("45e06a")}); return
	e.flash = 0.18 if e.boss else 0.8; e.kb = kb * (0.0 if e.boss else 1.0); snd("hit", -8)
	nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -34), "t": 0.6, "s": str(int(round(dmg))) if not e.inf else "0", "c": Color("ffe274") if e.team == 1 else Color("ff6a50")})
	if e.inf: return
	if bot and e.hero:
		var tg := hz_tag if hz_tag != "" else "other"; dmg_log[tg] = dmg_log.get(tg, 0.0) + dmg
	e.hp -= dmg
	if e.hero and phase in ["ambush", "stumble", "dwarf"]: e.hp = maxf(e.hp, 1.0)   # призрак карлика пугает и калечит, но не добивает
	if e.key in ["skeleton", "wraith", "boss"]: burst(e.p, Color("dcc795"), 3)
	else: burst(e.p, Color("a01822"), 4); gore(e.p, 3)
	if e.hp <= 0:
		if e.hero and e.rage > 0: e.hp = 1; return
		if e.hero and not art_used.has("chalice") and has_art(e, "p_chalice"):   # Чаша присяги
			art_used.chalice = true; e.hp = e.maxhp * 0.6; ui.toast("ЧАША ПРИСЯГИ!"); snd("ok"); burst(e.p, Color("ffe274"), 30); ring(e.p, 40, Color("ffe274")); return
		if e.hero and not art_used.has("phyl") and has_art(e, "n_phyl"):   # Филактерия
			art_used.phyl = true; e.hp = e.maxhp / 3.0; ui.toast("ФИЛАКТЕРИЯ!"); snd("ok"); burst(e.p, Color("45e06a"), 30); ring(e.p, 40, Color("45e06a")); return
		e.hp = 0
		if e.hero: e.down = true; fell = true; ui.toast("%s без сознания" % Story.NAMES[e.key])
		elif e == guest: e.hp = e.maxhp
		else:
			e.dead = true
			if e.team == 1:
				kills += 1; gain(xp_kill(e)); loot(e)
				var nc = art_holder("n_sickle")   # Серп жатвы
				if nc and nc.p.distance_to(e.p) < 160: nc.shield = minf(9.0, nc.shield + 3.0); burst(nc.p, Color("45e06a"), 6)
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
					if not e.boss and e.p.distance_to(u.p) < 120: e.stun = maxf(e.stun, 1.5)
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
	if brd_on(): return   # в тапках шлепшлеп шаги свои - см. _squid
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
		amb = 0.72 if night else dn.ambient(AMB.get(room, 0.3))   # ночь у костра (секретная концовка)
		var vis := Rect2(cam.position - Vector2(340, 240), Vector2(680, 480))
		if camp_fire: L.append([camp_fire.position + Vector2(48, 58), 96.0 + sin(tm * 11) * 5, 0.95, Color("ff7a2a"), 0.07])
		for fi in info.fires.size():
			var f: Array = info.fires[fi]
			if room == "square":   # фонарь у лавки: мягкое пятно на мостовой под ним, сплюснутое в изометрии
				var e: float = dn.lamp_level(fi)
				var g := w2s(Vector2(f[0], f[1])) + Vector2(0, 3)
				if e > 0.02 and vis.has_point(g): L.append([g, 50.0 * clampf(0.55 + 0.45 * e, 0, 1.15), 0.92 * minf(e, 1.0), Color("ffa050"), 0.11 * e, Vector4(0.56, 1, 0, 0)])
				continue
			var s := w2s(Vector2(f[0], f[1])) + Vector2(0, -f[2] * 0.866)
			if vis.has_point(s): L.append([s + Vector2(0, 16), 88.0 + sin(tm * 11 + f[0]) * 4, 0.9, Color("ff7a2a"), 0.05])
		if heroes.size() > 0: L.append([w2s(heroes[lead].p) + Vector2(0, -8), lerpf(92.0, 64.0, dn.dark()), lerpf(0.9, 0.75, dn.dark()), Color("ffb060"), 0.02])
		if lantern and heroes.size() > 0 and not heroes[lead].down: L.append([w2s(heroes[lead].p) + Vector2(0, -26), 170.0 + sin(tm * 3) * 6, 1.0, Color("fff4c8"), 0.22])   # Благословение-фонарь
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
		if dn.dark() > 0.3:   # факелы у части оцепления провала
			for u in units:
				if L.size() >= MAXL: break
				if u.has_meta("torch") and not u.dead:
					L.append([w2s(u.p) + Vector2(0, -16), 64.0, 0.85, Color("ff9a3a"), 0.07])
	var arr := PackedVector4Array(); var cols := PackedVector4Array(); var shp := PackedVector4Array(); arr.resize(MAXL); cols.resize(MAXL); shp.resize(MAXL)
	var ct := get_viewport().get_canvas_transform(); var n := mini(L.size(), MAXL)
	for i in n:
		var sp: Vector2 = ct * (L[i][0] as Vector2); var c: Color = L[i][3]
		arr[i] = Vector4(sp.x, sp.y, L[i][1], L[i][2]); cols[i] = Vector4(c.r, c.g, c.b, L[i][4])
		shp[i] = L[i][5] if L[i].size() > 5 else Vector4.ZERO   # форма пятна: по умолчанию прежний круг ступеньками
	for m in [dark_mat, add_mat]: m.set_shader_parameter("lights", arr); m.set_shader_parameter("count", n); m.set_shader_parameter("shapes", shp)
	add_mat.set_shader_parameter("colors", cols); dark_mat.set_shader_parameter("ambient", amb); dark_mat.set_shader_parameter("dark_color", dn.dark_color())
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
	_hazards_ground()
	if portal_t >= 0:   # адский портал под отрядом: растущая огненная воронка
		var pr := minf(70.0, portal_t * 55.0); var ps := w2s(portal)
		_fell(ground, ps, pr * 0.707 + 6, Color(1.0, 0.35, 0.1, 0.35)); _fell(ground, ps, pr * 0.707, Color(0.12, 0.01, 0.01, 0.95)); _fell(ground, ps, pr * 0.45, Color(0.5, 0.05, 0.02, 0.6 + 0.3 * sin(tm * 9)))
		_ell(ground, ps, pr * 0.707 + 2, Color(1.0, 0.55, 0.15, 0.9), 2.0)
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
	if lantern and heroes.size() > 0 and not heroes[lead].down:   # светящийся шарик благословения над ведущим
		var o := (w2s(heroes[lead].p) + Vector2(7, -30 + sin(tm * 2.4) * 1.5)).round()
		for k in 3: fx.draw_circle(o, 5.0 - k * 1.6, Color(1, 0.96, 0.75, 0.25 + k * 0.3))
	_barrier_draw()
	for g in tongues:   # язык мимика: тонкая линия-предупреждение, потом розовый язык
		var a := w2s(g.a) + Vector2(0, -12); var b := w2s(g.b) + Vector2(0, -12)
		if g.get("warn", false): fx.draw_dashed_line(a, b, Color(1, 0.4, 0.5, 0.55), 1.0, 4.0)
		else: fx.draw_line(a, b, Color("e0506a"), 3.0); fx.draw_line(a, b, Color("ff9aac"), 1.0); fx.draw_circle(b, 3.0, Color("e0506a"))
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
	_heat_bars()
	for q in nums: fx.draw_string_outline(ui.font, q.p.round() + Vector2(-60, 0), q.s, HORIZONTAL_ALIGNMENT_CENTER, 120, 8, 2, Color("0d0912")); fx.draw_string(ui.font, q.p.round() + Vector2(-60, 0), q.s, HORIZONTAL_ALIGNMENT_CENTER, 120, 8, q.c)
func cur_point():
	if state != "play" or heroes.is_empty(): return null
	var b = null; var bd := 1e9
	for q in all_points():
		var d: float = q.p.distance_to(heroes[lead].p)
		if d < (42.0 if q.has("u") else 30.0) and d < bd: bd = d; b = q
	return b
# картина с котом под шлемом в аукционе: ни метки, ни подсказки - находит тот, кто подойдёт вплотную
const CAT_PIC := Rect2(140, 106, 23, 34)   # где она на фоне аукциона, в пикселях
func near_cat() -> bool: return state == "play" and room == "auction" and heroes.size() > 0 and heroes[lead].p.distance_to(s2w(Vector2(150, 150))) < 46
func interact() -> void:
	var q = cur_point()
	if q == null and near_cat() and not fighting(): ui.show_cat(); return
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
		var act := action_of(ev.physical_keycode)
		if act == "" and ev.physical_keycode == KEY_L and flags.get("inv", []).has("bless"): lantern_toggle(); return
		if act == "notes": ui.notes_open(); return
		if act == "map":
			if room == "forest": ui.map_open()
			return
		match act:
			"use": interact()
			"skill2": skill(h, 1, auto_aim(h) if kb_aim else aim)
			"skill1": skill(h, 0, auto_aim(h))
			"next": cycle()
			"dash": do_dash()
			"pz", "pc": use_pocket(POCKET_OF[act])
			"radial": ui.radial_open()
			"h1", "h2", "h3", "h4":
				var n: int = int(act[1]) - 1
				if n < heroes.size() and not heroes[n].down and not heroes[n].wait: set_lead(n)
	elif ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_LEFT and near_cat() and CAT_PIC.has_point(get_global_mouse_position()): ui.show_cat(); return
		match ev.button_index:
			MOUSE_BUTTON_RIGHT: skill(h, 0, aim)
			MOUSE_BUTTON_WHEEL_UP: cycle(-1)     # колесо - следующий/предыдущий герой
			MOUSE_BUTTON_WHEEL_DOWN: cycle(1)
			MOUSE_BUTTON_MIDDLE: ui.radial_open("lead")   # нажатие колеса - круг выбора героя
func can_lead(n: int) -> bool: return n >= 0 and n < heroes.size() and not heroes[n].down and not heroes[n].wait
func set_lead(n: int) -> void: lead = n; ui.hero_tag(heroes[n]); burst(heroes[n].p, Color("ffd94a"), 8)
func cycle(dir := 1) -> void:
	for k in heroes.size():
		var n := posmod(lead + dir * (1 + k), heroes.size())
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
		elif OS.get_environment("BOT_CH3") != "":
			make_heroes(ui.sel); clear_field(); flags.ch2 = true
			if OS.get_environment("BOT_LV") != "": gain(need(int(OS.get_environment("BOT_LV"))) - xp)
			retry = enter_c3; enter_c3(); print("BOT ch3")   # тест: сразу темница главы 3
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
	if baph_threat(u): return Vector2.ZERO
	var e = nearest(u, 500.0)
	if e and fighting():
		var r: float = reach(u.key)
		if u.p.distance_to(e.p) > r * 0.8: walk_to(u, e.p, dt)
		else: attack(u, (e.p - u.p).normalized())
	elif bot_goal != null and points.has(bot_goal): walk_to(u, near_free(bot_goal.p), dt)
	if u.moving: lead_dir = u.face
	return Vector2.ZERO
