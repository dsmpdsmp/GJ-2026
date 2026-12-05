extends Control
## Меню, диалоги, броски кубов, записки, HUD. Только пиксельный шрифт.
const Story = preload("res://scripts/story.gd")
const D20 = preload("res://scripts/d20.gd")
const ICO = preload("res://scripts/icons.gd")
const TV = preload("res://scripts/tavern.gd")   # выбор отряда в таверне
var tv = null
func tvs():
	if tv == null: tv = TV.new(self)
	return tv
var main
var font: FontFile
var lines: Array = []
var li := 0
var shown := 0.0
var cb := Callable()
var talking := false
var still := ""
var note_t := ""
var page := "main"
var mcur := 0
var paused := false
var rtitle := ""
var rdc := 10
var otitle := ""
var ropts: Array = []
var ocb := Callable()
var rolls: Array = []
var rt := 0.0
var rcb := Callable()
var fade := 1.0
var fadecb := Callable()
var fading := false
var tst := ""
var tst_t := 0.0
var sel: Array = ["fighter", "rogue", "mage", "cleric"]
var objective := ""
var pops: Array = []   # очередь всплывающих достижений
var pop_t := 0.0
var saved_s := ""
var flash := 0.0
var title_l: Array = []
var ti_ := 0
var tshown := 0.0
var tcb := Callable()
var ocur := 0
var cur := 0
var end_t := 0.0
var boss = null
var tm := 0.0
var die
var hp_lag := 0.0       # светлый след за убывающим здоровьем
var hp_who = null
var xp_shown := 0.0     # полоска опыта догоняет настоящий опыт
var xp_pops: Array = [] # всплывающие "+10 ОП" у полоски
var ready_t := [0.0, 0.0, 0.0]   # вспышка ячейки, когда навык перезарядился
var was_cd := [0.0, 0.0, 0.0]
# дешифровщик: диск шифра Цезаря. Внешнее кольцо - руны культа (по одной на букву), внутреннее - буквы, его крутят.
# Сдвиг = на сколько повёрнут диск. Верный сдвиг читает надпись, неверный обжигает читающего (main.disc_burn).
const AB := "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
var dc_on := false
var dc_plain := ""       # открытый текст ("~" - размытая буква, её не прочесть)
var dc_key := 0          # верный сдвиг
var dc_sh := 0           # куда повёрнут диск сейчас
var dc_lamp := 3         # сколько первых букв подсвечивает фонарь
var dc_hint := ""
var dc_cb := Callable()  # cb(прочли: bool)
var dc_err := 0.0
var dc_done := 0.0
var dc_rot := 0.0        # плавный поворот внутреннего кольца
var dc_burn := ""        # надпись об ожоге
var dc_hov := false      # мышь над кнопкой "Прочесть"
var dc_page := 0         # длинная записка: страницы по DC_ROWS строк (W/S или клик по тексту)
const DC_ROWS := 6
var rune_bits: Array = []   # узор 3x5 (зеркальный 5x5) для каждой из 32 рун
var rneed := 0
var ach_pg := 0
# записки культа (L): список слева, текст справа. Найденную, но не прочтённую записку можно расшифровать прямо отсюда
var notes_on := false
var notes_cur := 0
var notes_new := 0.0   # счётчик в углу мигает после новой записки
const NT_ROW := Rect2(22, 44, 156, 30)   # первая строка списка, дальше вниз через 31
const NT_TXT := Rect2(188, 44, 270, 186)
var shop := false   # окно торговли аукциона
var scur := 0
var smsg := ""
const INK := Color("0d0912")
const PAPER := Color("ddd3b8")
const GOLD := Color("efc659")

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; die = D20.new()
	font = load("res://assets/pixel.ttf"); font.antialiasing = TextServer.FONT_ANTIALIASING_NONE; font.hinting = TextServer.HINTING_NONE; font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	_rune_init()
func active() -> bool: return paused or talking or note_t != "" or ropts.size() > 0 or rolls.size() > 0 or fading or shop or dc_on or notes_on
func shop_open(i: int, msg: String) -> void: shop = true; scur = i; smsg = msg; main.snd("blip")
func say(l: Array, c := Callable()) -> void:
	if l.is_empty():
		if c.is_valid(): c.call()
		return
	lines = l; li = 0; shown = 0; cb = c; talking = true; _special()
func _special() -> void:
	while li < lines.size() and (lines[li][0].begins_with("st_") or lines[li][0] == ""):
		still = lines[li][0]; li += 1
	if li >= lines.size():
		talking = false
		if cb.is_valid(): cb.call()
func next() -> void:
	if not talking: return
	if shown < lines[li][1].length(): shown = 9999; return
	if ad() == Story.ADS.size() - 1: main.achieve("reader")
	main.snd("blip", -4); li += 1; shown = 0; _special()
func cancel() -> void: talking = false; rolls = []; ropts = []; note_t = ""; still = ""   # сцена сменилась: старый разговор и бросок не должны сработать
func note(s: String) -> void: note_t = s
func choose(t: String, o: Array, c: Callable) -> void: otitle = t; ropts = o; ocb = c; ocur = 0
func roll(t: String, dc: int, r: Array, c: Callable, need := 0) -> void: rtitle = t; rdc = dc; rolls = r; rt = 0; rcb = c; rneed = need
func disc(plain: String, key: int, hint: String, lamp: int, c: Callable) -> void:
	dc_on = true; dc_plain = plain; dc_key = posmod(key, AB.length()); dc_sh = 0; dc_rot = 0.0; dc_lamp = lamp; dc_hint = hint; dc_cb = c; dc_err = 0.0; dc_done = 0.0; dc_burn = ""; dc_page = 0
	main.snd("door", -10, 1.6)
func caesar(s: String, k: int) -> String:   # сдвиг каждой буквы по кругу алфавита; пробелы, знаки и "~" не трогаем
	var o := ""
	for ch in s:
		var i := AB.find(ch); o += AB[posmod(i + k, AB.length())] if i >= 0 else ch
	return o
func dc_turn(d: int) -> void:
	if dc_done > 0: return
	dc_sh = posmod(dc_sh + d, AB.length()); main.snd("dice", -8, 1.4)
func dc_read() -> void:   # "Прочесть": верный сдвиг или ожог
	if dc_done > 0: return
	if dc_sh == dc_key: dc_done = 0.01; main.snd("ok"); flash = 0.35; return
	dc_err = 0.7; main.snd("fail", -4); dc_burn = main.disc_burn()
func dc_quit() -> void:
	if dc_done > 0: return
	dc_on = false; main.snd("blip", -6); dc_cb.call(false)
func _rune_init() -> void:   # 32 разных руны: зеркальный узор 5x5 с осью посередине
	var seen := {}; var salt := 0
	for i in AB.length():
		var b := 0
		while true:
			b = (str(AB[i]) + "рог" + str(salt)).hash() & 0x7fff; salt += 1
			var n := 0
			for k in 15: n += (b >> k) & 1
			if n >= 6 and n <= 10 and (b & 0x4924) != 0 and not seen.has(b): break   # не пустая, не сплошная, средняя колонка задета
		seen[b] = true; rune_bits.append(b)
func rune(ch: String, o: Vector2, cell: float, col: Color) -> void:
	var i := AB.find(ch)
	if ch == "~":   # размытая вода: клякса вместо руны
		draw_rect(Rect2(o + Vector2(0, cell), Vector2(cell * 5, cell * 3)), Color(col, 0.35)); draw_rect(Rect2(o + Vector2(cell, cell * 2), Vector2(cell * 3, cell)), Color(col, 0.6)); return
	if i < 0: return
	var b: int = rune_bits[i]
	for y in 5:
		for x in 3:
			if (b >> (y * 3 + x)) & 1:
				for xx in ([x, 4 - x] if x < 2 else [2]): draw_rect(Rect2(o + Vector2(xx * cell, y * cell), Vector2(cell, cell)), col)
func pause() -> void: paused = true; mcur = 0; page = "main"; saved_s = ""; main.snd("blip")
func fade_out(c: Callable) -> void: fading = true; fadecb = c
func titles(l: Array, c: Callable) -> void: title_l = l; ti_ = 0; tshown = 0; tcb = c; fade = 0.0
func tnext() -> void:
	if tshown < title_l[ti_].length(): tshown = 999; return
	main.snd("blip", -6); ti_ += 1; tshown = 0
	if ti_ >= title_l.size(): title_l = []; tcb.call()
func toast(s: String, t := 2.2) -> void: tst = s; tst_t = t
func _process(dt: float) -> void:
	tm += dt
	if main.state == "menu" and page == "pick": tvs().step(dt)
	if pops.size() > 0 and not paused:
		pop_t += dt
		if pop_t > 3.4: pops.pop_front(); pop_t = 0.0
	if paused: queue_redraw(); return
	_hot_step(dt)
	if talking:
		var b := int(shown / 3); shown += dt * 48
		if int(shown / 3) != b and shown < lines[li][1].length(): main.snd("blip", -16, 1.3)
	if rolls.size() > 0:
		var b := int(rt * 14); rt += dt
		if rt < 1.5 and int(rt * 14) != b: main.snd("dice", -4)
		if rt >= 1.5 and rt - dt < 1.5: main.snd("ok" if rolls.any(func(x): return x.ok) else "fail")
	if fading:
		fade += dt * 2.2
		if fade >= 1: fade = 1; fading = false; fadecb.call()
	else: fade = maxf(0, fade - dt * 1.4)
	tst_t -= dt; flash = maxf(0, flash - dt * 2.2); dc_err = maxf(0, dc_err - dt); notes_new = maxf(0, notes_new - dt)
	if dc_on:
		var tgt := float(dc_sh); var d := fposmod(tgt - dc_rot + 16.0, 32.0) - 16.0; dc_rot = fposmod(dc_rot + d * minf(1.0, dt * 14.0), 32.0)   # кольцо доворачивается плавно, коротким путём
		if dc_done > 0:
			dc_done += dt
			if dc_done > 1.8: dc_on = false; dc_done = 0.0; dc_cb.call(true)
	if title_l.size() > 0: tshown += dt * 30
	if main.state == "end" and end_t > 0: end_t += dt
	queue_redraw()
func pick(k: String) -> void:
	if sel.has(k): sel.erase(k)
	elif sel.size() < main.PARTY: sel.append(k)
	main.snd("blip")
func confirm() -> void:
	if sel.size() == main.PARTY: main.snd("ok"); main.start_titles()
func bot_next() -> void:
	if fading: return
	if note_t != "": note_t = ""
	elif ropts.size() > 0:
		main.shot("choice"); var seen: bool = bseen.has(otitle) or OS.get_environment("BOT_FIRST") != ""; bseen[otitle] = true; pick_opt(0 if seen else mini(1, ropts.size() - 1))
	elif dc_on:
		if OS.get_environment("BOT_DISCFAIL") != "" and dc_burn == "" and dc_done <= 0: main.shot("disc_start"); dc_read(); main.shot("disc_burn"); return   # тест: сначала неверный сдвиг
		if dc_done <= 0 and dc_sh != dc_key: dc_turn(1 if posmod(dc_key - dc_sh, 32) < 16 else -1)
		elif dc_done <= 0: main.shot("disc"); dc_read()
	elif shop and not talking: main.shot("shop"); shop = false   # бот не торгуется
	elif rolls.size() > 0:
		if rt > 2: main.shot("roll")
		if rt > 2.2: close_roll()
	else:
		if ad() >= 0: shown = 9999; main.shot("ad%d" % ad())
		if still != "" and li < 3: shown = 9999; main.shot(still)
		shown = 9999; next()
var bseen := {}
func close_roll() -> void:
	rolls = []; rcb.call()
func pick_opt(i: int) -> void:
	if i >= ropts.size(): return
	ropts = []; main.snd("blip"); ocb.call(i)
func card(i: int) -> Rect2: return Rect2(24 + (i % 4) * 109, 62 + (i / 4) * 82, 104, 78)
func optr(i: int) -> Rect2: return Rect2(90, 150 + i * 26, 300, 22)
func handle(ev: InputEvent) -> bool:
	var ok: bool = (ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode in [KEY_E, KEY_SPACE, KEY_ENTER]) or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT)
	var mp := get_local_mouse_position()
	if notes_on and not dc_on and ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_ESCAPE: notes_close(); return true
	if main.state == "play" and not paused and ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_ESCAPE:
		if not fading: pause()
		return true
	if title_l.size() > 0:
		if ok: tnext()
		return true
	if ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_F11:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN); return true
	if main.state == "menu" and page == "pick": tvs().input(ev, mp); return true
	if main.state == "menu" or paused: _menu_in(ev, mp); return true
	if main.state == "end":
		if ok and end_t > 1:
			if main.end_kind == 1: end_t = 0.0; main.start_ch2()
			else: get_tree().reload_current_scene()
		return true
	if not active(): return false
	if fading: return true
	if note_t != "":
		if ok: note_t = ""
	elif ropts.size() > 0:
		if ev is InputEventKey and ev.pressed and not ev.echo:
			match ev.physical_keycode:
				KEY_1, KEY_2, KEY_3: pick_opt(ev.physical_keycode - KEY_1)
				KEY_W, KEY_UP: ocur = posmod(ocur - 1, ropts.size()); main.snd("blip", -6)
				KEY_S, KEY_DOWN: ocur = posmod(ocur + 1, ropts.size()); main.snd("blip", -6)
				KEY_SPACE, KEY_ENTER, KEY_E: pick_opt(ocur)
		elif ev is InputEventMouseMotion:
			for i in ropts.size():
				if optr(i).has_point(mp): ocur = i
		elif ev is InputEventMouseButton and ev.pressed:
			for i in ropts.size():
				if optr(i).has_point(mp): pick_opt(i); break
	elif rolls.size() > 0:
		if ok and rt > 1.8: close_roll()
	elif dc_on:
		if ev is InputEventKey and ev.pressed:
			match ev.physical_keycode:
				KEY_A, KEY_LEFT, KEY_Q: dc_turn(-1)
				KEY_D, KEY_RIGHT: dc_turn(1)
				KEY_W, KEY_UP: dc_flip(-1)
				KEY_S, KEY_DOWN: dc_flip(1)
				KEY_SPACE, KEY_ENTER, KEY_E:
					if not ev.echo: dc_read()
				KEY_X:
					if not ev.echo: dc_quit()
		elif ev is InputEventMouseMotion: dc_hov = DC_BTN.has_point(mp)
		elif ev is InputEventMouseButton and ev.pressed:
			match ev.button_index:
				MOUSE_BUTTON_WHEEL_UP: dc_turn(-1)
				MOUSE_BUTTON_WHEEL_DOWN: dc_turn(1)
				MOUSE_BUTTON_RIGHT: dc_quit()
				MOUSE_BUTTON_LEFT:
					if DC_BTN.has_point(mp): dc_read()
					elif DC_L.has_point(mp): dc_turn(-1)
					elif DC_R.has_point(mp): dc_turn(1)
					elif DC_TXT.has_point(mp): dc_flip(1, true)
	elif shop and not talking: _shop_in(ev, mp)
	elif notes_on: _notes_in(ev, mp)
	elif ad() > 0 and ((ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_X) or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT)): ad_skip()
	elif ok: next()
	return true
func scard(i: int) -> Rect2:   # сетка по 5 в ряд, последний ряд - зелья
	var row := i / 5; var col := i % 5; var cnt: int = mini(5, main.SHOP.size() - row * 5); var w := 80 if cnt == 5 else 104   # неполный ряд шире
	return Rect2(240 - cnt * (w + 4) / 2 + 2 + col * (w + 4), 33 + row * 66, w, 63)
func _shop_in(ev: InputEvent, mp: Vector2) -> void:
	var n: int = main.SHOP.size()
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_A, KEY_LEFT: scur = posmod(scur - 1, n); main.snd("blip", -6)
			KEY_D, KEY_RIGHT: scur = posmod(scur + 1, n); main.snd("blip", -6)
			KEY_W, KEY_UP: scur = scur - 5 if scur >= 5 else scur; main.snd("blip", -6)
			KEY_S, KEY_DOWN: scur = mini(scur + 5, n - 1) if scur + 5 < n or scur / 5 < (n - 1) / 5 else scur; main.snd("blip", -6)
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9: scur = mini(ev.physical_keycode - KEY_1, n - 1); main.snd("blip", -6)
			KEY_E, KEY_ENTER, KEY_SPACE: main.shop_try(scur)
			KEY_X: shop = false; main.snd("blip")
	elif ev is InputEventMouseMotion:
		for i in n:
			if scard(i).has_point(mp): scur = i
	elif ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		for i in n:
			if scard(i).has_point(mp):
				if scur == i: main.shop_try(i)
				else: scur = i; main.snd("blip", -6)
	elif ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT: shop = false; main.snd("blip")
func _shop() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.6)); var r := Rect2(22, 6, 436, 260); draw_rect(r.grow(2), INK); panel(r, Color("1a1420f6"), GOLD)
	for k in 26: draw_rect(Rect2(r.position + Vector2(8 + (k * 67) % 410, 6 + (k * 41) % 228), Vector2(3 + k % 3 * 2, 1)), Color("241c2a"))
	txt(Vector2(0, 28), "АУКЦИОН ХИТРОВАНА", GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	draw_rect(Rect2(378, 18, 7, 7), INK); draw_rect(Rect2(379, 19, 5, 5), GOLD); draw_rect(Rect2(380, 20, 2, 2), Color("fff0a8"))
	txt(Vector2(388, 25), "%d монет" % main.coins(), Color("fff0b4"))
	for i in main.SHOP.size():
		var it: Dictionary = main.SHOP[i]; var c := scard(i); var on: bool = i == scur; var sold: bool = main.sold(i)
		panel(c, Color("2c2032f4") if on else Color("16121ef4"), GOLD if on else Color("54452f"))
		if on: draw_rect(c.grow(1), Color("ffe274"), false, 1.0)
		var ip := c.position + Vector2(c.size.x / 2 - 18, -1 - (2 if on and int(tm * 3) % 2 else 0)); draw_rect(Rect2(c.position + Vector2(c.size.x / 2 - 14, 31), Vector2(28, 3)), Color(0, 0, 0, 0.35))
		draw_texture_rect(main.tex("it_" + it.id), Rect2(ip, Vector2(36, 36)), false, Color(0.55, 0.55, 0.6) if sold else Color.WHITE)
		draw_multiline_string(font, c.position + Vector2(3, 41), it.n, HORIZONTAL_ALIGNMENT_CENTER, c.size.x - 6, 8, 2, Color("fff0b4") if on else PAPER)
		var pr: int = main.price(i); var base: int = it.p
		if sold: txt(c.position + Vector2(0, 60), "ПРОДАНО", Color("45e06a"), 8, HORIZONTAL_ALIGNMENT_CENTER, c.size.x)
		elif pr != base:
			txt(c.position + Vector2(10, 60), str(base), Color("958aa6")); draw_line(c.position + Vector2(9, 56), c.position + Vector2(24, 56), Color("c8403a"))
			txt(c.position + Vector2(30, 60), "→ %d" % pr, Color("ff7044"))
		else: txt(c.position + Vector2(0, 60), "%d монет" % pr, GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, c.size.x)
	var cur_it: Dictionary = main.SHOP[scur]
	txt(Vector2(34, 238), cur_it.d, Color("c9bfd8"), 8, HORIZONTAL_ALIGNMENT_LEFT, 412)
	txt(Vector2(34, 250), "Хитрован:", GOLD); txt(Vector2(92, 250), "«" + smsg + "»", PAPER, 8, HORIZONTAL_ALIGNMENT_LEFT, 354)
	txt(Vector2(0, 262), "WASD - выбор · E - торг: к20 + %d (убеждение) против к20 + 5 · X - уйти" % main.haggle_mod(), GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
func items() -> Array:
	if page == "set": return [["ГРОМКОСТЬ: %d" % main.cfg.vol, "vol"], ["ПОЛНЫЙ ЭКРАН: " + ("ДА" if main.cfg.full else "НЕТ"), "full"], ["НАЗАД", "back"]]
	if page == "how": return [["НАЗАД", "back"]]
	if page == "ach": return [[["ГЛАВА 2  >", "ЗАПИСКИ  >", "ГЛАВА 1  >"][ach_pg], "pg"], ["НАЗАД", "back"]]
	if page == "exit": return [["В ГЛАВНОЕ МЕНЮ", "menu"], ["ИЗ ИГРЫ", "exit"], ["НАЗАД", "back"]]
	if paused: return [["ПРОДОЛЖИТЬ", "resume"], ["СОХРАНИТЬ", "save"], ["НАСТРОЙКИ", "set"], ["ДОСТИЖЕНИЯ", "ach"], ["КАК ИГРАТЬ", "how"], ["ВЫХОД", "leave"]]
	return [["НАЧАТЬ ИГРУ", "new"], ["ПРОДОЛЖИТЬ ИГРУ", "cont"], ["НАСТРОЙКИ", "set"], ["ВЫХОД", "exit"]]
func btn(i: int) -> Rect2:
	if not paused: return Rect2(26, 100 + i * 36, 208, 26)
	if page == "how": return Rect2(136, 237, 208, 26)
	if page == "ach": return Rect2(28 + i * 216, 237, 208, 26)
	return Rect2(136, (52 if page == "main" else 86) + i * (33 if page == "main" else 38), 208, 26)
func to_main() -> void:
	mcur = maxi(0, ["", "", "set", "ach", "how", "exit"].find(page)) if paused else 0
	page = "main"; saved_s = ""
func _menu_in(ev: InputEvent, mp: Vector2) -> void:
	var it := items(); var go := -1; var dv := 0
	if ev is InputEventMouseMotion:
		for i in it.size():
			if btn(i).has_point(mp): mcur = i
	elif ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		for i in it.size():
			if btn(i).has_point(mp): mcur = i; go = i
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_W, KEY_UP: mcur = posmod(mcur - 1, it.size()); main.snd("blip", -6)
			KEY_S, KEY_DOWN: mcur = posmod(mcur + 1, it.size()); main.snd("blip", -6)
			KEY_A, KEY_LEFT: dv = -1
			KEY_D, KEY_RIGHT: dv = 1
			KEY_ENTER, KEY_SPACE, KEY_E: go = mcur
			KEY_ESCAPE:
				if page != "main": to_main(); main.snd("blip")
				elif paused: paused = false
	if dv != 0 and it[mcur][1] == "vol": main.cfg.vol = clampi(int(main.cfg.vol) + dv, 0, 10); main.apply_cfg(); main.snd("blip")
	if go < 0: return
	main.snd("blip")
	match it[go][1]:
		"new": page = "pick"; tvs().enter()
		"cont": main.continue_game()
		"set": page = "set"; mcur = 0
		"exit":
			if paused: main.save_manual()
			get_tree().quit()
		"vol": main.cfg.vol = (int(main.cfg.vol) + 1) % 11; main.apply_cfg()
		"full": main.cfg.full = not main.cfg.full; main.apply_cfg()
		"back": to_main()
		"ach", "how": page = it[go][1]; mcur = 0; ach_pg = 0
		"pg": ach_pg = (ach_pg + 1) % 3
		"leave": page = "exit"; mcur = 0
		"save": saved_s = main.save_manual()
		"resume": paused = false
		"menu": main.save_manual(); get_tree().reload_current_scene()
func _buttons() -> void:
	var it := items()
	for i in it.size():
		var r := btn(i); var on: bool = i == mcur; var dis: bool = it[i][1] == "cont" and main.read_save().is_empty()
		draw_rect(r.grow(2), INK); draw_rect(r, Color("5c3a26") if on else Color("30201c"))
		for k in 3: draw_rect(Rect2(r.position + Vector2(2, 6 + k * 7), Vector2(r.size.x - 4, 1)), Color("36201a") if on else Color("1c1314"))
		for k in 12: draw_rect(Rect2(r.position + Vector2(14 + (k * 53 + i * 31) % 176, 3 + (k * 17) % 20), Vector2(4 + k % 4 * 2, 1)), Color("b0703e") if on and k % 3 == 0 else (Color("36201a") if on else Color("241818")))
		for x in [r.position.x, r.end.x - 9]:
			draw_rect(Rect2(x, r.position.y, 9, r.size.y), Color("8d4f22") if on else Color("323347")); draw_rect(Rect2(x + 0.5, r.position.y + 0.5, 8, r.size.y - 1), Color("efc659") if on else Color("70778a"), false, 1.0)
		if on: draw_rect(r.grow(0.5), Color("ffe274"), false, 1.0); draw_colored_polygon(PackedVector2Array([r.position + Vector2(-12, 8), r.position + Vector2(-6, 13), r.position + Vector2(-12, 18)]), Color("ffe274"))
		txt(r.position + Vector2(0, 19), it[i][0], Color("615c70") if dis else (Color("fff0b4") if on else Color("c9bca0")), 16, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
func ad() -> int: return int(lines[li][0].substr(2)) if talking and li < lines.size() and lines[li][0].begins_with("ad") else -1
func ad_skip() -> void:   # бросить чтение: сразу к строке после объявлений
	while li < lines.size() and lines[li][0].begins_with("ad"): li += 1
	shown = 0; main.snd("blip", -4); _special()
func _ad(n: int) -> void:
	draw_texture(main.tex("board_close"), Vector2.ZERO); draw_rect(Rect2(0, 0, 480, 270), Color(0.03, 0.02, 0.05, 0.55))
	var t: Texture2D = main.tex("ad_%d" % n); var s := t.get_size(); var y := 8.0 - maxf(0, 4 - shown) * 3; var p := Vector2(roundf((480 - s.x) / 2), roundf(y))
	draw_texture(t, p + Vector2(4, 5), Color(0, 0, 0, 0.55)); draw_texture(t, p)
	var r := Rect2(20, 196, 440, 68); draw_rect(r.grow(2), INK); draw_rect(r, Color("d8c69a")); draw_rect(r.grow(-3), Color("8d7547"), false, 1.0)
	for k in 30: draw_rect(Rect2(r.position + Vector2((k * 71) % 424 + 4, (k * 47) % 60 + 4), Vector2(5 + k % 4 * 3, 1)), Color("c9b587"))
	draw_string(font, Vector2(36, 217), Story.ADS[n][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("7a1c24"))
	draw_multiline_string(font, Vector2(36, 232), lines[li][1].substr(0, int(shown)), HORIZONTAL_ALIGNMENT_LEFT, 408, 8, -1, Color("2c1818"))
	draw_string(font, Vector2(36, 258), "%d / %d" % [n + 1, Story.ADS.size()], HORIZONTAL_ALIGNMENT_RIGHT, 396, 8, Color("8d7547"))
	if shown >= lines[li][1].length() and int(tm * 3) % 2: draw_rect(Rect2(446, 253, 5, 5), Color("7a1c24"))
func txt(p: Vector2, s: String, c := PAPER, sz := 8, al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	draw_string_outline(font, p, s, al, w, sz, 2, INK); draw_string(font, p, s, al, w, sz, c)
func panel(r: Rect2, c := Color("16121ef4"), b := Color("54452f")) -> void:
	draw_rect(r, c); draw_rect(r.grow(-1), b, false, 1.0); draw_rect(r.grow(-3), Color("2c2422"), false, 1.0)
func spr(k: String, p: Vector2, col := Color.WHITE, fr := -1) -> void:
	var f := fr if fr >= 0 else int(tm * 4) % 4
	draw_texture_rect_region(main.tex("b_" + k), Rect2(p, Vector2(112, 112)), Rect2(f * 112, 0, 112, 112), col)
func face(k: String) -> String:
	if k.begins_with("h") and k.length() == 2: return main.heroes[(main.lead + int(k[1])) % main.heroes.size()].key
	return k
func _draw() -> void:
	_scene()
	if pops.size() > 0 and not paused: _pop()
func _scene() -> void:
	var S := Vector2(480, 270)
	if title_l.size() > 0:
		draw_rect(Rect2(Vector2.ZERO, S), Color("06040c")); draw_multiline_string(font, Vector2(40, 120), title_l[ti_].substr(0, int(tshown)), HORIZONTAL_ALIGNMENT_CENTER, 400, 16, -1, PAPER)
		if tshown > title_l[ti_].length() and int(tm * 3) % 2: draw_rect(Rect2(237, 246, 6, 6), Color("615c70"))
		return
	if main.state == "menu": _menu(); return
	if main.state == "end":
		_end(); return
	if main.state == "titles": draw_rect(Rect2(Vector2.ZERO, S), Color("06040c")); return
	if still != "": draw_rect(Rect2(Vector2.ZERO, S), Color(0.02, 0.015, 0.04)); draw_texture(main.tex(still), Vector2(0, -30))
	else: _hud()
	if shop: _shop()
	if notes_on and not dc_on: _notes()
	if dc_on: _decoder()
	if ropts.size() > 0:
		draw_rect(Rect2(Vector2.ZERO, S), Color(0, 0, 0, 0.45)); txt(Vector2(0, 138), otitle, GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
		for i in ropts.size():
			var r := optr(i); var hov: bool = i == ocur; panel(r, Color("2a2036f4") if hov else Color("16121ef4"), GOLD if hov else Color("54452f")); txt(r.position + Vector2(12, 14), ropts[i])
	if talking and not fading: _dialog()
	if note_t != "":
		draw_rect(Rect2(Vector2.ZERO, S), Color(0, 0, 0, 0.6)); var r := Rect2(110, 34, 260, 196); paper(r, note_t.hash())
		draw_multiline_string(font, r.position + Vector2(16, 24), note_t, HORIZONTAL_ALIGNMENT_LEFT, 228, 8, -1, Color("2c1818"))
	if rolls.size() > 0: _rolls()
	if tst_t > 0 and not talking and note_t == "" and rolls.is_empty() and not notes_on and not dc_on:
		var tl := tst.split("\n")   # уведомление может быть в несколько строк
		for i in tl.size(): txt(Vector2(0, 100 - (tl.size() - 1) * 7 + i * 14), tl[i], Color(1, 0.85, 0.29, minf(1, tst_t * 2)), 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if flash > 0: draw_rect(Rect2(Vector2.ZERO, S), Color(1, 0.95, 0.85, flash))
	if paused: _pause()
	if fade > 0: draw_rect(Rect2(Vector2.ZERO, S), Color(0.01, 0.005, 0.03, fade))
func _hud() -> void:
	if main.heroes.is_empty(): return
	_hotbar(main.heroes[main.lead])
	var a = main.heroes[main.lead]
	if not active(): _slots(a); _pockets(a)
	if active(): return
	var p = main.cur_point()
	if p != null and not main.fighting():
		var t := str(p.t); var w := font.get_string_size(t, 0, -1, 8).x + 16; panel(Rect2(240 - w / 2, 204, w, 20)); txt(Vector2(0, 217), t, GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	_objective()
	_notes_badge()
func _objective() -> void:   # задание внизу: слева от него кнопки навыков (до x 76), справа край экрана
	if objective == "": return
	const L := 80.0; const R := 476.0; var cx := (L + R) / 2
	var ls := wrap_lines(objective, R - L - 14)
	var w := 0.0
	for l in ls: w = maxf(w, font.get_string_size(l, 0, -1, 8).x)
	var h := 4.0 + ls.size() * 10; var top := 266.0 - h
	draw_rect(Rect2(roundf(cx - w / 2 - 6), top, roundf(w + 12), h), Color(0.04, 0.03, 0.07, 0.62))
	for i in ls.size(): txt(Vector2(L, top + 10 + i * 10), ls[i], Color("eadfc8"), 8, HORIZONTAL_ALIGNMENT_CENTER, R - L)
func wrap_lines(t: String, maxw: float) -> Array:   # перенос по словам под ширину
	var out := []; var cur := ""
	for wd in t.split(" "):
		var nx := wd if cur == "" else cur + " " + wd
		if cur != "" and font.get_string_size(nx, 0, -1, 8).x > maxw: out.append(cur); cur = wd
		else: cur = nx
	if cur != "": out.append(cur)
	return out
# ---------------- записки культа: значок со счётчиком в углу и окно по R
func _notes_badge() -> void:
	var n: int = main.notes_found()
	if n == 0: return
	var s := "%d / %d" % [main.notes_read(), Story.NOTES.size()]; var w := font.get_string_size(s, 0, -1, 8).x
	var r := Rect2(476 - w - 34, 4, w + 34, 16); var hot := notes_new > 0 and int(tm * 6) % 2 == 0
	draw_rect(r, Color(0.04, 0.03, 0.07, 0.62)); draw_rect(r, GOLD if hot else Color("54452f"), false, 1.0)
	_scroll(r.position + Vector2(5, 3), hot)
	txt(r.position + Vector2(19, 12), s, GOLD if hot else PAPER)
	txt(Vector2(r.position.x - 14, r.position.y + 12), "L", Color("958aa6"))
func _scroll(p: Vector2, hot: bool) -> void:   # свиток 10x10
	var c := Color("ffe9a8") if hot else Color("c9b68a"); var d := Color("8d7547")
	draw_rect(Rect2(p + Vector2(1, 1), Vector2(8, 8)), c); draw_rect(Rect2(p, Vector2(10, 2)), d); draw_rect(Rect2(p + Vector2(0, 8), Vector2(10, 2)), d)
	for k in 3: draw_rect(Rect2(p + Vector2(3, 3 + k * 2), Vector2(4 - k % 2, 1)), Color("7a1c24"))
func notes_open() -> void:
	notes_on = true; notes_new = 0.0; main.snd("door", -10, 1.8)
	for i in Story.NOTES.size():   # сразу на последнюю найденную
		if main.flags.has(Story.NOTES[i][0]) or main.flags.has(Story.NOTES[i][1]): notes_cur = i
func notes_close() -> void: notes_on = false; main.snd("blip", -6)
func note_state(i: int) -> int:   # 0 не найдена, 1 найдена (шифр), 2 прочтена
	var n = Story.NOTES[i]
	if main.flags.has(n[1]): return 2
	return 1 if main.flags.has(n[0]) else 0
func nt_row(i: int) -> Rect2: return Rect2(NT_ROW.position + Vector2(0, i * 31), NT_ROW.size)
func _notes_in(ev: InputEvent, mp: Vector2) -> void:
	var n := Story.NOTES.size()
	if ev is InputEventKey and ev.pressed:
		match ev.physical_keycode:
			KEY_W, KEY_UP: notes_cur = posmod(notes_cur - 1, n); main.snd("blip", -8)
			KEY_S, KEY_DOWN: notes_cur = posmod(notes_cur + 1, n); main.snd("blip", -8)
			KEY_E, KEY_ENTER, KEY_SPACE:
				if not ev.echo: notes_decode()
			KEY_L, KEY_X:
				if not ev.echo: notes_close()
	elif ev is InputEventMouseButton and ev.pressed:
		match ev.button_index:
			MOUSE_BUTTON_WHEEL_UP: notes_cur = posmod(notes_cur - 1, n)
			MOUSE_BUTTON_WHEEL_DOWN: notes_cur = posmod(notes_cur + 1, n)
			MOUSE_BUTTON_RIGHT: notes_close()
			MOUSE_BUTTON_LEFT:
				for i in n:
					if nt_row(i).has_point(mp): notes_cur = i; main.snd("blip", -8)
				if NT_TXT.has_point(mp): notes_decode()
func notes_decode() -> void:
	if note_state(notes_cur) != 1: return
	notes_on = false; main.note_decode(notes_cur)
func note_cipher(i: int) -> String:   # шифровка записки, как её видно без дешифровщика
	match i:
		1: return caesar(Story.GRIM_PLAIN, Story.GRIM_KEY)
		2: return caesar(Story.NOTE3_PLAIN, Story.NOTE3_KEY)
	return ""
func _notes() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.9))
	txt(Vector2(0, 30), "ЗАПИСКИ  %d / %d" % [main.notes_read(), Story.NOTES.size()], GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	for i in Story.NOTES.size():
		var r := nt_row(i); var st := note_state(i); var on := i == notes_cur
		panel(r, Color("2a2036f4") if on else Color("16121ef4"), GOLD if on else Color("54452f"))
		_scroll(r.position + Vector2(6, 10), on and st > 0)
		txt(r.position + Vector2(22, 13), Story.NOTES[i][2] if st > 0 else "? ? ?", (GOLD if on else PAPER) if st > 0 else Color("615c70"))
		txt(r.position + Vector2(22, 24), ["не найдена", "зашифрована", "прочтена"][st], [Color("4a4458"), Color("ff8a6a"), Color("9be07a")][st])
	var r := NT_TXT; var st := note_state(notes_cur)
	if st == 2:
		paper(r, notes_cur * 7919 + 13)
		draw_multiline_string(font, r.position + Vector2(12, 18), Story.NOTES[notes_cur][3], HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 24, 8, -1, Color("2c1818"))
	elif st == 1:
		panel(r, Color("140e18f4")); var y := r.position.y + 12
		for ln in note_cipher(notes_cur).split("\n"):
			var x := r.position.x + 12
			for ch in ln: rune(ch, Vector2(x, y), 1, Color("ff6a4a")); x += 8
			y += 14
		var ok_: bool = main.flags.has("decoder")
		txt(Vector2(r.position.x, r.end.y - 10), "E / ЛКМ: ДЕШИФРОВЩИК" if ok_ else "Без дешифровщика не прочесть", GOLD if ok_ else Color("ff8a6a"), 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
	else:
		panel(r, Color("100c14f4")); txt(Vector2(r.position.x, r.get_center().y), "Эта записка ещё не найдена", Color("615c70"), 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
	txt(Vector2(0, 262), "W / S: выбрать     E: расшифровать     L / X: закрыть", Color("958aa6"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
# ---------------- потрёпанная бумага записки: рваные края с надрывами, оторванный угол, пятна, сгиб, дырочки.
# sd - зерно: у каждой записки свои надрывы, но от кадра к кадру они не дрожат. Надрывы по бокам не глубже полей текста
func paper(r: Rect2, sd: int) -> void:
	var g := RandomNumberGenerator.new(); g.seed = sd
	var cn := [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
	var inw := [Vector2(0, 1), Vector2(-1, 0), Vector2(0, -1), Vector2(1, 0)]
	var corner := g.randi() % 4   # какой угол оторван
	var pts := PackedVector2Array()
	for e in 4:
		var a: Vector2 = cn[e]; var b: Vector2 = cn[(e + 1) % 4]; var L := a.distance_to(b); var n := int(L / 4)
		var tears := []
		for k in (2 if e == 2 else 1 + g.randi() % 2):
			tears.append([g.randf_range(0.15, 0.85) * L, g.randf_range(5, 12), g.randf_range(4, 13 if e == 2 else 8), g.randf_range(-0.4, 0.4)])
		for i in n:
			var t := float(i) / n; var d := g.randf_range(0, 1.8)
			for tr in tears:
				var x: float = t * L - tr[0]; var w: float = tr[1] * (1.0 + tr[3] * signf(x))
				if absf(x) < w: d += tr[2] * (1.0 - absf(x) / w)
			var p: Vector2 = a.lerp(b, t) + inw[e] * d
			var cc: Vector2 = cn[(corner + 1) % 4]; var into := (r.get_center() - cc).sign(); var cut := 26.0 - (absf(p.x - cc.x) + absf(p.y - cc.y))
			if cut > 0: p += into * cut * 0.5   # оторванный угол: срез по диагонали, точки не перехлёстываются
			pts.append(p)
	draw_colored_polygon(pts, Color("c9b68a"))
	for k in 6: draw_circle(r.position + Vector2(g.randf_range(20, r.size.x - 20), g.randf_range(20, r.size.y - 20)), g.randf_range(4, 11), Color(0.55, 0.43, 0.25, 0.06))   # пятна
	for k in 9: draw_rect(Rect2(r.position + Vector2(g.randf_range(6, r.size.x - 18), g.randf_range(6, r.size.y - 8)), Vector2(4 + k % 4 * 3, 2)), Color("b39c6c"))
	var fy := r.position.y + r.size.y * g.randf_range(0.42, 0.58)   # сгиб пополам
	draw_line(Vector2(r.position.x + 3, fy), Vector2(r.end.x - 3, fy), Color(0.45, 0.35, 0.2, 0.35), 1.0); draw_line(Vector2(r.position.x + 3, fy + 1), Vector2(r.end.x - 3, fy + 1), Color(1, 0.95, 0.8, 0.18), 1.0)
	for k in 2:   # дырочки, протёртые на сгибе и у края
		var c := Vector2(r.position.x + g.randf_range(r.size.x * 0.7, r.size.x - 8), fy if k == 0 else r.end.y - g.randf_range(6, 14)); var hp := PackedVector2Array()
		for j in 7: hp.append(c + Vector2.from_angle(j * TAU / 7) * g.randf_range(1.5, 3.2))
		draw_colored_polygon(hp, Color(0.05, 0.03, 0.04, 0.85))
	var ol := pts.duplicate(); ol.append(pts[0])
	draw_polyline(ol, Color(0.42, 0.31, 0.17, 0.55), 2.0); draw_polyline(ol, Color("5a4426"), 1.0)   # потемневший край
# ---------------- хотбар: д20 с уровнем, здоровье, навыки
func hud_seen() -> bool: return main.state == "play" and still == "" and note_t == "" and rolls.is_empty() and ropts.is_empty() and title_l.is_empty() and fade < 0.3 and ad() < 0
func _hot_step(dt: float) -> void:
	if main.heroes.is_empty(): return
	var h = main.heroes[main.lead]
	if hp_who != h: hp_who = h; hp_lag = h.hp
	hp_lag = maxf(h.hp, hp_lag - dt * h.maxhp * 0.45)
	xp_shown = float(main.xp) if xp_shown > main.xp else move_toward(xp_shown, main.xp, dt * maxf(40.0, (main.xp - xp_shown) * 3.0))
	for q in xp_pops.duplicate():
		q.t += dt
		if q.t > 1.4: xp_pops.erase(q)
	var cds := [h.cd, h.cds[0], h.cds[1]]
	for k in 3:
		ready_t[k] = maxf(0, ready_t[k] - dt)
		if was_cd[k] > 0 and cds[k] <= 0 and k > 0: ready_t[k] = 0.35
		was_cd[k] = cds[k]
	if not hud_seen(): return   # бросок ждёт, пока хотбар не на виду
	var lv: int = main.lvl_of(int(xp_shown))   # кубик крутится, когда полоса опыта дошла до конца
	if not die.rolling() and die.value != lv: die.roll_to(lv)
	match die.step(dt):
		"tick": main.snd("dice", -8)
		"stop": main.snd("ok", -2); toast("УРОВЕНЬ %d" % die.value)
func _disc(c: Vector2, r: float, col: Color) -> void:   # круг по целым пикселям
	for y in range(-int(r), int(r) + 1):
		var w := floorf(sqrt(r * r - y * y)); draw_rect(Rect2(c.x - w, c.y + y, w * 2 + 1, 1), col)
func _slant(x: float, y: float, w: float, hgt: int, col: Color) -> void:   # полоса с пологим скосом и сбитым углом
	for k in hgt: draw_rect(Rect2(x, y + k, maxf(0, w - k / 3 - maxi(0, 2 - k)), 1), col)
func _die_num(o: Vector2, x: Dictionary, col: Color) -> void:   # число лежит на грани и поворачивается вместе с ней
	var dots: Array = []; var s: String = x.s; var w: float = s.length() * 3 + (s.length() - 1) * 0.5
	for n in s.length():
		for i in 15:
			if D20.DIGITS[int(s[n])][i] == "1": dots.append(Vector2(n * 3.5 + i % 3 - w / 2, i / 3 - 2.5))
	var c: Vector2 = o + x.p + Vector2(0.5, 0.5)
	if x.front and not die.rolling(): c = (o + x.p).round() + Vector2(0.5, 0.5)   # в покое точно по точкам
	draw_set_transform(c, x.a, Vector2.ONE * x.k)
	if x.front:
		for q in dots: draw_rect(Rect2(q - Vector2.ONE / x.k, Vector2.ONE * (1 + 2 / x.k)), INK)   # контур в одну точку экрана
	for q in dots: draw_rect(Rect2(q, Vector2.ONE), col)
	draw_set_transform(Vector2.ZERO)
func _hotbar(h) -> void:
	var c := Vector2(25, 24); var x := 40.0
	# здоровье
	var y := 12.0; var w := 96.0; var low: bool = h.hp <= h.maxhp * 0.3
	_slant(x - 2, y - 2, w + 5, 15, INK); _slant(x - 1, y - 1, w + 3, 13, Color("8d7547")); _slant(x, y, w, 11, Color("2a0f16"))
	var f := 8.0; var bw := w - f   # заполнение начинается за краем круга
	_slant(x, y, f + roundf(bw * hp_lag / h.maxhp), 11, Color("e8b070"))
	var red := Color("ff4a3a").lerp(Color("ffb0a0"), 0.25 * (sin(tm * 10) + 1)) if low else Color("b32432")
	var fill: float = f + roundf(bw * h.hp / h.maxhp) if h.hp > 0 else 0.0
	_slant(x, y, fill, 11, red.darkened(0.3)); _slant(x, y, fill, 8, red); _slant(x, y + 1, fill - 1, 1, red.lightened(0.3))
	txt(Vector2(x + f, y + 9), "ХП %d/%d" % [ceili(h.hp), int(h.maxhp)], Color("fff0e0"), 8, HORIZONTAL_ALIGNMENT_CENTER, w - f - 6)
	# опыт до следующего уровня
	y = 28.0; w = 72.0; var lv: int = main.lvl_of(int(xp_shown)); var a0: int = main.need(lv); var a1: int = main.need(lv + 1)
	var r: float = 1.0 if lv >= 20 else clampf((xp_shown - a0) / float(a1 - a0), 0, 1)
	_slant(x - 2, y - 2, w + 5, 8, INK); _slant(x - 1, y - 1, w + 3, 6, Color("8d7547")); _slant(x, y, w, 4, Color("1c1410"))
	var xf := 8.0 + roundf((w - 8.0) * r)
	if r > 0: _slant(x, y, xf, 4, Color("c98a26")); _slant(x, y, xf, 3, GOLD); _slant(x, y, xf - 1, 1, Color("fff0b4"))
	for k in range(1, 4): draw_rect(Rect2(x + 8 + roundf((w - 8) * k / 4.0), y, 1, 4), Color(0.05, 0.03, 0.07, 0.5))
	for q in xp_pops:
		var al := clampf(2.0 - q.t * 1.5, 0, 1); var tp := Vector2(x + w + 6, y + 5); var ts := "+%d ОП" % q.n
		draw_string_outline(font, tp, ts, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, 2, Color(INK, al)); draw_string(font, tp, ts, HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 0.9, 0.45, al))
	# круг с кубиком
	var gl: float = die.glow; var rim := Color("c79a3e").lerp(Color("fff6c8"), gl)
	if gl > 0:
		for k in 12:
			var d := Vector2.from_angle(k * TAU / 12 + 0.2) * (24 + (1 - gl) * 12); draw_rect(Rect2((c + d).round(), Vector2(2, 2)), Color(1, 0.89, 0.45, gl))
	_disc(c, 23, INK); _disc(c, 22, rim); _disc(c, 20, Color("6a4a22")); _disc(c, 19, Color("120c1c").lerp(Color("6a4a22"), gl * 0.6))
	var hop := Vector2.ZERO
	if die.rolling(): hop = Vector2(0, -roundf(absf(sin(die.t * 8.4)) * 2 * (1 - die.t / D20.TIME)))
	var o := c + Vector2(0, -1) + hop
	draw_texture(die.tex, o - Vector2.ONE * D20.C)
	for nm in die.nums:
		if not nm.front: _die_num(o, nm, Color("a98ad8").lerp(Color("d6c0f5"), clampf((nm.z - 0.33) / 0.41, 0, 1)))
	for nm in die.nums:
		if nm.front: _die_num(o, nm, Color.WHITE if die.rolling() else GOLD.lerp(Color.WHITE, gl))
	# подпись на нижнем крае
	var pl := Rect2(c.x - 8, c.y + 18, 17, 11)   # поле 17x11, буквы 11x7 ровно по центру, без обводки
	draw_rect(pl.grow(2), INK); draw_rect(pl.grow(1), rim); draw_rect(pl, Color("3c281d"))
	for uy in 7:   # своя "УР": в шрифте У похожа на латинскую Y
		for ux in 11:
			if UR[uy][ux] == "#": draw_rect(Rect2(pl.position + Vector2(3 + ux, 2 + uy), Vector2.ONE), Color("ffe9a8"))
const UR := ["#...#.####.", "#...#.#...#", "#...#.#...#", ".####.####.", "....#.#....", "....#.#....", "###...#...."]
func xp_gain(n: int) -> void:   # опыт подряд складывается в одну подпись
	if xp_pops.size() > 0 and xp_pops[-1].t < 0.7: xp_pops[-1].n += n; xp_pops[-1].t = 0.0
	else: xp_pops.append({"n": n, "t": 0.0})
# ---------------- нижний хотбар: атака и два навыка, иконки с перезарядкой
func _icon(id: String, p: Vector2, col: Color, dim := false) -> void:
	var g: Array = ICO.ICONS[id]; var pal := {"#": col, "+": col.lightened(0.45), "o": Color("7a5a3c"), "*": GOLD}
	if dim: pal = {"#": Color("4a4458"), "+": Color("5e5870"), "o": Color("3a3348"), "*": Color("5e5870")}
	for y in 11:
		for x in 11:
			if g[y][x] != ".": draw_rect(Rect2(p + Vector2(x - 1, y - 1), Vector2(3, 3)), INK)
	for y in 11:
		for x in 11:
			if g[y][x] != ".": draw_rect(Rect2(p + Vector2(x, y), Vector2.ONE), pal[g[y][x]])
func _pie(c: Vector2, half: float, left: float, col: Color) -> void:   # тень перезарядки, уходит по часовой стрелке
	if left <= 0: return
	var pts := PackedVector2Array([c]); var n := maxi(2, int(left * 48))
	for i in n + 1:
		var d := Vector2.from_angle(-PI / 2 + TAU * (1.0 - left) + TAU * left * i / n); pts.append(c + d * half / maxf(absf(d.x), absf(d.y)))
	draw_colored_polygon(pts, col)
func _slots(h) -> void:
	var c: Dictionary = main.C[h.key]
	var data := [[ICO.ATTACK[h.key], "ЛКМ", h.cd / (c.cd * (0.6 if h.rage > 0 else 1.0)), true, 0.0],
		[ICO.SKILL[h.key][0], "ПКМ", h.cds[0] / main.SKCD.get(h.key, [6.0, 18.0])[0], h.mem > 0, h.cds[0]], [ICO.SKILL[h.key][1], "Q", h.cds[1] / main.SKCD.get(h.key, [6.0, 18.0])[1], h.mem > 1, h.cds[1]]]
	for k in 3:
		var d: Array = data[k]; var r := Rect2(6 + k * 26, 251, 17, 17); var has: bool = d[3]; var left: float = clampf(d[2], 0, 1) if has else 0.0
		draw_rect(r.grow(1), INK); draw_rect(r, Color("8d7547") if has else Color("3a3348")); draw_rect(r.grow(-1), Color("1a1222")); draw_rect(r.grow(-2), Color("261a30"))
		_icon(d[0] if has else "lock", r.position + Vector2(3, 3), c.c if k > 0 else Color("d3dee0"), not has)
		_pie(r.get_center(), 7.5, left, Color(0.03, 0.02, 0.06, 0.72))
		if has and d[4] >= 1.0: txt(Vector2(r.position.x, r.position.y + 12), str(ceili(d[4])), Color.WHITE, 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
		if ready_t[k] > 0: draw_rect(r.grow(0.5), Color(1, 0.95, 0.7, ready_t[k] * 2.5), false, 1.0)
		var kw := font.get_string_size(d[1], 0, -1, 8).x + 4; var kr := Rect2(roundf(r.get_center().x - kw / 2), r.position.y - 10, kw, 10)
		draw_rect(kr, INK); draw_rect(kr.grow(-1), Color("3c281d") if has else Color("241e2c")); txt(kr.position + Vector2(0, 8), d[1], Color("ffe9a8") if has else Color("615c70"), 8, HORIZONTAL_ALIGNMENT_CENTER, kw)
# ---------------- карманы Z и C под полосой опыта, рядом - действующие зелья
func _pockets(h) -> void:
	var a: Array = main.pockets(h)
	for k in 2:
		var r := Rect2(51 + k * 22, 37, 17, 17); var id: String = a[k]
		draw_rect(r.grow(1), INK); draw_rect(r, Color("8d7547") if id != "" else Color("4a3c2c")); draw_rect(r.grow(-1), Color("1a1222")); draw_rect(r.grow(-2), Color("261a30"))
		for q in 2: draw_rect(Rect2(r.position + Vector2(2 + q * 12, 2), Vector2(1, 1)), Color("3c2c40"))   # заклёпки
		if id != "":
			var bob := Vector2(0, -1 if int(tm * 2 + k) % 4 == 0 else 0)
			_icon("flask", r.position + Vector2(3, 3) + bob, main.POT_COL[id])
		var kr := Rect2(r.position.x + 5, r.position.y + 18, 8, 9)
		draw_rect(kr, INK); draw_rect(kr.grow(-1), Color("3c281d") if id != "" else Color("241e2c")); txt(kr.position + Vector2(0, 8), "ZC"[k], Color("ffe9a8") if id != "" else Color("615c70"), 8, HORIZONTAL_ALIGNMENT_CENTER, 8)
	var x := 98.0
	for b in [["p_regen", h.regen_t], ["p_mana" if h.key in main.MAGIC else "p_swift", h.swift_t]]:
		if b[1] <= 0: continue
		var fl: bool = b[1] < 5 and int(tm * 6) % 2 == 0
		if not fl: _icon("flask", Vector2(x, 40), main.POT_COL[b[0]])
		txt(Vector2(x + 13, 49), str(ceili(b[1])), Color("fff0e0"), 8); x += 30
func _dialog() -> void:
	if ad() >= 0: _ad(ad()); return
	var l = lines[li]; var k := face(l[0]); var r := Rect2(20, 196, 440, 68); panel(r); var x := 36.0; var w := 408.0
	if k != "nar":
		draw_rect(Rect2(28, 203, 54, 54), INK); draw_texture_rect(main.tex("p_" + k), Rect2(29, 204, 52, 52), false); x = 94; w = 352
		txt(Vector2(x, 214), Story.NAMES[k], GOLD); draw_multiline_string(font, Vector2(x, 228), l[1].substr(0, int(shown)), HORIZONTAL_ALIGNMENT_LEFT, w, 8, -1, PAPER)
	else: draw_multiline_string(font, Vector2(x, 218), l[1].substr(0, int(shown)), HORIZONTAL_ALIGNMENT_LEFT, w, 8, -1, Color("a89cb4"))
	if shown >= l[1].length() and int(tm * 3) % 2: draw_rect(Rect2(446, 253, 5, 5), GOLD)
func _rolls() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.75)); txt(Vector2(0, 46), rtitle, GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480); if rdc >= 0: txt(Vector2(0, 64), ("Нужно %d или больше" % rdc) + (", хотя бы на %d кубах" % rneed if rneed > 0 else ""), PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	for i in rolls.size():
		var q = rolls[i]; var c := Vector2(240 + (i - (rolls.size() - 1) * 0.5) * 108, 132); var done: bool = rt > 1.5; var sh := Vector2.ZERO if done else Vector2(randf_range(-3, 3), randf_range(-3, 3)); var v: int = q.d if done else randi_range(1, 20)
		var col := (Color("45e06a") if q.ok else Color("c8403a")) if done else Color("8657b5"); var pts := PackedVector2Array()
		for n in 7: pts.append(c + sh + Vector2.from_angle(n * TAU / 6 - PI / 2) * 28)
		draw_colored_polygon(pts, Color("1c1428")); draw_polyline(pts, col, 2.0)
		var t := PackedVector2Array(); for n in 4: t.append(c + sh + Vector2.from_angle(n * TAU / 3 - PI / 2) * 17)
		draw_polyline(t, Color(col, 0.6), 1.0)
		for n in 3: draw_line(t[n], pts[n * 2], Color(col, 0.4), 1.0); draw_line(t[n], pts[(n * 2 + 1) % 6], Color(col, 0.4), 1.0); draw_line(t[n], pts[(n * 2 + 5) % 6], Color(col, 0.4), 1.0)
		txt(c + sh + Vector2(-30, 7), str(v), Color.WHITE, 16, HORIZONTAL_ALIGNMENT_CENTER, 60); txt(c + Vector2(-60, 46), q.get("n", Story.NAMES.get(q.k, "")), q.get("c", main.C[q.k].c if main.C.has(q.k) else GOLD), 8, HORIZONTAL_ALIGNMENT_CENTER, 120)
		if done: txt(c + Vector2(-60, 60), q.get("t1", "%d + %d = %d" % [q.d, q.m, q.d + q.m]), PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 120); txt(c + Vector2(-60, 74), q.get("t2", "УСПЕХ" if q.ok else "НЕУДАЧА"), col, 8, HORIZONTAL_ALIGNMENT_CENTER, 120)
	if rt > 1.8 and int(tm * 3) % 2: draw_rect(Rect2(237, 236, 6, 6), GOLD)
func _menu() -> void:
	if page != "pick":
		draw_texture(main.tex("menu_bg"), Vector2.ZERO); _buttons()
		if page == "set": txt(Vector2(26, 94), "НАСТРОЙКИ", GOLD)
		return
	tvs().draw()
func _end() -> void:
	var k: int = main.end_kind
	if k == 1: draw_texture(main.tex("st_road"), Vector2.ZERO, Color(0.5, 0.45, 0.6))
	else:   # 2 - зал Бафомета (тизер главы 3), 3 - ночная стоянка в лесу
		var rm: String = "altar" if k == 2 else "forest"; var f: Dictionary = main.R_[rm]; var q := Vector2(7.6, 7.4) if k == 2 else Vector2(82.0, 54.5)
		var c := Vector2(f.ox + (q.x - q.y) * main.T * 0.70711, f.oy + (q.x + q.y) * main.T * 0.35355)
		draw_texture_rect_region(main.tex(rm), Rect2(0, 0, 480, 270), Rect2(c - Vector2(240, 150), Vector2(480, 270)), Color(0.5, 0.45, 0.6) if k == 2 else Color(0.25, 0.22, 0.4))
	draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, 0.4))
	var t: String = ["КОНЕЦ ПЕРВОЙ ГЛАВЫ", "КОНЕЦ ВТОРОЙ ГЛАВЫ", "СЕКРЕТНАЯ КОНЦОВКА"][k - 1]
	var sub: String = ["Герцог Арион на базе культа Чёрного Рога. Гравано знает дорогу.", "Логово пройдено. За дверью ждёт Бафомет: бой - в главе 3.", "Кристалл нежити нашёл себе нового хозяина."][k - 1]
	txt(Vector2(0, 80), t, GOLD if k != 3 else Color("93d8e4"), 24, HORIZONTAL_ALIGNMENT_CENTER, 480); txt(Vector2(0, 106), sub, PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	var dn: bool = k == 1
	var n: int = main.heroes.size() + (1 if dn else 0); var x0 := 240.0 - n * 30.0
	for i in main.heroes.size(): spr(main.heroes[i].key, Vector2(x0 - 26 + i * 60, 128), Color.WHITE if k != 3 else Color(0.4, 0.45, 0.7))
	if dn: spr("gravano", Vector2(x0 - 26 + main.heroes.size() * 60, 128))
	if k == 1 and end_t > 1.2 and int(tm * 2) % 2: txt(Vector2(0, 258), "Нажмите, чтобы начать главу 2", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, clampf(1 - end_t, 0, 1)))

# ---------------- пауза
# ---------------- дешифровщик: диск шифра Цезаря
const DC_TXT := Rect2(236, 40, 236, 166)     # панель с надписью
const DC_C := Vector2(122, 148)              # центр диска
const DC_L := Rect2(246, 214, 30, 20)        # кнопки: повернуть влево, прочесть, повернуть вправо
const DC_BTN := Rect2(282, 214, 124, 20)
const DC_R := Rect2(412, 214, 30, 20)
func dc_pages() -> int: return ceili(dc_lines().size() / float(DC_ROWS))
func dc_flip(d: int, wrap := false) -> void:
	var n := dc_pages(); if n < 2: return
	var p := posmod(dc_page + d, n) if wrap else clampi(dc_page + d, 0, n - 1)
	if p != dc_page: dc_page = p; main.snd("blip", -6, 1.2)
func dc_lines() -> Array:   # шифровка по строкам, длинные строки переносим по словам
	var out := []
	for ln in caesar(dc_plain, dc_key).split("\n"):
		var cur := ""
		for w in ln.split(" "):
			if cur != "" and (cur + " " + w).length() > 26: out.append(cur); cur = w
			else: cur = w if cur == "" else cur + " " + w
		out.append(cur)
	return out
func _decoder() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.9)); txt(Vector2(0, 24), "ДЕШИФРОВКА", GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	var used := {}
	for ch in caesar(dc_plain, dc_key): used[ch] = true
	# диск: шипастое кольцо культа, как печать на скале
	var C := DC_C; var hot: bool = dc_done > 0
	for q in 8:
		var a := q * TAU / 8 - PI / 2; var d := Vector2(cos(a), sin(a)); var nn := Vector2(-d.y, d.x)
		draw_colored_polygon(PackedVector2Array([C + d * 86 + nn * 7, C + d * 104, C + d * 86 - nn * 7]), Color("5a1a16"))
	draw_circle(C, 89, INK); draw_circle(C, 87, Color("3a1614")); draw_circle(C, 66, INK); draw_circle(C, 64, Color("1c1220")); draw_circle(C, 46, INK); draw_circle(C, 44, Color("120c16"))
	draw_arc(C, 87, 0, TAU, 96, Color("c8403a") if hot else Color("7a2a22"), 1.0); draw_arc(C, 66, 0, TAU, 96, Color("54452f"), 1.0)
	var n := AB.length()
	for i in n:   # внешнее кольцо: руны на месте. Руны из надписи ярче
		var a := -PI / 2 + i * TAU / n; var p := C + Vector2(cos(a), sin(a)) * 76
		var ch := AB[i]; var col := Color("ffd27a") if hot and used.has(ch) else (Color("ff6a4a") if used.has(ch) else Color("6a3a3a"))
		rune(ch, (p - Vector2(5, 5)).round(), 2, col)
	for j in n:   # внутреннее кольцо: буквы, крутится
		var a := -PI / 2 + (j + dc_rot) * TAU / n; var p := C + Vector2(cos(a), sin(a)) * 55
		var on: bool = used.has(AB[posmod(j + dc_sh, n)])
		txt((p + Vector2(-3, 3)).round(), AB[j], (GOLD if hot else PAPER) if on else Color("615c70"))
	draw_colored_polygon(PackedVector2Array([C + Vector2(-5, -108), C + Vector2(5, -108), C + Vector2(0, -98)]), GOLD)   # метка: руна над ней = буква под ней
	txt(C + Vector2(-40, -6), "СДВИГ", Color("958aa6"), 8, HORIZONTAL_ALIGNMENT_CENTER, 80); txt(C + Vector2(-40, 12), str(dc_sh), GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 80)
	# надпись рунами, под каждой руной её буква: фонарь светит только первым буквам
	var r := Rect2(236, 40, 236, 166); panel(r, Color("140e18f4") if dc_err <= 0 else Color("3a1418f4"), Color("c8403a") if dc_err > 0 else Color("54452f"))
	var y := 50.0; var k := 0; var L := dc_lines(); var np := dc_pages()
	for li_ in L.size():
		var ln: String = L[li_]
		if li_ / DC_ROWS != dc_page:   # строки других страниц: только считаем буквы для фонаря
			for ch in ln: k += int(AB.find(ch) >= 0)
			continue
		var x := 246.0
		for ch in ln:
			var isl := AB.find(ch) >= 0
			if isl or ch == "~": rune(ch, Vector2(x, y), 1, Color("ff6a4a") if not hot else Color("ffd27a"))
			elif ch != " ": txt(Vector2(x, y + 5), ch, Color("958aa6"))
			if isl:
				var lit: bool = hot or k < dc_lamp
				var plain := AB[posmod(AB.find(ch) - dc_sh, n)]
				txt(Vector2(x - 1, y + 15), plain if lit else "·", GOLD if hot else (Color("fff0b4") if lit else Color("4a4458")))
				k += 1
			elif ch == "~":
				txt(Vector2(x - 1, y + 15), "~", Color("615c70"))
			x += 8
		y += 24
	if np > 1: txt(Vector2(236, 196), "W / S: СТРАНИЦА %d / %d" % [dc_page + 1, np], Color("b8a888"), 8, HORIZONTAL_ALIGNMENT_CENTER, 236)
	if dc_err > 0: txt(Vector2(236, 200 + (10 if np > 1 else 0)), dc_burn, Color("ff8a6a"), 8, HORIZONTAL_ALIGNMENT_CENTER, 236)
	elif hot: txt(Vector2(236, 200 + (10 if np > 1 else 0)), "РУНЫ ВСПЫХИВАЮТ. ПРОЧТЕНО", GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 236)
	else: txt(Vector2(236, 200 + (10 if np > 1 else 0)), "Фонарь светит на %d буквы" % dc_lamp, Color("958aa6"), 8, HORIZONTAL_ALIGNMENT_CENTER, 236)
	panel(DC_L); txt(DC_L.position + Vector2(0, 14), "<", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, DC_L.size.x)
	panel(DC_R); txt(DC_R.position + Vector2(0, 14), ">", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, DC_R.size.x)
	panel(DC_BTN, Color("2a2036f4") if dc_hov else Color("16121ef4"), GOLD if dc_hov else Color("54452f")); txt(DC_BTN.position + Vector2(0, 14), "ПРОЧЕСТЬ", GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, DC_BTN.size.x)
	if dc_hint != "": draw_multiline_string(font, Vector2(240, 246), dc_hint, HORIZONTAL_ALIGNMENT_CENTER, 228, 8, -1, Color("b8a888"))
	txt(Vector2(0, 264), "A / D или колесо: крутить     E: прочесть     X / ПКМ: убрать", Color("958aa6"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)

# ---------------- пауза
const HOW := [["WASD", "ходить"], ["E", "говорить, читать, открывать"], ["ЛКМ / J", "атака, можно зажать"], ["ПРОБЕЛ", "рывок"], ["ПКМ / K", "первый навык"], ["Q", "второй навык"], ["TAB", "следующий герой"], ["1 - 4", "выбрать героя"], ["L", "записки"],
	["E / ПРОБЕЛ / ЛКМ", "дальше в разговоре"], ["W / S, затем E", "выбрать ответ, или цифрой 1 - 3"], ["X / ПКМ", "бросить чтение объявлений"], ["ПРОБЕЛ, ENTER", "выбор партии: взять героя, начать"], ["ESC", "пауза"], ["F11", "полный экран"]]
func _wood(r: Rect2) -> void:
	draw_rect(r.grow(3), INK); draw_rect(r.grow(2), Color("4a2e1f")); draw_rect(r, Color("231713"))
	for y in range(0, int(r.size.y), 14):
		draw_rect(Rect2(r.position + Vector2(0, y), Vector2(r.size.x, 1)), Color("170e0c"))
		for k in 7: draw_rect(Rect2(r.position + Vector2((k * 97 + y * 13) % int(r.size.x - 30), y + 4 + (k * 5) % 8), Vector2(10 + k % 3 * 7, 1)), Color("2c1d17"))
	draw_rect(r.grow(2), Color("7a4c2c"), false, 1.0)
	for c in [r.position, Vector2(r.end.x - 6, r.position.y), Vector2(r.position.x, r.end.y - 6), r.end - Vector2(6, 6)]: draw_rect(Rect2(c, Vector2(6, 6)), Color("323347")); draw_rect(Rect2(c + Vector2(2, 2), Vector2(2, 2)), Color("9aa0b4"))
func _chain(x: float, y1: float) -> void:
	for y in range(-2, int(y1), 6): draw_rect(Rect2(x, y, 4, 6), Color("70778a"), false, 1.0); draw_rect(Rect2(x + 1, y + 4, 2, 4), Color("323347"))
func _pause() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.01, 0.005, 0.03, 0.72))
	match page:
		"how", "ach":
			_wood(Rect2(24, 36, 432, 194)); txt(Vector2(0, 28), "КАК ИГРАТЬ" if page == "how" else "ДОСТИЖЕНИЯ  %d / %d" % [main.achs.size(), Story.ACHS.size() + Story.ACHS2.size() + Story.ACHS3.size()], GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480)
			if page == "how":
				for i in HOW.size():
					var y := 43.0 + i * 12; var w := font.get_string_size(HOW[i][0], 0, -1, 8).x + 10
					draw_rect(Rect2(186 - w, y, w, 11), INK); draw_rect(Rect2(187 - w, y, w - 2, 9), Color("4b4a60")); draw_rect(Rect2(187 - w, y, w - 2, 1), Color("8a8ca4"))
					txt(Vector2(191 - w, y + 8), HOW[i][0], Color("fff0b4")); txt(Vector2(198, y + 8), HOW[i][1], PAPER)
			else:
				var AL: Array = [Story.ACHS, Story.ACHS2, Story.ACHS3][ach_pg]
				for i in AL.size():
					var a = AL[i]; var on: bool = main.achs.has(a[0]); var r := Rect2(32 + (i % 2) * 211, 42 + (i / 2) * 31, 205, 27)
					draw_rect(r, Color("3c281d") if on else Color("17100f")); draw_rect(r, GOLD if on else Color("3a2c26"), false, 1.0)
					_cup(r.position + Vector2(7, 6), on); txt(r.position + Vector2(28, 11), a[1], Color("ffe274") if on else Color("7a7068")); txt(r.position + Vector2(28, 22), a[2], PAPER if on else Color("5c544e"))
		"main":
			_chain(140, 14); _chain(336, 14); _wood(Rect2(112, 14, 256, 238)); txt(Vector2(0, 42), "ПАУЗА", GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480)
			if saved_s != "": txt(Vector2(0, 265), saved_s, Color("9be07a"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
		_:
			_chain(140, 44); _chain(336, 44); _wood(Rect2(112, 44, 256, 160)); txt(Vector2(0, 74), "НАСТРОЙКИ" if page == "set" else "ВЫХОД", GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480)
			if page == "exit": txt(Vector2(0, 220), "Игра сохранится", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	_buttons()
func _cup(p: Vector2, on: bool) -> void:
	var c := GOLD if on else Color("3a2c26"); var d := Color("a86f22") if on else Color("2a1f1b")
	draw_rect(Rect2(p + Vector2(3, 0), Vector2(8, 7)), c); draw_rect(Rect2(p + Vector2(0, 1), Vector2(14, 4)), c, false, 1.0); draw_rect(Rect2(p + Vector2(8, 1), Vector2(3, 6)), d)
	draw_rect(Rect2(p + Vector2(5, 7), Vector2(4, 1)), c); draw_rect(Rect2(p + Vector2(6, 8), Vector2(2, 4)), d); draw_rect(Rect2(p + Vector2(3, 12), Vector2(8, 3)), c)
func _pop() -> void:
	var a = pops[0]; var y := 6.0 - 46.0 * maxf(maxf(0, 1 - pop_t * 4), maxf(0, (pop_t - 3.1) * 3.4)); var r := Rect2(150, roundf(y), 200, 32)
	draw_rect(r.grow(1), INK); draw_rect(r, Color("3c281d")); draw_rect(r, GOLD, false, 1.0); _cup(r.position + Vector2(9, 8), true)
	txt(r.position + Vector2(32, 13), "ДОСТИЖЕНИЕ", Color("ffe274")); txt(r.position + Vector2(32, 25), a[1], PAPER)
