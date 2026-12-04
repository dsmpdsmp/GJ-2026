extends Node2D
## НАРАБОТКИ#5, глава 1 "Пропавший герцог".
## Движок, графика и управление из НАРАБОТОК#3. Правила боя - rules.gd по «баланс.txt»: уровни 1-20, единая deal(), 20/1 дают бафф/дебафф.
const Story = preload("res://scripts/story.gd")
const R = preload("res://scripts/rules.gd")
const Unit = preload("res://scripts/unit.gd")
const UIS = preload("res://scripts/ui.gd")
const T := 45.2548
const PARTY := 4
const MAXL := 48
# боевые числа теперь в rules.gd (по «баланс.txt»); отсюда берутся только cha - убеждение, dex - ловкость рук, c - цвет
const C := {
	"fighter": {"hp": 64, "ac": 18, "atk": 6, "n": 1, "d": 8, "b": 4, "cd": 0.42, "r": 26, "proj": "", "cha": 1, "dex": 1, "c": Color("e8735a")},
	"paladin": {"hp": 66, "ac": 18, "atk": 6, "n": 1, "d": 10, "b": 4, "cd": 0.6, "r": 28, "proj": "", "cha": 4, "dex": 0, "c": Color("5a8fd8")},
	"barbarian": {"hp": 70, "ac": 15, "atk": 6, "n": 1, "d": 12, "b": 4, "cd": 0.58, "r": 28, "proj": "", "cha": 0, "dex": 2, "c": Color("d98a3d")},
	"rogue": {"hp": 48, "ac": 16, "atk": 7, "n": 1, "d": 6, "b": 4, "cd": 0.28, "r": 24, "proj": "", "cha": 3, "dex": 6, "c": Color("c8403a")},
	"mage": {"hp": 42, "ac": 14, "atk": 7, "n": 1, "d": 10, "b": 2, "cd": 0.5, "r": 150, "proj": "bolt", "cha": 1, "dex": 2, "c": Color("a678d8")},
	"cleric": {"hp": 54, "ac": 17, "atk": 5, "n": 1, "d": 6, "b": 4, "cd": 0.5, "r": 26, "proj": "", "cha": 3, "dex": 1, "c": Color("efc659")},
	"ranger": {"hp": 48, "ac": 15, "atk": 7, "n": 1, "d": 8, "b": 4, "cd": 0.42, "r": 165, "proj": "arrow", "cha": 1, "dex": 5, "c": Color("7fae62")},
	"necro": {"hp": 46, "ac": 14, "atk": 6, "n": 1, "d": 10, "b": 2, "cd": 0.5, "r": 145, "proj": "soul", "cha": 2, "dex": 1, "c": Color("45e06a")},
	"cultist": {"hp": 40, "ac": 15, "atk": 6, "n": 2, "d": 8, "b": 0, "cd": 1.2, "r": 24, "proj": ""},
	"cultmage": {"hp": 25, "ac": 12, "atk": 4, "n": 1, "d": 6, "b": 0, "cd": 1.6, "r": 22, "proj": "", "spell": {"atk": 6, "n": 1, "d": 10, "b": 0}},
	"dwarf": {"hp": 99, "ac": 10, "atk": 5, "n": 1, "d": 6, "b": 1, "cd": 1.0, "r": 20, "proj": ""},
	"skeleton": {"hp": 30, "ac": 13, "atk": 4, "n": 1, "d": 6, "b": 2, "cd": 1.0, "r": 22, "proj": ""}}
const AMB := {"board": 0.10, "square": 0.14, "village": 0.26, "house": 0.5, "house_open": 0.4, "auction": 0.42}
const NPCS := ["guard", "clerk", "scout", "boy"]
const ORDER := ["fighter", "paladin", "barbarian", "rogue", "mage", "cleric", "ranger", "necro"]
const SLOTS := [Vector2(-18, -13), Vector2(-18, 13), Vector2(-36, 0), Vector2(-38, -24), Vector2(-38, 24)]
var R_ := {}
var unit_shader: Shader
var texs := {}
var room := ""
var info := {}
var surf: Image = null   # карта поверхностей (клетка 3 ед.): 0 камень, 1 земля, 2 паркет, 3 лужа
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
var bot_party := ""   # партия автоигрока: аргумент party=a,b,c,d или переменная BOT_PARTY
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
		if g == gen and state == "play": f.call())

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("bot="): bot = true; shot_dir = a.substr(4)
		if a.begins_with("party="): bot_party = a.substr(6)
		if a.begins_with("shopshot="): shopshot = a.substr(9)
	R_ = JSON.parse_string(FileAccess.get_file_as_string("res://assets/rooms.json"))
	unit_shader = load("res://shaders/unit.gdshader")
	for n in ["hit", "swing", "bolt", "boom", "dice", "ok", "fail", "blip", "door", "amb", "step_concrete1", "step_concrete2", "step_concrete3", "step_concrete4", "step_grass", "step_parquet", "step_puddle"]: snds[n] = load("res://assets/%s.wav" % n)
	for i in 18:
		var a := AudioStreamPlayer.new(); add_child(a); pl.append(a)
	var amb := AudioStreamPlayer.new(); amb.stream = snds["amb"]; amb.volume_db = -8; add_child(amb); amb.finished.connect(amb.play); amb.play()
	bg = Sprite2D.new(); bg.centered = false; bg.vframes = 6; add_child(bg)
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
	load_cfg(); load_room("board")
	if shopshot != "": _shopshot.call_deferred()

# проверка окна продавца: Godot ... -- shopshot=<папка> (снимки и выход)
var shopshot := ""
func _shopshot() -> void:
	shot_dir = shopshot; bot = true
	start_game(["fighter", "mage", "rogue", "cleric"]); clear_field(); enter_auction()
	for i in 90: await get_tree().process_frame
	ui.shop_open(0, "Смотри, не трогай руками.")
	main_flags_set("fighter")
	for i in 5: await get_tree().process_frame
	shot("shop_all")
	ui._sel(ui.slist()[0]); for i in 5: await get_tree().process_frame
	shot("shop_card")
	for f in ["mage", "paladin"]:
		ui._set_filt(f); ui._sel(ui.slist()[0]); for i in 5: await get_tree().process_frame
		shot("shop_" + f)
	print("SHOPSHOT OK"); get_tree().quit()
func main_flags_set(f: String) -> void: ui._set_filt(f)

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
	var u = Unit.new(); u.ac = 10; ysort.add_child(u); u.setup(self, k, team, near_free(pos), o); units.append(u); _room_mat(u); return u
func kill_node(u) -> void: units.erase(u); u.queue_free()
func clear_field() -> void:
	gen += 1
	for u in units.duplicate():
		if not u.hero: kill_node(u)
	guest = null; dwarf = null; boy = null; grav = null; bosses = []; projs.clear(); parts.clear(); rings.clear(); booms.clear(); meteors.clear(); blood.clear(); corpses.clear(); spawnq.clear(); points = []; cam_to = null; kills = 0; restarting = false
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
	if p == "wave" and flags.get("insp_next", false):
		flags.erase("insp_next")
		for h in heroes: h.insp = 3.0

# ================================================================ сюжет
func start_titles() -> void: state = "titles"; ui.titles(Story.TITLES, func(): start_game(ui.sel))
func make_heroes(ids: Array) -> void:
	state = "play"; flags = {}; party_ids = ids.duplicate()
	for k in ids: heroes.append(add_unit(k, 0, Vector2(9, 9) * T, {"hp": 1.0, "hero": true, "spd": 82.0, "mem": 1}))
	hero_up(false)
# ---------------- уровень и опыт партии (общие на всех: каждый герой получает полную сумму)
func plvl() -> int: return int(flags.get("lvl", 1))
func apply_stats(u, st: Dictionary, keep := true) -> void:
	var r: float = clampf(u.hp / u.maxhp, 0.0, 1.0) if keep and u.maxhp > 0 else 1.0
	u.lvl = st.lvl; u.maxhp = st.maxhp; u.ac = st.ac; u.hit = st.hit; u.mm = st.mm; u.nd = st.nd; u.die = st.die; u.dc = st.dc; u.sv = st.sv; u.rng = st.r; u.acd = st.acd; u.proj = st.proj
	if not u.down: u.hp = maxf(1.0, roundf(u.maxhp * r))
	if u.hero: u.mem = 2 if st.lvl >= 2 else 1   # усиленная 1 с 1-го уровня, усиленная 2 со 2-го
func hero_up(keep := true) -> void:
	for h in heroes: apply_stats(h, R.hero_stats(h.key, plvl()), keep)
func gain_xp(x: int) -> void:
	var L := plvl(); var xp: int = int(flags.get("xp", 0)) + x; var up := false
	while L < 20 and xp >= R.XP_NEXT(L): xp -= R.XP_NEXT(L); L += 1; up = true
	flags.xp = xp; flags.lvl = L
	if up:
		hero_up(); ui.toast("УРОВЕНЬ %d!" % L, 2.5); snd("ok")
		for h in heroes: burst(h.p, Color("ffd94a"), 16); ring(h.p, 30, Color("ffd94a"), 0.5)
func start_game(ids: Array) -> void:
	make_heroes(ids); retry = enter_board; enter_board(); ui.fade = 1.0
func say(l: Array, cb := Callable()) -> void: ui.say(l, cb)
func go(f: Callable) -> void:
	if switching: return
	switching = true; snd("door")
	ui.fade_out(func(): switching = false; retry = f; clear_field(); f.call(); ui.fade = 1.0; save_game())
var party_ids: Array = []
# ---------------- сохранение и настройки
func save_game() -> void:
	if bot: return   # автоигрок не трогает сохранение игрока
	var f := FileAccess.open("user://save.json", FileAccess.WRITE)
	if f: f.store_string(JSON.stringify({"party": party_ids, "cp": String(retry.get_method()), "flags": flags, "mem": heroes.map(func(h): return h.mem)}))
func read_save() -> Dictionary:
	if not FileAccess.file_exists("user://save.json"): return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string("user://save.json"))
	if d is Dictionary and d.get("party", []).size() == PARTY and has_method(str(d.get("cp", ""))) and d.party.all(func(k): return ORDER.has(k)): return d
	return {}
func continue_game() -> void:
	var d := read_save()
	if d.is_empty(): return
	make_heroes(d.party); flags = d.flags
	if not flags.has("lvl") and d.get("mem", []).size() > 0 and int(d.mem[0]) >= 2: flags.lvl = 2   # старое сохранение после карлика
	hero_up(false)
	retry = Callable(self, d.cp); retry.call(); ui.fade = 1.0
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
# ---------------- доска заданий
func enter_board() -> void:
	load_room("board"); set_phase("room"); lead = 0; lead_dir = Vector2(-0.7, -0.7)
	var at := [Vector2(10.5, 9.0), Vector2(4.4, 5.8), Vector2(6.8, 4.2), Vector2(5.8, 6.2)]
	for i in heroes.size(): heroes[i].p = near_free(at[i] * T); heroes[i].face = (Vector2(5, 4) * T - heroes[i].p).normalized(); heroes[i].wait = i > 0
	cam.position = w2s(heroes[0].p)
	board_npcs(); board_points()
	say(Story.START)
func board_points() -> void:   # точки доски заданий: объявления, выход на площадь (после объявлений) и вход в аукцион по F (дверь красного дома сверху)
	if flags.get("took", false):
		ui.objective = "Идите на центральную площадь"; ui.hint = HINT2
		points = [{"p": Vector2(13.0, 7.4) * T, "t": "На центральную площадь", "f": func(): go(enter_square), "exit": true},
			{"p": Vector2(5.75, 4.75) * T, "t": "Читать объявления", "f": func(): say(ads()), "keep": true}]
	else:
		ui.objective = "Подойдите к доске заданий"; ui.hint = "WASD - ход · E - действие · F - войти"
		points = [{"p": Vector2(5.75, 4.75) * T, "t": "Читать объявления", "f": func(): say(Story.MEET + ads() + Story.ADS_END, took)}]
	points.append({"p": Vector2(1.6, 0.45) * T, "t": "Войти в аукцион", "key": "F", "f": func(): go(enter_auction), "exit": true})
func board_npcs() -> void:
	npc("scout", Vector2(12.2, 7.6), [Vector2(12.2, 7.6), Vector2(8.6, 3.2)]); npc("clerk", Vector2(3.4, 9.4), [Vector2(3.4, 9.4), Vector2(8.2, 8.2)]); npc("guard", Vector2(12.8, 3.4), [])
func back_to_board() -> void:   # выход из аукциона: герои у двери углового дома, без вступления
	load_room("board"); set_phase("room"); lead_dir = Vector2(0.7, 0.7)
	var home := [Vector2(10.5, 9.0), Vector2(4.4, 5.8), Vector2(6.8, 4.2), Vector2(5.8, 6.2)]
	for i in heroes.size():
		var h = heroes[i]; h.wait = i > 0 and not flags.get("took", false)
		if h.wait: h.p = near_free(home[i] * T); h.face = (Vector2(5, 4) * T - h.p).normalized()
		else: h.p = near_free(Vector2(1.9, 1.3) * T + (Vector2.ZERO if i == lead else slot(i))); h.face = Vector2(0.3, 0.9).normalized()
	cam.position = w2s(heroes[lead].p); board_npcs(); board_points()
func ads() -> Array: return range(Story.ADS.size()).map(func(i): return ["ad%d" % i, Story.ADS[i][1]])
const HINT2 := "ЛКМ/J - атака · ПРОБЕЛ - рывок|ПКМ/K и Q - навыки|TAB/1-4 - герой · ESC - меню"
func took() -> void:
	for h in heroes: h.wait = false
	flags.took = true
	say(Story.TAKE, board_points)
# ---------------- аукцион Хитрована (угловой дом с вывеской)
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
	# ---- артефакты героев (cls - чей цвет; st - коротко для списка; stats - подробно; d - что делает)
	{"id": "a_shield", "cls": "fighter", "n": "Щит присяги", "p": 120, "st": "КБ +1, оглушение +0.5 с",
		"stats": [["Класс брони", "+1"], ["Удар щитом: оглушение", "1 с -> 1.5 с"]], "d": "Щит павшей стражи. Кто прикрылся им, тот стоит до конца, а враг после удара щитом дольше приходит в себя."},
	{"id": "a_boots", "cls": "fighter", "n": "Сапоги таранщика", "p": 160, "st": "Рывок щитом: кд -3 с, +30 дальн.",
		"stats": [["Рывок щитом: перезарядка", "15 с -> 12 с"], ["Рывок щитом: дальность", "+30"]], "d": "Окованные носки и шипы: в рывке воин проносится дальше и чаще врезается в строй."},
	{"id": "a_hammer", "cls": "paladin", "n": "Молот рассвета", "p": 140, "st": "Атака +1к4 светом, лечит при крите",
		"stats": [["Основная атака", "+1к4 светом"], ["При крите", "союзникам рядом 1к4 ОЗ"]], "d": "На бойке горит маленькое солнце. Каждый удар чуть жжёт, а меткий согревает тех, кто рядом."},
	{"id": "a_locket", "cls": "paladin", "n": "Ладанка печати", "p": 160, "st": "Печать света: +2 импульса, +15 радиус",
		"stats": [["Печать света: импульсов", "6 -> 8"], ["Печать света: радиус", "74 -> 89"]], "d": "Внутри частица первой печати. Круг света держится дольше и шире."},
	{"id": "a_fang", "cls": "barbarian", "n": "Клык вожака", "p": 150, "st": "Ярость: урон x1.4 -> x1.6",
		"stats": [["Кровавая ярость: урон", "x1.4 -> x1.6"], ["Предел множителей", "x2 (как у всех)"]], "d": "Клык вожака стаи. В ярости варвар бьёт так, будто стая идёт следом."},
	{"id": "a_belt", "cls": "barbarian", "n": "Пояс прыгуна", "p": 120, "st": "Прыжок: +15 радиус, кд -2 с",
		"stats": [["Прыжок: радиус удара", "50 -> 65"], ["Прыжок: перезарядка", "7 с -> 5 с"]], "d": "Широкий ремень держит спину. Приземление бьёт шире, и снова прыгнуть можно раньше."},
	{"id": "a_dagger", "cls": "rogue", "n": "Тень-кинжал", "p": 150, "st": "Скрытая атака +1к6",
		"stats": [["Скрытая атака", "nк6 -> nк6 + 1к6"]], "d": "Клинок, которого не видно в темноте. Удар в спину или по оглушённому режет глубже."},
	{"id": "a_cloak", "cls": "rogue", "n": "Плащ из сумерек", "p": 130, "st": "Шаг в тень: неуязв. x2, кд -2 с",
		"stats": [["Шаг в тень: неуязвимость", "0.8 с -> 1.6 с"], ["Шаг в тень: перезарядка", "12 с -> 10 с"]], "d": "После прыжка за спину плут ещё мгновение остаётся тенью, и задеть его нечем."},
	{"id": "a_bolts", "cls": "mage", "n": "Посох трёх молний", "p": 160, "st": "Цепная молния: +2 цели",
		"stats": [["Цепная молния: целей", "5 -> 7"]], "d": "Три кристалла на развилке. Молния перескакивает дальше по строю врагов."},
	{"id": "a_shard", "cls": "mage", "n": "Осколок звезды", "p": 140, "st": "СЛ +1, шторм оглушает дольше",
		"stats": [["СЛ умений", "+1"], ["Осколочный шторм: оглушение", "0.8 с -> 1.2 с"]], "d": "Кусочек упавшей звезды. Чары сложнее стряхнуть, а после шторма враги дольше трясут головой."},
	{"id": "a_beads", "cls": "cleric", "n": "Чётки милосердия", "p": 130, "st": "Лечение +1к6, кд -2 с",
		"stats": [["Лечение", "+1к6 ОЗ"], ["Лечение: перезарядка", "8 с -> 6 с"]], "d": "Каждая бусина - чья-то спасённая жизнь. Молитва выходит сильнее и чаще."},
	{"id": "a_crown", "cls": "cleric", "n": "Венец второй жизни", "p": 180, "st": "Воскрешение: 30% -> 50% ОЗ",
		"stats": [["Круг воскрешения: ОЗ поднятых", "30% -> 50%"]], "d": "Тонкий венец с листьями. Тот, кого вернул жрец, встаёт крепче."},
	{"id": "a_bow", "cls": "ranger", "n": "Тетива ветра", "p": 130, "st": "Лук +30 дальн., выстрел кд -2 с",
		"stats": [["Лук: дальность", "165 -> 195"], ["Пробивной выстрел: перезарядка", "6 с -> 4 с"]], "d": "Тетива поёт на ветру. Стрела летит дальше, а пробивной выстрел готов быстрее."},
	{"id": "a_quiver", "cls": "ranger", "n": "Колчан бури", "p": 160, "st": "Град стрел: 12 -> 16 стрел",
		"stats": [["Град стрел: стрел", "12 -> 16"]], "d": "Перья стрел искрят. Из колчана в небо уходит больше стрел, чем в него положили."},
	{"id": "a_skull", "cls": "necro", "n": "Череп-фонарь", "p": 140, "st": "Проклятие: метка 7 с, +20 радиус",
		"stats": [["Проклятие: метка", "5 с -> 7 с"], ["Проклятие: радиус", "110 -> 130"]], "d": "Зелёный огонь в глазницах высвечивает жертв. Метка держится дольше и ложится шире."},
	{"id": "a_bone", "cls": "necro", "n": "Кость хозяина", "p": 170, "st": "Павшие: 4 скелета на 16 с",
		"stats": [["Поднять павших: скелетов", "3 -> 4"], ["Скелеты живут", "12 с -> 16 с"]], "d": "Кость с рунами. Мёртвые слушаются её дольше, и встаёт на одного больше."}]
# где лежит товар: 4 постамента на ковре и 4 места на прилавке (клетки комнаты auction)
const PED := [Vector2(3.1, 3.55), Vector2(4.9, 3.55), Vector2(3.1, 5.3), Vector2(4.9, 5.3)]   # постаменты (остальные товары - только в окне торговли)
const COINS0 := 200   # монеты на старте
const TEST_COINS := 10000   # ТЕСТ: разово добавляется при входе в аукцион; перед релизом поставить 0
var trader = null
func coins() -> int: return int(flags.get("coins", COINS0))
func price(i: int) -> int: return int(flags.get("price", {}).get(SHOP[i].id, SHOP[i].p))
func sold(i: int) -> bool: return flags.get("inv", []).has(SHOP[i].id)
func enter_auction() -> void:
	load_room("auction"); set_phase("room"); lead_dir = Vector2(1, -0.35).normalized()
	for i in heroes.size():
		var h = heroes[i]; h.p = near_free(Vector2(1.3, 5.6) * T + (Vector2.ZERO if i == lead else slot(i))); h.face = lead_dir
	cam.position = w2s(heroes[lead].p)
	trader = npc("clerk", Vector2(4.0, 1.05), []); trader.p = Vector2(4.0, 1.05) * T; trader.face = Vector2(0.2, 1).normalized()
	ui.objective = "Аукцион Хитрована"
	points = [{"p": Vector2(4.0, 2.45) * T, "t": "Торговаться с Хитрованом", "f": func(): open_shop(0), "keep": true},
		{"p": Vector2(0.55, 5.6) * T, "t": "Выйти на площадь", "key": "F", "f": func(): go(back_to_board), "exit": true}]
	if TEST_COINS > 0 and not flags.has("test_coins"): flags.test_coins = true; flags.coins = coins() + TEST_COINS
	if not flags.has("met_trader"): flags.met_trader = true; say(Story.TRADER_HI)
func open_shop(i: int) -> void:
	if trader and is_instance_valid(trader): trader.face = (heroes[lead].p - trader.p).normalized()
	ui.shop_open(i, Story.TRADER_ASK.pick_random())
# ---- экономика по «баланс.txt»: торг = встречная Проверка (1к20 + P + навык). P героя = 2 (ур. 1-4), навык = cha ведущего героя.
# Хитрован - торговец 3-го уровня: P 2 + M 3 = +5. Ничья - переброс. Натуральная 20 - автоуспех, натуральная 1 - автопровал.
# Проигрыш: цена растёт на 5% базы за каждое очко разницы (минимум +1), но не выше x3 базы.
# 20 у покупателя: «Вдохновение» - покупка по базовой цене (накрутка сгорает). 1 у покупателя: «Смятение» -2 к следующему торгу.
const TRADER_MOD := 5
const MARKUP_STEP := 0.05
const PRICE_CAP := 3.0
func shop_try(i: int) -> void:
	var it: Dictionary = SHOP[i]; var pr := price(i)
	if sold(i): ui.smsg = "Это уже ваше. Второго такого нет."; snd("fail", -6); return
	if coins() < pr: ui.smsg = "Монет маловато: нужно %d, а у вас %d." % [pr, coins()]; snd("fail", -6); return
	var k: String = heroes[lead].key; var pen := -2 if flags.get("confuse", false) else 0; flags.erase("confuse")
	var ma: int = R.P(plvl()) + int(C[k].cha) + pen; var a := 0; var b := 0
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
		flags.coins = coins() - pay; var inv: Array = flags.get("inv", []); inv.append(it.id); flags.inv = inv; p.erase(it.id); flags.price = p; ped_patches()
		ui.smsg = ("Ох, глаза у вас какие... Ладно, по базовой цене." if nat == 20 else Story.TRADER_WIN.pick_random()); ui.toast("Куплено: %s за %d" % [it.n, pay]); snd("ok")
	else:
		p[it.id] = price(i) + up; flags.price = p
		if nat == 1: flags.confuse = true
		ui.smsg = Story.TRADER_LOSE.pick_random() % price(i) + (" Вы что-то растерялись." if nat == 1 else "")
	save_game()
# награда за врагов: 5 x уровень x вес архетипа монет (половина опыта), опыт 10 x уровень x вес с поправкой на разницу уровней
func loot(e) -> void:
	if not R.MOBS.has(e.key) or e.team != 1: return
	var w: float = R.ARCH[R.MOBS[e.key].arch].w; var c := int(round(5 * e.lvl * w)); flags.coins = coins() + c; gain_xp(R.xp_for(e.key, e.lvl, plvl()))
	nums.append({"p": w2s(e.p) + Vector2(0, -44), "t": 0.9, "s": "+%d мон." % c, "c": Color("ffd75a")})
func npc(k: String, at: Vector2, path: Array, spd := 34.0) -> Node2D:
	var u = add_unit(k, 0, at * T, {"hp": 50.0, "sleep": true, "spd": spd}); u.patrol = path; u.face = Vector2.from_angle(randf() * TAU); return u
# ---------------- площадь
func enter_square() -> void:
	load_room("square"); set_phase("room"); place(Vector2(20.2, 11.6), Vector2(-1, -0.2)); flags.erase("guard")
	var c := Vector2(10, 8.4)
	for i in 11:
		var a := 0.35 + i * TAU / 11; var g = npc("guard", c + Vector2.from_angle(a) * 4.75, [])
		g.face = Vector2.from_angle(a)
	for q in [["scout", 0.75, 8.6], ["clerk", 1.3, 7.4], ["scout", 2.1, 7.6], ["clerk", 3.3, 7.0], ["guard", 5.6, 8.4], ["clerk", 0.1, 8.8], ["scout", 4.6, 6.2]]:
		var d := Vector2.from_angle(q[1]); npc(q[0], c + d * 5.3, [c + d * 5.3, c + d * q[2]], randf_range(30, 44))
	ui.objective = "Узнайте, что происходит"
	points = [{"p": (c + Vector2.from_angle(0.35) * 5.15) * T, "t": "\"Что происходит?\"", "f": ask_guard, "keep": true}]
	say(Story.SQUARE_IN)
func ask_guard() -> void:
	say(Story.CORDON + Story.GUARD, func():
		flags.guard = true; ui.objective = "Осмотритесь на площади"; points.clear()
		later(3.0, func():
			boy = npc("boy", Vector2(20.4, 13.4), [], 78.0); boy.chase = func(): boy.chase = Callable(); say(Story.BOY, boy_deal)))
func boy_deal() -> void:
	ui.choose(Story.BOY_Q, Story.BOY_OPT, func(i):
		if i == 0: say(Story.BOY_YES, func(): set_out()); return
		if not flags.has("boy_no"): flags.boy_no = true; say(Story.BOY_NO, boy_deal); return
		say(Story.BOY_WAIT, func():
			ui.objective = "Без мальчика следов нет. Поговорите с ним"
			points = [{"p": boy.p, "u": boy, "t": "Поговорить с мальчиком", "f": func(): say(Story.BOY_AGAIN, boy_deal), "keep": true}]))
func set_out() -> void:
	ui.objective = "Садитесь в повозку"
	points = [{"p": Vector2(18.6, 13.3) * T, "t": "Ехать к базе культистов", "f": func(): say(Story.ROAD, func(): go(enter_village)), "exit": true}]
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
	apply_stats(dwarf, R.mob_stats("dwarf"), false); dwarf.maxhp = 99.0; dwarf.hp = 99.0; dwarf.dc = 12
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
				if not h.down and not hit.has(h) and h.p.distance_to(u.p) < 18: hit.append(h); slash(h.p, dir); deal(u, h, {}, dir * 70))
func calm() -> void:
	if talk_cd > 0: return
	var k: String = heroes[lead].key; var sg := func(v): return "+ %d" % v
	var pc: int = R.P(plvl()) + int(C[k].cha); var pd: int = R.P(plvl()) + int(C[k].dex)   # проверка: 1к20 + P + навык
	var dc := 18 if razor else 14; var o := [Story.DWARF_OPT[0] % [sg.call(pc), dc]]; var act := ["talk"]
	if razor: o.append(Story.DWARF_OPT[1] % [sg.call(pd), 12]); act.append("razor")
	o.append(Story.DWARF_OPT[2]); act.append("no")
	ui.choose("Бросает %s. Чтобы бросил другой герой: отойти и TAB" % Story.NAMES[k], o, func(i):
		talk_cd = 1.2
		if act[i] == "talk":
			check("УБЕЖДЕНИЕ", dc, pc, func(ok):
				if ok: dwarf_calm()
				else: say(Story.DWARF_FAIL, rampage))
		elif act[i] == "razor":
			check("ЛОВКОСТЬ РУК", 12, pd, func(ok):
				if ok: razor = false; swap_dwarf(); say(Story.DWARF_RAZOR)
				else: say(Story.DWARF_FAIL2, rampage)))
func swap_dwarf() -> void: dwarf.spr.texture = tex("dwarf2"); snd("swing", 2, 1.8); burst(dwarf.p, Color("d3dee0"), 14)
func rampage() -> void:   # неудача: карлик продолжает буянить, хиты уменьшаются
	talk_cd = 1.6; shake = 6; snd("boom", 0, 1.3); aoe_fx(dwarf.p, 80, Color("93d8e4")); dwarf.ti = 1.6
	for h in heroes:
		if not h.down and h.p.distance_to(dwarf.p) < 110: deal(dwarf, h, {"t": "save", "n": 2, "d": 4, "m": false}, (h.p - dwarf.p).normalized() * 120)   # Буйство: 2к4, спас СЛ 12
func dwarf_calm() -> void:
	set_phase("room"); points = []; dwarf.sleep = true; dwarf.dash = 0.0; dwarf.tele = 0.0; swap_dwarf(); dwarf.face = (heroes[lead].p - dwarf.p).normalized(); cam_to = w2s(dwarf.p)
	say(Story.DWARF_OK, func():
		cam_to = null; flags.dwarf = true; revive_all(); load_room("house_open"); snd("door"); ui.objective = "Выйдите из дома"
		gain_xp(100)   # усмирили карлика: опыт за событие, партия выходит на 2-й уровень (открывается вторая усиленная атака)
		for h in heroes: heal(h, h.maxhp)
		points = [{"p": Vector2(3.3, 4.3) * T, "t": "Осмотреть тело", "f": func(): say(Story.BODY)}, {"p": Vector2(0.6, 4) * T, "t": "Выйти", "f": func(): go(enter_village), "exit": true}])
# ---------------- засада и Гравано
func ambush() -> void:
	points = []; ui.objective = ""; kills = 0
	for i in 4: spawn("cultist", i * TAU / 4 + 0.4)
	for i in 3: spawn("cultmage", i * TAU / 3 + 1.1)
	shake = 5; snd("boom", 0, 0.7)
	say(Story.AMBUSH, func(): set_phase("wave"); ui.objective = "Отбейтесь от культистов"; spawnq = ["cultist", "cultmage", "cultist", "cultmage", "cultist", "cultist"]; spawn_t = 4.0)
func spawn(k: String, a := randf() * TAU) -> void:
	var q: Vector2 = heroes[lead].p + Vector2.from_angle(a) * randf_range(125, 165)
	var st := R.mob_stats(k); var u = add_unit(k, 1, q.clamp(Vector2(40, 40), Vector2(info.wx - 40, info.wy - 40)), {"hp": st.maxhp, "spd": 60.0}); apply_stats(u, st, false); u.face = (heroes[lead].p - u.p).normalized(); u.cd = randf_range(0.6, 1.8); burst(u.p, Color("6a625c"), 16)
func battle_done() -> void:
	if bot: print("BOT battle party=%.2f" % party())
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
		if i == 1: nos += 1; say(Story.GRAV_NO[(nos - 1) % 3], join); return
		say(Story.GRAV_YES, func():
			guest = grav; guest.sleep = false; guest.spd = 92.0; ui.objective = "Следуйте за Гравано Данте"; ui.toast("ГРАВАНО ДАНТЕ В ПАРТИИ")
			points = [{"p": Vector2(1.4, 9.3) * T, "t": "Идти к базе культа", "f": func(): finish(), "exit": true}]))
func finish() -> void:
	if switching: return
	switching = true; set_phase("end")
	ui.fade_out(func(): switching = false; state = "end"; ui.titles(Story.END, func(): ui.end_t = 0.01))
func revive_all() -> void:
	for h in heroes:
		if h.down: h.down = false; h.hp = h.maxhp * 0.5
func check(title: String, dc: int, mod: int, cb: Callable) -> void:   # проверка: 1к20 + бонус, "грязная" двадцатка считается
	if flags.get("confuse", false): mod -= 2; flags.erase("confuse")   # Смятение от прошлой единицы
	var d := randi_range(1, 20); var ok: bool = (d + mod >= dc or d == 20) and d != 1
	if d == 20: flags.insp_next = true   # Вдохновение на начало ближайшего боя
	if d == 1: flags.confuse = true
	ui.roll(title, dc, [{"k": heroes[lead].key, "d": d, "m": mod, "ok": ok}], func(): cb.call(ok))

# ================================================================ цикл
func busy() -> bool: return state != "play" or ui.active() or switching
func fighting() -> bool: return phase == "wave"
func _process(dt: float) -> void:
	dt = minf(dt, 0.05); tm += dt; bg.frame = int(tm * 8) % 6
	for p in patches: p.frame = bg.frame
	bg.visible = state == "play"
	if bot: _bot(dt)
	if state == "play" and heroes.size() > 0:
		var b := busy()
		if not b: _sim(dt)
		for u in units.duplicate():
			if b: u.moving = false
			u.tick(dt)
			if u.dead and u.dieT > 0.35:
				if u.key in ["cultist", "cultmage"]: corpses.append({"k": u.key, "p": u.p, "f": randi() % 4, "a": PI / 2 * (1 if randf() < 0.5 else -1)})
				if corpses.size() > 60: corpses.pop_front()
				kill_node(u)
		var tgt: Vector2 = cam_to if cam_to != null else w2s(heroes[lead].p) + Vector2(0, -10)
		if AMB.has(room) and not room.begins_with("house"): tgt = tgt.clamp(Vector2(240, 135), Vector2(info.w - 240, info.h - 135))
		cam.position = cam.position.lerp(tgt, 1.0 - exp(-dt * 5)); shake = maxf(0, shake - dt * 13)
		cam.offset = Vector2(randf_range(-shake, shake), randf_range(-shake, shake)).round()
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
	kb_aim = true; var e = nearest(u, maxf(u.rng * 1.3, 60))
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
	if spawnq.size() > 0:
		spawn_t -= dt
		if spawn_t <= 0: spawn_t = 0.45; spawn(spawnq.pop_front())
	if phase == "wave" and spawnq.is_empty() and foes(0).is_empty(): battle_done()
	if heroes.all(func(q): return q.down) and not restarting and flags.get("inv", []).has("elixir"):   # Элексир возрождения
		flags.inv.erase("elixir"); revive_all()
		for z in heroes: z.hp = z.maxhp
		ui.flash = 0.9; ui.toast("ЭЛЕКСИР ВОЗРОЖДЕНИЯ!", 3.0); snd("ok"); burst(heroes[lead].p, Color("ff9a3a"), 30); ring(heroes[lead].p, 80, Color("ffcf60"), 0.6)
	if heroes.all(func(q): return q.down) and not restarting:
		restarting = true; ui.toast("ПАРТИЯ ПАЛА. ЕЩЁ РАЗ")
		later(2.0, func(): go(retry))
func npc_ai(u, dt: float) -> void:
	if u.chase.is_valid():
		var h = heroes[lead]
		if u.p.distance_to(h.p) < 26: u.face = (h.p - u.p).normalized(); h.face = -u.face; u.chase.call()
		else:
			walk_to(u, h.p, dt)
			if cam_to != null: cam_to = w2s(u.p)
		return
	if u.patrol.size() < 2: return
	u.ti -= dt
	if u.ti > 0: return
	var q: Vector2 = near_free(u.patrol[u.pi] * T)
	if u.p.distance_to(q) < 9: u.pi = (u.pi + 1) % u.patrol.size(); u.ti = randf_range(1.0, 3.0)
	else: walk_to(u, q, dt)
func follower(u, dt: float) -> void:
	if u.wait: return
	var h = heroes[lead]; var rng: float = u.rng
	var e = nearest(u, rng if rng > 60 else 62.0)
	var q := h.p + slot(heroes.find(u)) if not h.down else u.p as Vector2
	if phase in ["ambush", "stumble", "dwarf"]: e = null   # призрака оружием не взять
	if e:
		var d: float = u.p.distance_to(e.p)
		if rng < 60 and d > rng * 0.8: walk_to(u, e.p, dt)
		elif u.p.distance_to(q) > 46: walk_to(u, q, dt, 1.15)
		if d < rng and (rng < 60 or clear_line(u.p, e.p)): u.face = (e.p - u.p).normalized(); attack(u, u.face, 1.6)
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
	var e = nearest(u, 420.0, u.team == 0)
	if not e:
		if u.team == 0 and not heroes[lead].down and u.p.distance_to(heroes[lead].p) > 40: walk_to(u, heroes[lead].p, dt, 1.1)
		return
	var d: float = u.p.distance_to(e.p)
	if u.key == "cultmage" and d > 26:
		if u.cd2 <= 0 and d < 150 and clear_line(u.p, e.p): cursed_sign(u, e.p); return   # Проклятый знак
		if d > 130 or not clear_line(u.p, e.p): walk_to(u, e.p, dt)
		elif u.cd <= 0: u.face = (e.p - u.p).normalized(); u.cd = u.acd * randf_range(0.9, 1.3); u.play_attack(); snd("bolt", -4, 0.7); shoot(u, u.face, "hex", {"d": 10}, 120.0)
		return
	if u.key == "cultist" and u.team == 1 and u.cd2 <= 0 and d > 34 and d < 95 and clear_line(u.p, e.p):   # Фанатичный выпад: рывок до 2 клеток + 2к8+M
		u.cd2 = 9.0; var dir: Vector2 = (e.p - u.p).normalized(); u.face = dir; u.dash = 0.22; u.dashv = dir * 380; u.play_attack(); snd("swing", -2, 0.8)
		later(0.24, func():
			if is_instance_valid(u) and not u.dead and is_instance_valid(e) and u.p.distance_to(e.p) < 34: slash(e.p, dir); deal(u, e, {"k": 2}, dir * 90))
		return
	if d > u.rng * 0.85 + (8 if e.boss else 0): walk_to(u, e.p, dt)
	elif u.cd <= 0:
		u.face = (e.p - u.p).normalized(); u.cd = u.acd * randf_range(1.0, 1.4); u.play_attack(); snd("swing", -8); slash(u.p + u.face * 8, u.face); deal(u, e, {}, u.face * 60)
func cursed_sign(u, at: Vector2) -> void:   # спасбросок против СЛ культиста, провал - Метка (урон x1.5) на 5 с, единица - на 10 с
	u.cd2 = 12.0; u.cd = 1.0; u.face = (at - u.p).normalized(); u.play_attack(); snd("bolt", -2, 0.5); ring(at, 40, Color("ff3a28"), 0.8)
	later(0.8, func():
		if not is_instance_valid(u) or u.dead: return
		aoe_fx(at, 40, Color("ff3a28"))
		for h in foes(u.team):
			if h.p.distance_to(at) < 40 and not h.inf:
				var r := randi_range(1, 20)
				if r == 20: nat(h, "coll")
				elif r == 1 or r + h.sv + (2 if h.coll > 0 else 0) < u.dc + (2 if u.insp > 0 else 0):
					h.mark = 10.0 if r == 1 else 5.0; burst(h.p, Color("ff3a28"), 10); nums.append({"p": w2s(h.p) + Vector2(0, -40), "t": 0.8, "s": "МЕТКА", "c": Color("ff5a40")}))
func attack(u, dir: Vector2, slow := 1.0) -> void:
	if u.cd > 0: return
	u.cd = u.acd * slow / (1.4 if u.rage > 0 else 1.0); u.face = dir; u.play_attack()
	if u.proj != "": snd("bolt" if u.proj != "arrow" else "swing", -5); shoot(u, dir, u.proj, {}, 230.0); return
	snd("swing", -3); slash(u.p + dir * 8, dir)
	var hits := []; var best = null; var bd := 1e9
	for e in foes(u.team):
		var d: Vector2 = e.p - u.p
		if d.length() < u.rng + (12 if e.boss else 0) and (d.length() < 12 or dir.dot(d.normalized()) > 0.2):
			hits.append(e)
			if d.length() < bd: bd = d.length(); best = e
	if best == null: return
	if u.key == "fighter":   # удар мечом по цели, остальные в конусе получают M (рассечение)
		if deal(u, best, {}, dir * 80).hit:
			for e in hits:
				if e != best: hurt(e, u.mm, dir * 40)
	elif u.key == "barbarian":
		for e in hits: deal(u, e, {}, dir * 80)
	else: deal(u, best, sneak(u, best), dir * 80)
func sneak(u, e) -> Dictionary:   # скрытая атака плута +nк6: цель оглушена, помечена или в клещах (союзник с другой стороны)
	if u.key != "rogue": return {}
	var ok: bool = e.stun > 0 or e.mark > 0
	for h in units:
		if not ok and h != u and h.team == u.team and not h.dead and not h.down and not h.sleep and h.p.distance_to(e.p) < 32 and (h.p - e.p).dot(u.p - e.p) < 0: ok = true
	return {"bonus": [u.nd, 6]} if ok else {}
func dice(n: int, d: int, b: int) -> int:
	var s := b
	for i in n: s += randi_range(1, d)
	return s
func nat(u, kind: String) -> void:   # бафф или дебафф от натуральных 20/1, не чаще раза в 3 с; одинаковые не складываются
	if u.natcd > 0: return
	u.natcd = 3.0
	var t := ""
	match kind:
		"insp": u.insp = 3.0; t = "ВДОХНОВЕНИЕ"
		"expo": u.expo = 3.0; t = "РАСКРЫТ"
		"coll": u.coll = 3.0; t = "СОБРАН"
	nums.append({"p": w2s(u.p) + Vector2(0, -50), "t": 0.8, "s": t, "c": Color("8fdcff") if kind != "expo" else Color("ff8a6a")})
## Единый урон для всех (баланс.txt): max(1, floor((K x крит + M) x min(2, множители) x спас)).
## spec: t = "atk" | "save" | "auto"; k - множитель числа костей (2n, 3n); n - число костей явно; d - кость (по умолчанию оружие);
## m - прибавлять M; add - плюс к урону; bonus = [n, d] доп. кости (скрытая атака); adv - преимущество.
func deal(src, e, spec: Dictionary, kb := Vector2.ZERO) -> Dictionary:
	var res := {"hit": false, "ctrl": false, "ext": false, "dmg": 0}
	if e == null or not is_instance_valid(e) or e.dead or e.down or e.inv > 0: return res
	if e.ghost: hurt(e, 0, kb); return res
	var ok_src: bool = src != null and is_instance_valid(src)
	var ib := 2 if ok_src and src.insp > 0 else 0
	var t: String = spec.get("t", "atk"); var crit := false; var half := false
	if t == "atk":
		var r := randi_range(1, 20)
		if spec.get("adv", false): r = maxi(r, randi_range(1, 20))
		if r == 1 or (r < 20 and r + (src.hit if ok_src else 5) + ib < e.ac - (2 if e.expo > 0 else 0)):
			if r == 1 and ok_src: nat(src, "expo")
			nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -34), "t": 0.5, "s": "МИМО", "c": Color("958aa6")}); return res
		if r == 20:
			crit = true; nums.append({"p": w2s(e.p) + Vector2(0, -44), "t": 0.8, "s": "КРИТ", "c": Color("ffd94a")})
			if ok_src: nat(src, "insp")
	elif t == "save":
		var r := randi_range(1, 20)
		if r == 20:
			nat(e, "coll"); nums.append({"p": w2s(e.p) + Vector2(0, -34), "t": 0.6, "s": "УВЕРНУЛСЯ", "c": Color("8fdcff")}); return res
		if r == 1: res.ext = true
		elif r + e.sv + (2 if e.coll > 0 else 0) >= (src.dc if ok_src else 12) + ib: half = true
	var n: int = int(spec.get("n", (src.nd if ok_src else 1) * int(spec.get("k", 1))))
	var K := R.roll(n * (2 if crit else 1), int(spec.get("d", src.die if ok_src else 6)))
	var b: Array = spec.get("bonus", [])
	if b.size() == 2: K += R.roll(int(b[0]) * (2 if crit else 1), int(b[1]))
	var base: float = K + ((src.mm if ok_src else 0) if spec.get("m", true) else 0) + int(spec.get("add", 0))
	var mul := 1.0
	if ok_src and src.rage > 0: mul *= 1.4
	if e.mark > 0: mul *= 1.5
	if e == guest: mul *= 0.25
	var dmg := maxi(1, int(floor(base * minf(2.0, mul) * (0.5 if half else 1.0))))
	hurt(e, dmg, kb)
	res.hit = true; res.dmg = dmg; res.ctrl = not half and not e.boss
	return res
func shoot(u, dir: Vector2, k: String, spec: Dictionary, sp: float, pierce := false) -> void: projs.append({"p": u.p + dir * 8, "v": dir * sp, "k": k, "src": u, "spec": spec, "t": 1.4, "team": u.team, "pierce": pierce, "hit": []})
func _projs(dt: float) -> void:
	for q in projs.duplicate():
		q.p += q.v * dt; q.t -= dt
		if randf() < 0.5: part(q.p, Vector2.ZERO, 0.25, pcol(q.k), 11.0)
		if q.t <= 0 or not free_at(q.p): projs.erase(q); burst(q.p, pcol(q.k), 4); continue
		for e in foes(q.team):
			if e.p.distance_to(q.p) < (16 if e.boss else 10) and not q.hit.has(e):
				q.hit.append(e)
				var g = q.spec.get("grp")   # веер ножей: не больше 2 ножей в одну цель
				if g != null:
					if int(g.get(e, 0)) >= 2: continue
					g[e] = int(g.get(e, 0)) + 1
				deal(q.src, e, q.spec, q.v.normalized() * 50)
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
	e.flash = 0.18 if e.boss else 0.8; e.kb = kb * (0.0 if e.boss else 1.0); snd("hit", -8)
	nums.append({"p": w2s(e.p) + Vector2(randf_range(-6, 6), -34), "t": 0.6, "s": str(int(round(dmg))) if not e.inf else "0", "c": Color("ffe274") if e.team == 1 else Color("ff6a50")})
	if e.inf: return
	e.hp -= dmg
	if e.key in ["skeleton", "wraith", "boss"]: burst(e.p, Color("dcc795"), 3)
	else: burst(e.p, Color("a01822"), 4); gore(e.p, 3)
	if e.hp <= 0:
		if e.hero and e.rage > 0: e.hp = 1; return
		e.hp = 0
		if e.hero: e.down = true; ui.toast("%s без сознания" % Story.NAMES[e.key])
		elif e == guest: e.hp = e.maxhp
		else:
			e.dead = true
			if e.team == 1: kills += 1; loot(e)
			if e.key in ["skeleton", "wraith", "boss"]: burst(e.p, Color("b25cff"), 12)
			else: gore(e.p, 12)
func heal(u, v: float) -> void:
	u.hp = minf(u.maxhp, u.hp + v); burst(u.p, Color("ffe274"), 8); nums.append({"p": w2s(u.p) + Vector2(0, -34), "t": 0.8, "s": "+%d" % int(v), "c": Color("7dff7a")})
func aoe_fx(c: Vector2, r: float, col: Color) -> void: ring(c, r, col); burst(c, col, 20); booms.append({"p": c, "t": 0.35, "c": col})
func aoe(c: Vector2, r: float, src, spec: Dictionary, st := 0.0, col := Color.WHITE) -> void:   # каждая цель спасается сама; успех - половина урона и без оглушения
	aoe_fx(c, r, col)
	for e in foes(src.team):
		if e.p.distance_to(c) < r + (8 if e.boss else 0):
			var res := deal(src, e, spec, (e.p - c).normalized() * 130)
			if res.ctrl and st > 0: e.stun = maxf(e.stun, st * (2.0 if res.ext else 1.0))
func heal_roll(u, k: int) -> float: return float(R.roll(u.nd * k, 6) + u.mm)   # лечение: кости без броска точности
func skill(u, i: int, dir: Vector2) -> void:
	if u.mem <= i or u.cds[i] > 0 or u.down: return
	u.cds[i] = R.SKILL_CD[u.key][i]; u.face = dir; u.play_attack(); var col: Color = C[u.key].c; snd("bolt" if i == 0 else "boom", -2, 0.8)
	if u == heroes[lead]: nums.append({"p": w2s(u.p) + Vector2(0, -40), "t": 1.0, "s": Story.SKILLS[u.key][i], "c": col})
	match [u.key, i]:
		["fighter", 0]: aoe(u.p + dir * 18, 30, u, {"t": "save"}, 1.0, col)   # Удар щитом: nк8+M, оглушение 1 с
		["fighter", 1], ["barbarian", 0]:   # Рывок щитом 2nк8+M / Прыжок 2nк6+M с оглушением 1 с
			var fr: bool = u.key == "fighter"
			u.dash = 0.3; u.dashv = dir * 400; u.inv = 0.35
			later(0.3, func():
				if is_instance_valid(u): shake = 5; aoe(u.p, 50, u, {"t": "save", "k": 2, "d": 8 if fr else 6}, 0.0 if fr else 1.0, col))
		["paladin", 0]: shake = 4; aoe(u.p, 44, u, {"t": "save", "k": 2, "d": 6}, 0.6, col)   # Удар молота вокруг себя
		["paladin", 1]:   # Печать света: 6 импульсов за 3 с, nк4+1 врагам и столько же ОЗ союзникам
			var c: Vector2 = u.p
			for k in 6:
				later(0.5 * k, func():
					if not is_instance_valid(u): return
					aoe(c, 74, u, {"t": "auto", "d": 4, "m": false, "add": 1}, 0.0, Color("ffe274"))
					var v := float(R.roll(u.nd, 4) + 1)
					for h in heroes:
						if not h.down and h.p.distance_to(c) < 74: heal(h, v))
		["barbarian", 1]: u.rage = 6.0; burst(u.p, Color("ee2c24"), 30)   # Кровавая ярость: урон x1.4, атаки чаще в 1.4 раза, ОЗ не ниже 1
		["rogue", 0]:   # Веер ножей: 5 ножей по nк4+M, не больше 2 в одну цель
			var g := {}
			for k in 5: shoot(u, dir.rotated((k - 2) * 0.18), "knife", {"d": 4, "grp": g}, 260.0)
		["rogue", 1]:   # Шаг в тень: телепорт за спину, атака с преимуществом 3nк6+M (+скрытая), неуязвимость 0.8 с
			var e = nearest(u, 220.0)
			if e:
				burst(u.p, Color("2c283c"), 20); u.p = near_free(e.p + (e.p - u.p).normalized() * 14); u.inv = 0.8
				var sp := {"k": 3, "d": 6, "adv": true}; sp.merge(sneak(u, e)); deal(u, e, sp, Vector2.ZERO); burst(u.p, col, 20)
		["mage", 0]:   # Цепная молния: до 5 целей, прыжок 110, 2nк6+M, каждая спасается
			var from: Vector2 = u.p; var hit := []
			for k in 5:
				var bd := 110.0; var b = null
				for e in foes(0):
					if not hit.has(e) and e.p.distance_to(from) < bd: bd = e.p.distance_to(from); b = e
				if b == null: break
				rings.append({"line": [w2s(from) + Vector2(0, -13), w2s(b.p) + Vector2(0, -13)], "t": 0.3, "m": 0.3, "c": Color("a6e4ff")}); hit.append(b); deal(u, b, {"t": "save", "k": 2, "d": 6}); from = b.p
		["mage", 1]:   # Осколочный шторм: все в 260, каждый ровно один раз, 3nк6+M, оглушение 0.8 с
			shake = 6
			for e in foes(0):
				if e.p.distance_to(u.p) < 260:
					aoe_fx(e.p, 22, Color("52a8ff")); var res := deal(u, e, {"t": "save", "k": 3, "d": 6}, (e.p - u.p).normalized() * 80)
					if res.ctrl: e.stun = maxf(e.stun, 0.8 * (2.0 if res.ext else 1.0))
		["cleric", 0]:   # Лечение: +2nк6+M союзникам в 110
			ring(u.p, 110, col)
			for h in heroes:
				if not h.down and h.p.distance_to(u.p) < 110: heal(h, heal_roll(u, 2))
		["cleric", 1]:   # Круг воскрешения: поверженным в 150 - 30% ОЗ, остальным +2nк6+M
			ring(u.p, 150, col)
			for h in heroes:
				if h.p.distance_to(u.p) >= 150: continue
				if h.down: h.down = false; h.hp = roundf(h.maxhp * 0.3); burst(h.p, col, 16)
				else: heal(h, heal_roll(u, 2))
		["ranger", 0]: shoot(u, dir, "arrow", {"k": 2}, 340.0, true)   # Пробивной выстрел: 2nк8+M по каждому на линии
		["ranger", 1]:   # Град стрел: 12 стрел по кругу, 2nк8+M
			for k in 12: shoot(u, dir.rotated(k * TAU / 12), "arrow", {"k": 2}, 240.0, true)
		["necro", 0]:   # Проклятие: всем в 110 nк6 и Метка (урон x1.5) на 5 с
			for e in foes(0):
				if e.p.distance_to(u.p) < 110: e.mark = 5.0; deal(u, e, {"t": "auto", "d": 6, "m": false}); burst(e.p, col, 8)
		["necro", 1]:   # Поднять павших: 3 скелета-миньона уровня L-2 на 12 с
			var st := R.mob_stats("skeleton", maxi(1, u.lvl - 2))
			for k in 3:
				var z = add_unit("skeleton", 0, u.p + Vector2.from_angle(k * TAU / 3) * 20, {"hp": st.maxhp, "spd": 64.0, "life": 12.0}); apply_stats(z, st, false); burst(z.p, col, 14)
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
	for q in points:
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
	for q in parts: fx.draw_rect(Rect2((w2s(q.p) + Vector2(0, -q.z * 0.866)).floor(), Vector2.ONE * (2 if q.t > 0.25 else 1)), Color(q.c, minf(1, q.t * 4)))
	for q in projs:
		var s := (w2s(q.p) + Vector2(0, -11)).floor(); var d: Vector2 = w2s(q.p + q.v.normalized() * 7) - w2s(q.p)
		if q.k in ["arrow", "knife"]: fx.draw_line(s - d * 0.7, s + d * 0.7, pcol(q.k), 1.0)
		else: fx.draw_rect(Rect2(s - Vector2(2, 2), Vector2(4, 4)), pcol(q.k)); fx.draw_rect(Rect2(s - Vector2(1, 1), Vector2(2, 2)), Color.WHITE)
	for u in units:
		if u.dead or u.boss or u.sleep or u.hero or u == guest or u.hp >= u.maxhp: continue
		var s := w2s(u.p).round() + Vector2(-6, -35); fx.draw_rect(Rect2(s - Vector2(1, 1), Vector2(14, 3)), Color("0d0912")); fx.draw_rect(Rect2(s, Vector2(12 * u.hp / u.maxhp, 1)), Color("c8403a") if u.team == 1 else Color("5a8a48"))
	for q in nums: fx.draw_string_outline(ui.font, q.p.round() + Vector2(-60, 0), q.s, HORIZONTAL_ALIGNMENT_CENTER, 120, 8, 2, Color("0d0912")); fx.draw_string(ui.font, q.p.round() + Vector2(-60, 0), q.s, HORIZONTAL_ALIGNMENT_CENTER, 120, 8, q.c)
func cur_point():
	if state != "play" or heroes.is_empty(): return null
	var b = null; var bd := 1e9
	for q in points:
		var d: float = q.p.distance_to(heroes[lead].p)
		if d < 30.0 and d < bd: bd = d; b = q
	return b
func interact(k := "E") -> void:
	var q = cur_point()
	if q == null or fighting() or q.get("key", "E") != k: return
	snd("blip")
	if q.has("mem"): points.erase(q)
	q.f.call()
func _unhandled_input(ev: InputEvent) -> void:
	if ev is InputEventMouseMotion or ev is InputEventMouseButton: kb_aim = false
	if ui.handle(ev): return
	if busy(): return
	var h = heroes[lead]
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_E: interact()
			KEY_F: interact("F")
			KEY_ESCAPE: ui.pause()
			KEY_Q: skill(h, 1, auto_aim(h) if kb_aim else aim)
			KEY_K: skill(h, 0, auto_aim(h))
			KEY_TAB: cycle()
			KEY_SPACE: do_dash()
			KEY_1, KEY_2, KEY_3, KEY_4:
				var n: int = ev.physical_keycode - KEY_1
				if n < heroes.size() and not heroes[n].down and not heroes[n].wait: set_lead(n)
	elif ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT: skill(h, 0, aim)
func set_lead(n: int) -> void: lead = n; ui.toast(Story.NAMES[heroes[n].key]); burst(heroes[n].p, Color("ffd94a"), 8)
func cycle() -> void:
	for k in heroes.size():
		var n := (lead + 1 + k) % heroes.size()
		if not heroes[n].down and not heroes[n].wait: set_lead(n); return
func do_dash() -> void:   # рывок только вперёд, куда смотрит герой; кулдаун 1 с, неуязвимость 0.3 с
	var h = heroes[lead]
	if h.dash > 0 or h.dcd > 0 or h.down or h.stun > 0: return
	h.dash = 0.15; h.dashv = h.face.normalized() * 300; h.inv = 0.3; h.dcd = 1.0; snd("swing", 0, 0.7)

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
		var p := bot_party if bot_party != "" else OS.get_environment("BOT_PARTY")
		var ps := Array(p.strip_edges().replace("\"", "").split(",", false))
		if ps.size() == PARTY and ps.all(func(k): return ORDER.has(k)): ui.sel = ps
		elif p != "": print("BOT bad party '%s', default %s" % [p, ui.sel])
		shot("menu")
		if OS.get_environment("BOT_CONT") != "": continue_game(); print("BOT continue ", retry.get_method(), " ", party_ids)
		else: print("BOT party ", ui.sel); ui.confirm()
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
		var r: float = u.rng
		if u.p.distance_to(e.p) > r * 0.8: walk_to(u, e.p, dt)
		else: attack(u, (e.p - u.p).normalized())
	elif bot_goal != null and points.has(bot_goal): walk_to(u, near_free(bot_goal.p), dt)
	if u.moving: lead_dir = u.face
	return Vector2.ZERO
