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
var mbg = null   # живой задник меню (menu_bg.gd)
var die
var hp_lag := 0.0       # светлый след за убывающим здоровьем
var hp_who = null
var trip := {}   # поездка на повозке между локациями: часы идут, пока отряд в пути
var cart_style := "-"   # для проверки вариантов; "-" - взять CART_STYLE
const CART_STYLE := ""   # вид повозки в дороге: "" - подробный, "_a" - плоский, "_b" - силуэт, "_c" - крупный пиксель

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
var map_on := false   # карта леса
var notes_cur := 0
var notes_new := 0.0   # счётчик в углу мигает после новой записки
const NT_ROW := Rect2(22, 44, 156, 30)   # первая строка списка, дальше вниз через 31
const NT_TXT := Rect2(188, 44, 270, 186)
var shop := false   # окно торговли аукциона
var scur := 0
var smsg := ""
var sdet := false   # справа открыта карточка товара scur
var sscroll := 0    # прокрутка списка слева
var shover := -1
const CLS_N := {"fighter": "Воин", "paladin": "Паладин", "barbarian": "Варвар", "rogue": "Плут", "mage": "Маг", "cleric": "Жрец", "ranger": "Следопыт", "necro": "Некромант"}
const FILT := ["fighter", "paladin", "barbarian", "rogue", "mage", "cleric", "ranger", "necro"]   # по одному цвету на класс
const DIM := Color("958aa6")
const INK := Color("0d0912")
const PAPER := Color("ddd3b8")
const GOLD := Color("efc659")

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; die = D20.new()
	font = load("res://assets/pixel.ttf"); font.antialiasing = TextServer.FONT_ANTIALIASING_NONE; font.hinting = TextServer.HINTING_NONE; font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	_menu_ready(); _rune_init()
func active() -> bool: return cat_t >= 0 or not radial.is_empty() or not trip.is_empty() or paused or talking or note_t != "" or ropts.size() > 0 or rolls.size() > 0 or fading or shop or dc_on or notes_on or map_on
func shop_open(i: int, msg: String) -> void:
	shop = true; sdet = false; smsg = msg; sscroll = 0; var l := slist(); scur = l[0] if l.size() > 0 else i; main.snd("blip")
func sparty() -> Array: return main.heroes.map(func(h): return str(h.key))   # в магазине выбираются только герои из отряда
func sfilt() -> String:   # сохранённый герой; по умолчанию - ведущий
	var pt := sparty(); var f := str(main.flags.get("shop_cls", ""))
	if not pt.has(f): f = str(main.heroes[main.lead].key) if main.heroes.size() else "fighter"
	return f
func icol(it: Dictionary) -> Color: return main.C[it.cls].c if it.get("cls", "") != "" else Color("c9a46a")   # цвет героя, которому подходит товар
func slist() -> Array:   # индексы товаров: зелья сверху, потом вещи выбранного героя, ниже - прочие общие товары
	var f := sfilt(); var pz := []; var r := []; var m := []
	for i in main.SHOP.size():
		var c: String = main.SHOP[i].get("cls", "")
		if main.SHOP[i].get("use", false): pz.append(i)
		elif c == f: r.append(i)
		elif c == "": m.append(i)
	return pz + r + m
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
func fade_out(c: Callable) -> void: fading = true; fadecb = c
func titles(l: Array, c: Callable) -> void: title_l = l; ti_ = 0; tshown = 0; tcb = c; fade = 0.0
func tnext() -> void:
	if tshown < title_l[ti_].length(): tshown = 999; return
	main.snd("blip", -6); ti_ += 1; tshown = 0
	if ti_ >= title_l.size(): title_l = []; tcb.call()
func toast(s: String, t := 2.2) -> void: tst = s; tst_t = t
var blind_t := 0.0   # ослепление вспышкой (Благословение-фонарь)
func blind(t: float) -> void: blind_t = t
# ---------------- дорога: отдельный экран, пока повозка едет; игровые часы прокручиваются на h часов
func travel(h: float, title: String, c: Callable) -> void:
	if not main.dn.ENABLED: h = 0.0   # время суток стоит - и в дороге тоже
	trip = {"t": 0.0, "h0": main.dn.hour, "h": h, "title": title, "cb": c, "dur": 3.0 + maxf(h, 3.0) * 1.0, "fast": false}
	still = ""; main.dn.traveling = true
func _trip_step(dt: float) -> void:
	trip.t += dt * (5.0 if trip.fast else 1.0); trip.x = trip.get("x", 0.0) + dt * (180.0 if trip.fast else 36.0)
	var k := clampf(trip.t / trip.dur, 0, 1); k = k * k * (3.0 - 2.0 * k)   # трогается и останавливается плавно
	main.dn.prev = main.dn.hour; main.dn.hour = fposmod(trip.h0 + trip.h * k, 24.0)
	if trip.t >= trip.dur and not fading:
		var c: Callable = trip.cb; trip.done = true
		c.call()
func _process(dt: float) -> void:
	tm += dt
	if main.state == "menu" and page == "pick": tvs().step(dt)
	var mv: bool = main.state == "menu" and page != "pick"
	if mv and mbg == null: mbg = load("res://scripts/menu_bg.gd").new(); add_child(mbg)
	if mbg != null: mbg.visible = mv; mbg.set_process(mv)
	if pops.size() > 0 and not paused:
		pop_t += dt
		if pop_t > 3.4: pops.pop_front(); pop_t = 0.0
	_menu_step(dt)
	if paused: queue_redraw(); return
	if not trip.is_empty():
		if not trip.has("done"): _trip_step(dt)
		elif not fading: trip = {}; main.dn.traveling = false   # приехали: экран дороги ушёл в затемнение, дальше новая локация
	_hot_step(dt)
	if talking:
		var b := int(shown / 3); shown += dt * 48
		if int(shown / 3) != b and shown < lines[li][1].length(): main.snd("blip", -16, 1.3)
	if rolls.size() > 0:
		var b := int(rt * 14); rt += dt
		if rt < 1.5 and int(rt * 14) != b: main.snd("dice", -4)
		if rt >= 1.5 and rt - dt < 1.5: main.snd("ok" if rolls.any(func(x): return x.ok) else "fail")
	_radial_step()
	if cat_t >= 0: cat_t += dt
	if not tag.is_empty():
		tag.t -= dt
		if tag.t <= 0: tag = {}
	if fading:
		fade += dt * 2.2
		if fade >= 1: fade = 1; fading = false; fadecb.call()
	else: fade = maxf(0, fade - dt * 1.4)
	tst_t -= dt; flash = maxf(0, flash - dt * 2.2); dc_err = maxf(0, dc_err - dt); notes_new = maxf(0, notes_new - dt)
	if not paused: blind_t = maxf(0, blind_t - dt)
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
	if not trip.is_empty(): trip.fast = true; return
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
	var ok: bool = (ev is InputEventKey and ev.pressed and not ev.echo and (ev.physical_keycode in [KEY_E, KEY_SPACE, KEY_ENTER] or ev.physical_keycode == main.key_of("use"))) or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT)
	var mp := get_local_mouse_position()
	if notes_on and not dc_on and ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_ESCAPE: notes_close(); return true
	if map_on and ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_ESCAPE: map_close(); return true
	if not radial.is_empty():
		if main.state == "play" and not paused: _radial_in(ev); return true
		radial = {}
	if main.state in ["play", "titles"] and not paused and ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_ESCAPE:
		if fading: return true
		if title_l.size() > 0 or active(): esc_skip()   # картина, окна, разговоры   # в разговоре, магазине, записке, броске и в дороге паузы нет: ESC закрывает окно
		elif main.state == "play": pause()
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
			elif main.end_kind == 2: end_t = 0.0; main.start_ch3()
			else: get_tree().reload_current_scene()
		return true
	if not active(): return false
	if fading: return true
	if cat_t >= 0:   # картина: E, пробел, щелчок - закрыть
		if (ok or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT)) and cat_t > 0.5: cat_t = -1.0; main.snd("blip", -6)
		return true
	if not trip.is_empty():
		if ok: trip.fast = true   # поторопить лошадей
		return true
	if note_t != "":
		if ok: note_t = ""
	elif ropts.size() > 0:
		if ev is InputEventKey and ev.pressed and not ev.echo:
			match ev.physical_keycode:
				KEY_1, KEY_2, KEY_3, KEY_4: pick_opt(ev.physical_keycode - KEY_1)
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
	elif map_on: _map_in(ev, mp)
	elif ad() > 0 and ((ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_X) or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT)): ad_skip()
	elif ok: next()
	return true
const SL := Rect2(20, 34, 184, 186)     # список товаров
const ROW := 26
const SW0 := Vector2(96, 226)           # первый портрет героя
const BTN := Rect2(220, 236, 230, 16)   # кнопка «Торговаться» во всю ширину карточки
func srow(k: int) -> Rect2: return Rect2(SL.position.x, SL.position.y + (k - sscroll) * ROW, SL.size.x, ROW - 2)
func sswatch(k: int) -> Rect2: return Rect2(SW0 + Vector2(k * 28, 0), Vector2(22, 22))   # портреты героев отряда
func fit(s: String, w: float, sz := 8) -> String:   # обрезает строку под ширину с многоточием
	if font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x <= w: return s
	while s.length() > 1 and font.get_string_size(s + "...", HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x > w: s = s.substr(0, s.length() - 1)
	return s.strip_edges() + "..."
func _sel(i: int) -> void:
	scur = i; sdet = true; var l := slist(); var k := l.find(i); var vis := int(SL.size.y / ROW)
	if k < sscroll: sscroll = k
	elif k >= sscroll + vis: sscroll = k - vis + 1
	main.snd("blip", -6)
func _set_filt(f: String) -> void:   # цвет героя запоминается в сохранении
	main.flags.shop_cls = f; sscroll = 0; sdet = false; var l := slist()
	if l.size() > 0: scur = l[0]
	main.save_game(); main.snd("blip", -4)
func _shop_close() -> void:   # ESC/ПКМ/X: сначала закрывается карточка, потом окно
	if sdet: sdet = false
	else: shop = false
	main.snd("blip")
func _shop_in(ev: InputEvent, mp: Vector2) -> void:
	var l := slist(); var k := l.find(scur); var pt := sparty(); var fi := pt.find(sfilt())
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_W, KEY_UP:
				if l.size() > 0: _sel(l[maxi(0, k - 1)])
			KEY_S, KEY_DOWN:
				if l.size() > 0: _sel(l[mini(l.size() - 1, k + 1)])
			KEY_A, KEY_LEFT: _set_filt(pt[posmod(fi - 1, pt.size())])
			KEY_D, KEY_RIGHT: _set_filt(pt[posmod(fi + 1, pt.size())])
			KEY_E, KEY_ENTER, KEY_SPACE:
				if sdet: main.shop_try(scur)
				elif l.size() > 0: _sel(l[maxi(0, k)])
			KEY_ESCAPE: shop_close()
	elif ev is InputEventMouseMotion:
		shover = -1
		for j in l.size():
			if srow(j).has_point(mp) and SL.has_point(mp): shover = l[j]
	elif ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP: sscroll = maxi(0, sscroll - 1)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN: sscroll = clampi(sscroll + 1, 0, maxi(0, l.size() - int(SL.size.y / ROW)))
		elif ev.button_index == MOUSE_BUTTON_RIGHT: _shop_close()
		elif ev.button_index == MOUSE_BUTTON_LEFT:
			for j in l.size():
				if SL.has_point(mp) and srow(j).has_point(mp): _sel(l[j]); return
			for j in pt.size():
				if sswatch(j).grow(1).has_point(mp): _set_filt(pt[j]); return
			if sdet and BTN.has_point(mp): main.shop_try(scur)
func _frame(r: Rect2, c: Color, w := 1) -> void:
	for q in w: draw_rect(r.grow(q), c, false, 1.0)
func _shop() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.6)); var r := Rect2(12, 6, 456, 258); draw_rect(r.grow(2), INK); panel(r, Color("1a1420f6"), GOLD)
	txt(Vector2(22, 26), "АУКЦИОН ХИТРОВАНА", GOLD, 16)
	# ---- реплика Хитрована в рамке, как у окна разговора
	var mr := Rect2(234, 9, 224, 25); panel(mr)
	draw_multiline_string_outline(font, mr.position + Vector2(8, 11), "Хитрован: «" + smsg + "»", HORIZONTAL_ALIGNMENT_LEFT, mr.size.x - 14, 8, 2, 2, INK)
	draw_multiline_string(font, mr.position + Vector2(8, 11), "Хитрован: «" + smsg + "»", HORIZONTAL_ALIGNMENT_LEFT, mr.size.x - 14, 8, 2, PAPER)
	# ---- список слева: маленькая иконка в рамке цвета героя, название, коротко о товаре, цена
	var l := slist(); var vis := int(SL.size.y / ROW); panel(SL.grow(2), Color("120e18f0"), Color("3a2f42"))
	for j in range(sscroll, mini(l.size(), sscroll + vis)):
		var i: int = l[j]; var it: Dictionary = main.SHOP[i]; var rr := srow(j); var on := i == scur and sdet; var c := icol(it); var sold: bool = main.sold(i)
		if on: draw_rect(rr, Color("2c2032"))
		elif i == shover: draw_rect(rr, Color("221a28"))
		draw_rect(Rect2(rr.position + Vector2(1, 1), Vector2(24, 22)), Color("0b0810")); _frame(Rect2(rr.position + Vector2(1, 1), Vector2(24, 22)), c)
		draw_texture_rect(main.tex("it_" + it.id), Rect2(rr.position + Vector2(1, 0), Vector2(24, 24)), false, Color(0.5, 0.5, 0.55) if sold else Color.WHITE)
		draw_rect(Rect2(rr.position.x + rr.size.x - 3, rr.position.y + 2, 2, ROW - 6), c)
		txt(rr.position + Vector2(30, 10), fit(it.n, 112), Color("fff0b4") if on else PAPER, 8, HORIZONTAL_ALIGNMENT_LEFT, 112)
		txt(rr.position + Vector2(30, 20), fit(str(it.get("st", "расходник, карманы Z/C" if it.get("use", false) else "без особых свойств")), 148), DIM, 8, HORIZONTAL_ALIGNMENT_LEFT, 148)
		var pr: int = main.price(i)
		if sold: txt(rr.position + Vector2(0, 10), "ваше", Color("45e06a"), 8, HORIZONTAL_ALIGNMENT_RIGHT, rr.size.x - 6)
		else: txt(rr.position + Vector2(0, 10), str(pr), Color("ff7044") if pr != int(it.p) else GOLD, 8, HORIZONTAL_ALIGNMENT_RIGHT, rr.size.x - 6)
	if l.size() > vis:   # полоса прокрутки
		var h := SL.size.y * vis / l.size(); draw_rect(Rect2(SL.end.x + 3, SL.position.y + SL.size.y * sscroll / l.size(), 2, h), Color("6a5a7a"))
	# ---- выбор героя из отряда (снизу слева), сохраняется
	draw_rect(Rect2(22, 234, 7, 7), INK); draw_rect(Rect2(23, 235, 5, 5), GOLD); txt(Vector2(32, 241), "%d монет" % main.coins(), Color("fff0b4"))
	var f := sfilt(); var pt := sparty(); txt(Vector2(SW0.x, 258), CLS_N.get(f, f), main.C[f].c)
	for j in pt.size():
		var q := sswatch(j); var k: String = pt[j]; var on: bool = k == f
		draw_rect(q.grow(1), INK); draw_rect(q, Color("0b0810")); draw_texture_rect(main.tex("p_" + k), q, false, Color.WHITE if on else Color(0.55, 0.52, 0.6))
		_frame(q.grow(1), Color.WHITE if on else main.C[k].c.darkened(0.3))
		if on: _frame(q.grow(2), main.C[k].c)
	# ---- карточка товара справа
	var R := Rect2(212, 36, 246, 222); panel(R, Color("120e18f0"), Color("3a2f42"))
	if not sdet:
		txt(Vector2(R.position.x, 120), "Выберите товар слева", DIM, 8, HORIZONTAL_ALIGNMENT_CENTER, R.size.x)
		txt(Vector2(R.position.x, 136), "WS - товар · AD - герой · ESC - уйти", DIM, 8, HORIZONTAL_ALIGNMENT_CENTER, R.size.x)
	else:
		var it: Dictionary = main.SHOP[scur]; var c := icol(it); var ic := Rect2(R.position + Vector2(8, 8), Vector2(100, 100))
		var big: String = "itb_" + it.id if ResourceLoader.exists("res://assets/itb_%s.png" % it.id) else "it_" + it.id
		draw_rect(ic, Color("0b0810")); _frame(ic, c, 3); draw_texture_rect(main.tex(big), Rect2(ic.position + Vector2(2, 2), Vector2(96, 96)), false)
		var x := ic.end.x + 8; var w := R.end.x - x - 6
		var tsz := 16   # название крупно; если слово не влезает в строку или строк больше двух - мельче
		for wd in it.n.split(" "):
			if font.get_string_size(wd, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > w: tsz = 8
		if font.get_string_size(it.n, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x > w * 1.8: tsz = 8
		draw_multiline_string(font, Vector2(x, R.position.y + (18 if tsz == 16 else 12)), it.n, HORIZONTAL_ALIGNMENT_LEFT, w, tsz, 2 if tsz == 16 else 4, GOLD)
		txt(Vector2(x, R.position.y + 56), ("Для: " + CLS_N[it.cls]) if it.get("cls", "") != "" else ("Зелье" if it.get("use", false) else "Разное"), c)
		var pr: int = main.price(scur)
		if main.sold(scur): txt(Vector2(x, R.position.y + 72), "Куплено", Color("45e06a"))
		elif pr != int(it.p): txt(Vector2(x, R.position.y + 72), "Цена: %d (было %d)" % [pr, it.p], Color("ff7044"))
		else: txt(Vector2(x, R.position.y + 72), "Цена: %d монет" % pr, GOLD)
		txt(Vector2(x, R.position.y + 88), "Торг: к20+%d против к20+5" % main.haggle_mod(), DIM)
		var y := ic.end.y + 14; var stats: Array = it.get("stats", [])
		txt(Vector2(R.position.x + 8, y), "ХАРАКТЕРИСТИКИ", GOLD); y += 11
		if stats.is_empty(): txt(Vector2(R.position.x + 8, y), "Расходник: карманы Z/C" if it.get("use", false) else "Без боевых свойств", DIM); y += 10
		for q in stats:
			txt(Vector2(R.position.x + 8, y), "· " + str(q[0]), PAPER); txt(Vector2(R.position.x + 8, y), str(q[1]), Color("8fdcff"), 8, HORIZONTAL_ALIGNMENT_RIGHT, R.size.x - 16); y += 10
		y += 4; txt(Vector2(R.position.x + 8, y), "ЧТО ДЕЛАЕТ", GOLD); y += 4
		draw_multiline_string(font, Vector2(R.position.x + 8, y + 7), it.d, HORIZONTAL_ALIGNMENT_LEFT, R.size.x - 16, 8, clampi(int((BTN.position.y - y - 6) / 9.0), 1, 3), Color("c9bfd8"))
		if not main.sold(scur):
			var hb := BTN.has_point(get_local_mouse_position()); panel(BTN, Color("3a2a1a") if hb else Color("261c14"), GOLD)
			txt(BTN.position + Vector2(0, 11), "E - ТОРГОВАТЬСЯ", Color("fff0b4"), 8, HORIZONTAL_ALIGNMENT_CENTER, BTN.size.x)
func shop_close() -> void: sdet = false; shop = false; main.snd("blip")
# ---------------- картина с котом вблизи: крупно, в пикселях, со звуком и зелёным «Rizz+»
var cat_t := -1.0
var rizz: AudioStreamPlayer
func show_cat() -> void:
	cat_t = 0.0
	if rizz == null: rizz = _ap("rizz", -3.0)
	rizz.play()
func _cat() -> void:
	var a := clampf(cat_t / 0.35, 0, 1); var e := 1.0 - pow(1.0 - a, 3.0)
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.04, 0.82 * a))
	var sz := roundf(168 * (0.7 + 0.3 * e)); var r := Rect2(roundf(240 - sz / 2), roundf(100 - sz / 2) + 6, sz, sz)
	draw_rect(r.grow(7), Color(INK, a)); draw_rect(r.grow(6), Color(0.77, 0.57, 0.25, a)); draw_rect(r.grow(4), Color(0.47, 0.3, 0.14, a)); draw_rect(r.grow(3), Color(0.86, 0.66, 0.3, a)); draw_rect(r.grow(1), Color(INK, a))
	draw_texture_rect(main.tex("cat_big"), r, false, Color(1, 1, 1, a))
	if a < 1: return
	txt(Vector2(0, 206), "Картина известного среднеазиатского художника", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	_gh_line(216, "Са", "идуллиева А. А. Ставшая культурным феноменом.")
	txt(Vector2(0, 236), "В походе не пригодиться, однако, дома создает уют и греет душу.", Color("c9bfd8"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if cat_t > 1.2 and int(tm * 3) % 2: draw_rect(Rect2(237, 252, 6, 6), GOLD)
func _gh_line(y: float, a: String, b: String) -> void:   # в шрифте нет казахской «ғ»: рисуем «г» с перекладиной
	var wa := font.get_string_size(a, 0, -1, 8).x; var wg := font.get_string_size("г", 0, -1, 8).x; var wb := font.get_string_size(b, 0, -1, 8).x
	var x := roundf(240 - (wa + wg + wb) / 2)
	txt(Vector2(x, y), a, PAPER); txt(Vector2(x + wa, y), "г", PAPER); txt(Vector2(x + wa + wg, y), b, PAPER)
	draw_rect(Rect2(x + wa, y - 3, 4, 1), PAPER)
func _rizz() -> void:   # зелёная надпись всплывает над картиной и тает
	var k := cat_t - 0.3
	if k < 0 or k > 2.2: return
	var al := clampf(1.0 - (k - 1.2) / 1.0, 0, 1) * clampf(k * 5, 0, 1); var p := Vector2(330, roundf(70 - k * 22))
	txt(p, "Rizz+", Color(0.35, 1.0, 0.4, al), 16)
func esc_skip() -> void:   # ESC: пропустить или закрыть то, что сейчас на экране (выбор ответа пропустить нельзя)
	if cat_t >= 0: cat_t = -1.0; return
	if title_l.size() > 0: title_l = []; tcb.call(); return
	if not trip.is_empty(): trip.fast = true; trip.t = maxf(trip.t, trip.dur - 0.4); return
	if note_t != "": note_t = ""; main.snd("blip", -4); return
	if ropts.size() > 0: return
	if rolls.size() > 0:
		if rt < 1.5: rt = 1.5
		elif rt > 1.6: close_roll()
		return
	if talking:
		if ad() >= 0: ad_skip(); return
		while li < lines.size():   # до конца разговора, картинки-вставки по пути меняются так же, как при чтении
			if lines[li][0].begins_with("st_") or lines[li][0] == "": still = lines[li][0]
			li += 1
		talking = false; main.snd("blip", -4)
		if cb.is_valid(): cb.call()
		return
	if shop: shop_close()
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
		draw_rect(Rect2(Vector2.ZERO, S), Color("06040c"))
		var tl: String = title_l[ti_]
		if tl.begins_with("[КАДР]"):   # кадр-затычка: рамка под будущую картинку, подпись снизу
			tl = tl.substr(6); var fr := Rect2(90, 24, 300, 150)
			draw_rect(fr, Color("15101f")); draw_rect(fr, Color("615c70"), false, 1.0); draw_line(fr.position, fr.end, Color("2a2438")); draw_line(Vector2(fr.end.x, fr.position.y), Vector2(fr.position.x, fr.end.y), Color("2a2438"))
			txt(Vector2(0, 103), "КАДР %d" % (ti_ + 1), Color("615c70"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
			draw_multiline_string(font, Vector2(50, 200), tl.substr(0, maxi(0, int(tshown) - 6)), HORIZONTAL_ALIGNMENT_CENTER, 380, 8, -1, PAPER)
		else: draw_multiline_string(font, Vector2(40, 120), tl.substr(0, int(tshown)), HORIZONTAL_ALIGNMENT_CENTER, 400, 16, -1, PAPER)
		if tshown > title_l[ti_].length() and int(tm * 3) % 2: draw_rect(Rect2(237, 246, 6, 6), Color("615c70"))
		return
	if main.state == "menu": _menu(); return
	if main.state == "end":
		_end(); return
	if main.state == "titles": draw_rect(Rect2(Vector2.ZERO, S), Color("06040c")); return
	if not trip.is_empty(): _trip(); return
	if still != "": draw_rect(Rect2(Vector2.ZERO, S), Color(0.02, 0.015, 0.04)); draw_texture(main.tex(still), Vector2(0, -30))
	elif not paused: _hud()   # в паузе слева меню и логотип - полоски героя прячем
	if shop: _shop()
	if notes_on and not dc_on: _notes()
	if map_on: _map()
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
	if not radial.is_empty(): _radial()
	if cat_t >= 0: _cat(); _rizz()
	if not tag.is_empty() and not paused and not talking: _tag()
	if tst_t > 0 and cat_t < 0 and not paused and not talking and note_t == "" and rolls.is_empty() and ropts.is_empty() and not notes_on and not dc_on and not map_on:   # сообщение в рамке, как у окна разговора
		var tl := tst.split("\n"); var a := minf(1, tst_t * 2); var tw := 0.0
		for l in tl: tw = maxf(tw, font.get_string_size(l, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x)
		var ty := 82.0 if radial.is_empty() else 214.0; var tr := Rect2(roundf(240 - tw / 2 - 12), ty, roundf(tw + 24), 12 + tl.size() * 14)
		draw_rect(tr.grow(1), Color(INK, a)); panel(tr, Color(0.086, 0.07, 0.118, 0.96 * a), Color(0.33, 0.27, 0.18, a))
		for i in tl.size(): txt(Vector2(0, ty + 19 + i * 14), tl[i], Color(1, 0.85, 0.29, a), 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if flash > 0: draw_rect(Rect2(Vector2.ZERO, S), Color(1, 0.95, 0.85, flash))
	if blind_t > 0 and not paused: draw_rect(Rect2(Vector2.ZERO, S), Color(1, 1, 0.97, clampf(blind_t / 3.0, 0, 1)))   # ослеплён вспышкой: 2 сек. бело, потом отходит
	if paused: _pause()
	if fade > 0: draw_rect(Rect2(Vector2.ZERO, S), Color(0.01, 0.005, 0.03, fade))
func _hud() -> void:
	if main.heroes.is_empty(): return
	_hotbar(main.heroes[main.lead])
	var a = main.heroes[main.lead]
	if not active(): _slots(a); _pockets(a)
	elif not radial.is_empty(): _slots(a)
	if active(): return
	var p = main.cur_point()
	if p != null and not main.fighting():
		var t := str(p.t); var w := font.get_string_size(t, 0, -1, 8).x + 16; panel(Rect2(240 - w / 2, 204, w, 20)); txt(Vector2(0, 217), t, GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	_objective()
	_notes_badge()
	_forest_hints()
	_boss_bar()
	if main.dn.ENABLED: _clock()
func _clock() -> void:   # часы в правом верхнем углу: солнце днём, месяц ночью
	var dn = main.dn; var d: float = dn.dark()
	draw_rect(Rect2(438, 4, 38, 13), Color(0.04, 0.03, 0.07, 0.62))
	var c := Vector2(446, 10.5)
	if d < 0.5: draw_circle(c, 3.2, Color("ffcf4a").lerp(Color("ff8a3a"), d * 2))
	else: draw_circle(c, 3.2, Color("dfe6ff")); draw_circle(c + Vector2(1.6, -1.0), 2.7, Color(0.04, 0.03, 0.07))
	txt(Vector2(452, 14), dn.clock(), Color("eadfc8"), 8)
func _boss_bar() -> void:   # полоса здоровья Бафомета (или мимика в лесу) сверху по центру
	if main.room == "forest":
		for m in main.units:
			if m.key == "mimic" and not m.dead and not m.has_meta("wild") and m.p.distance_to(main.heroes[main.lead].p) < 420:
				var r := Rect2(160, 8, 160, 5); draw_rect(r.grow(1), Color("0d0912")); draw_rect(Rect2(r.position, Vector2(r.size.x * m.hp / m.maxhp, r.size.y)), Color("e0a02a"))
				txt(Vector2(0, 24), "МИМИК" + (", В ЯРОСТИ" if m.has_meta("raged") else ""), Color("ffd27a"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
				return
	var b = main.baph
	if b == null or not is_instance_valid(b) or b.dead or b.team != 1 or not main.fighting(): return
	var r := Rect2(140, 8, 200, 6); draw_rect(r.grow(1), Color("0d0912")); draw_rect(Rect2(r.position, Vector2(r.size.x * b.hp / b.maxhp, r.size.y)), Color("d8281e"))
	txt(Vector2(0, 26), "БАФОМЕТ, ТИРАН", Color("ff9a5a"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
	txt(Vector2(r.position.x - 14, r.position.y + 12), main.kname("notes"), Color("958aa6"))
func _forest_hints() -> void:   # в лесу: маленькие подсказки в правом верхнем углу - карта и записки со своими клавишами
	if main.room != "forest": return
	var y := 22.0 if main.notes_found() > 0 or main.dn.ENABLED else 4.0
	var x := 476.0
	for k in ["notes", "map"]:
		var key: String = main.kname(k); var w: float = font.get_string_size(key, 0, -1, 8).x + 19
		x -= w; var r := Rect2(x, y, w, 14); x -= 3
		draw_rect(r, Color(0.04, 0.03, 0.07, 0.55)); draw_rect(r, Color("54452f"), false, 1.0)
		if k == "map": _map_icon(r.position + Vector2(3, 2))
		else: _scroll(r.position + Vector2(3, 2), false)
		txt(r.position + Vector2(16, 11), key, Color("b9ad96"))
func _map_icon(p: Vector2) -> void:   # сложенная карта 10x10 с тропой и крестиком
	var c := Color("c9b68a"); var d := Color("8d7547")
	draw_rect(Rect2(p + Vector2(0, 1), Vector2(10, 8)), c)
	draw_rect(Rect2(p + Vector2(3, 1), Vector2(1, 8)), d); draw_rect(Rect2(p + Vector2(6, 1), Vector2(1, 8)), d)
	draw_rect(Rect2(p + Vector2(1, 6), Vector2(2, 1)), Color("4f6b3a")); draw_rect(Rect2(p + Vector2(4, 4), Vector2(2, 1)), Color("4f6b3a"))
	draw_rect(Rect2(p + Vector2(7, 3), Vector2(1, 1)), Color("a3242c")); draw_rect(Rect2(p + Vector2(8, 4), Vector2(1, 1)), Color("a3242c"))
	draw_rect(Rect2(p + Vector2(8, 3), Vector2(1, 1)), Color("a3242c")); draw_rect(Rect2(p + Vector2(7, 4), Vector2(1, 1)), Color("a3242c"))
func _scroll(p: Vector2, hot: bool) -> void:   # свиток 10x10
	var c := Color("ffe9a8") if hot else Color("c9b68a"); var d := Color("8d7547")
	draw_rect(Rect2(p + Vector2(1, 1), Vector2(8, 8)), c); draw_rect(Rect2(p, Vector2(10, 2)), d); draw_rect(Rect2(p + Vector2(0, 8), Vector2(10, 2)), d)
	for k in 3: draw_rect(Rect2(p + Vector2(3, 3 + k * 2), Vector2(4 - k % 2, 1)), Color("7a1c24"))
# ---------------- карта леса (клавиша карты, по умолчанию M): схема assets/forest_map.png (исходники/forest_extra.py), приметы, отряд и повозка в город
const MAP_K := 0.058
const MAP_O := Vector2(27, 16)   # левый верхний угол схемы на экране (426 x 248)
const MAP_PL := [["Водопад", Vector2(10.4, 3.4)], ["Высокое дерево", Vector2(29.3, 18.3)], ["Хижина", Vector2(54.0, 4.2)], ["Болото", Vector2(18.0, 58.0)], ["Руины", Vector2(41.0, 41.0)],
	["Поляна расправы", Vector2(13.0, 82.7)], ["Брошенные повозки", Vector2(54.6, 69.2)], ["Овраг со скелетом", Vector2(75.7, 33.7)], ["Стоянка", Vector2(82.0, 54.5)],
	["Церквушка", Vector2(107.0, 17.9)], ["Опушка", Vector2(96.4, 92.2)]]
func map_open() -> void: map_on = true; main.snd("door", -10, 2.2)
func map_close() -> void: map_on = false; main.snd("blip", -6)
func m2s(c: Vector2) -> Vector2:   # клетка леса -> точка на схеме
	var I: Dictionary = main.R_.forest
	return MAP_O + Vector2((float(I.ox) + (c.x - c.y) * main.T * 0.70711) * MAP_K, (float(I.oy) + (c.x + c.y) * main.T * 0.35355) * MAP_K)
func cart_r() -> Rect2: var p := m2s(main.F_TOWN); return Rect2(p - Vector2(11, 12), Vector2(22, 16))
func _map_in(ev: InputEvent, mp: Vector2) -> void:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.physical_keycode == main.key_of("map") or ev.physical_keycode == KEY_X: map_close()
		elif ev.physical_keycode == main.key_of("use") or ev.physical_keycode == KEY_ENTER: map_cart()
	elif ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_RIGHT: map_close()
		elif ev.button_index == MOUSE_BUTTON_LEFT and cart_r().grow(4).has_point(mp): map_cart()
func map_cart() -> void:   # повозка на опушке: обратно в город
	if main.fighting(): toast("Не сейчас: бой"); return
	map_on = false; main.snd("blip"); main.to_town()
func _map() -> void:
	var mp := get_local_mouse_position()
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.9))
	draw_texture(main.tex("forest_map"), MAP_O)
	txt(Vector2(0, 16), "КАРТА ЛЕСА", GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	for p in MAP_PL:
		var n: String = p[0]
		if n == "Хижина" and main.seal_seen(): n = "Хижина и печать"
		var q := m2s(p[1]).round(); var red: bool = n == "Поляна расправы"
		draw_rect(Rect2(q - Vector2(3, 3), Vector2(6, 6)), INK); draw_rect(Rect2(q - Vector2(2, 2), Vector2(4, 4)), Color("c83a2a") if red else Color("ffe9a8"))
		txt(q + Vector2(-70, -6), n, Color("ff8a6a") if red else PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 140)
	# повозка в город: кликнуть - уехать
	var cr := cart_r(); var hot := cr.grow(4).has_point(mp); var o := cr.position
	if hot: draw_rect(cr.grow(3), Color(1, 0.8, 0.3, 0.25))
	draw_rect(Rect2(o + Vector2(2, 3), Vector2(18, 7)), INK); draw_rect(Rect2(o + Vector2(3, 4), Vector2(16, 5)), Color("8a5a32") if not hot else Color("b07a42"))
	draw_rect(Rect2(o + Vector2(4, 0), Vector2(14, 4)), Color("d8c8a0")); draw_rect(Rect2(o + Vector2(4, 0), Vector2(14, 4)), INK, false, 1.0)   # тент
	for x in [6.0, 16.0]: draw_circle(o + Vector2(x, 12), 3.0, INK); draw_circle(o + Vector2(x, 12), 2.0, Color("6a4a2a"))
	txt(Vector2(cr.position.x - 60, cr.end.y + 9), "Повозка в город", GOLD if hot else Color("ffd27a"), 8, HORIZONTAL_ALIGNMENT_CENTER, cr.size.x + 120)
	# отряд: мигающая метка ведущего
	if main.heroes.size() > 0:
		var hp := m2s(main.heroes[main.lead].p / main.T).round()
		draw_circle(hp, 4.5, Color(1, 0.35, 0.2, 0.35 + 0.25 * sin(tm * 6))); draw_circle(hp, 2.5, INK); draw_circle(hp, 1.8, Color("ff5a3a") if int(tm * 3) % 2 == 0 else Color("fff0b4"))
		txt(hp + Vector2(-40, 12), "Вы здесь", Color("ffb08a"), 8, HORIZONTAL_ALIGNMENT_CENTER, 80)
	txt(Vector2(0, 264), "ЛКМ по повозке: уехать в город     %s / X / ПКМ: закрыть" % main.kname("map"), Color("958aa6"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
		if ev.physical_keycode == main.key_of("notes"):
			if not ev.echo: notes_close()
			return
		match ev.physical_keycode:
			KEY_W, KEY_UP: notes_cur = posmod(notes_cur - 1, n); main.snd("blip", -8)
			KEY_S, KEY_DOWN: notes_cur = posmod(notes_cur + 1, n); main.snd("blip", -8)
			KEY_E, KEY_ENTER, KEY_SPACE:
				if not ev.echo: notes_decode()
			KEY_X:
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
	txt(Vector2(0, 262), "W / S: выбрать     E: расшифровать     %s / X: закрыть" % main.kname("notes"), Color("958aa6"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
func hud_seen() -> bool: return main.state == "play" and trip.is_empty() and still == "" and note_t == "" and rolls.is_empty() and ropts.is_empty() and title_l.is_empty() and fade < 0.3 and ad() < 0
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
		[ICO.SKILL[h.key][0], "ПКМ", h.cds[0] / main.SKCD.get(h.key, [6.0, 18.0])[0], h.mem > 0, h.cds[0]], [ICO.SKILL[h.key][1], main.kname("skill2"), h.cds[1] / main.SKCD.get(h.key, [6.0, 18.0])[1], h.mem > 1, h.cds[1]]]
	for k in 3:
		var d: Array = data[k]; var r := Rect2(6 + k * 26, 251, 17, 17); var has: bool = d[3]; var left: float = clampf(d[2], 0, 1) if has else 0.0
		draw_rect(r.grow(1), INK); draw_rect(r, Color("8d7547") if has else Color("3a3348")); draw_rect(r.grow(-1), Color("1a1222")); draw_rect(r.grow(-2), Color("261a30"))
		_icon(d[0] if has else "lock", r.position + Vector2(3, 3), c.c if k > 0 else Color("d3dee0"), not has)
		_pie(r.get_center(), 7.5, left, Color(0.03, 0.02, 0.06, 0.72))
		if has and d[4] >= 1.0: txt(Vector2(r.position.x, r.position.y + 12), str(ceili(d[4])), Color.WHITE, 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
		if ready_t[k] > 0: draw_rect(r.grow(0.5), Color(1, 0.95, 0.7, ready_t[k] * 2.5), false, 1.0)
		var kw := font.get_string_size(d[1], 0, -1, 8).x + 4; var kr := Rect2(roundf(r.get_center().x - kw / 2), r.position.y - 10, kw, 10)
		draw_rect(kr, INK); draw_rect(kr.grow(-1), Color("3c281d") if has else Color("241e2c")); txt(kr.position + Vector2(0, 8), d[1], Color("ffe9a8") if has else Color("615c70"), 8, HORIZONTAL_ALIGNMENT_CENTER, kw)
# ---------------- три кармана (Z X C) под полосой опыта, рядом - действующие зелья
func fl_ico(id: String) -> String: return "flask_sword" if id == "p_dmg" else "flask"
func _pocket_box(r: Rect2, id: String, kl: String, ph := 0, hot := false) -> void:
	draw_rect(r.grow(1), INK); draw_rect(r, Color.WHITE if hot else (Color("8d7547") if id != "" else Color("4a3c2c"))); draw_rect(r.grow(-1), Color("1a1222")); draw_rect(r.grow(-2), Color("261a30"))
	for q in 2: draw_rect(Rect2(r.position + Vector2(2 + q * 12, 2), Vector2(1, 1)), Color("3c2c40"))   # заклёпки
	if id != "":
		var bob := Vector2(0, -1 if int(tm * 2 + ph) % 4 == 0 else 0)
		_icon(fl_ico(id), r.position + Vector2(3, 3) + bob, main.POT_COL[id])
	if kl == "": return
	var kw := maxf(8.0, font.get_string_size(kl, 0, -1, 8).x + 4); var kr := Rect2(roundf(r.get_center().x - kw / 2), r.position.y + 18, kw, 9)
	draw_rect(kr, INK); draw_rect(kr.grow(-1), Color("3c281d") if id != "" else Color("241e2c")); txt(kr.position + Vector2(0, 8), kl, Color("ffe9a8") if id != "" else Color("615c70"), 8, HORIZONTAL_ALIGNMENT_CENTER, kw)
func _pockets(h) -> void:
	var a: Array = main.pockets(h)
	for k in 2: _pocket_box(Rect2(51 + k * 22, 37, 17, 17), a[k], main.pocket_key(k), k)
	var x := 98.0
	for b in [["p_regen", h.regen_t], ["p_mana" if h.key in main.MAGIC else "p_swift", h.swift_t], ["p_dmg", h.dmg_t]]:
		if b[1] <= 0: continue
		var fl: bool = b[1] < 5 and int(tm * 6) % 2 == 0
		if not fl: _icon(fl_ico(b[0]), Vector2(x, 40), main.POT_COL[b[0]])
		txt(Vector2(x + 13, 49), str(ceili(b[1])), Color("fff0e0"), 8); x += 30
# ---------------- плашка с именем героя при переключении: маленькая, обводка цветом героя
var tag := {}
func hero_tag(h) -> void: tag = {"n": Story.NAMES[h.key], "c": main.C[h.key].c, "t": 1.3}
func _tag() -> void:
	var a := minf(1.0, tag.t * 3.0); var w := font.get_string_size(tag.n, 0, -1, 8).x + 14; var r := Rect2(roundf(240 - w / 2), 64, roundf(w), 14)
	draw_rect(r.grow(1), Color(INK, a)); draw_rect(r, Color(0.08, 0.06, 0.11, 0.92 * a)); draw_rect(r, Color(tag.c, a), false, 1.0)
	txt(Vector2(0, 74), tag.n, Color(tag.c.lightened(0.45), a), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
# ---------------- круг героев. "give" (ALT): переложить зелья - перетащить мышью или клавишей Z/C ведущего выбранному;
# "lead" (нажатие колеса мыши): навести на героя и отпустить колесо - он становится ведущим
var radial := {}
func radial_open(mode := "give") -> void:
	if main.heroes.size() < 2: return
	var s := -1
	for i in main.heroes.size():
		if i != main.lead and s < 0: s = i
	radial = {"mode": mode, "sel": s if mode == "give" else main.lead, "drag": {}}; main.snd("blip", -8, 1.3)
const RC := Vector2(240, 136)
func radial_pos(i: int) -> Vector2:   # остальные по кругу вокруг ведущего; ведущий в центре
	var others := range(main.heroes.size()).filter(func(q): return q != main.lead); var k := others.find(i)
	if k < 0: return RC
	return RC + Vector2.from_angle(-PI / 2 + TAU * k / others.size()) * 80
func rbox(i: int, k: int) -> Rect2: var p := radial_pos(i).round(); return Rect2(p.x - 20 + k * 22, p.y + 8, 17, 17)
func rface(i: int) -> Rect2: var p := radial_pos(i).round(); return Rect2(p - Vector2(15, 26), Vector2(30, 30))
func _rhit(mp: Vector2) -> Array:   # [герой, карман] под мышью; карман -1 - портрет
	for i in main.heroes.size():
		for k in 2:
			if rbox(i, k).grow(2).has_point(mp): return [i, k]
		if rface(i).grow(3).has_point(mp): return [i, -1]
	return []
func _rsel(mp: Vector2) -> void:   # кого выбрали: по направлению мыши от центра
	var best: int = main.lead if radial.mode == "lead" else -1; var bd := 1e9
	if mp.distance_to(RC) >= 24:
		for i in main.heroes.size():
			if i == main.lead: continue
			var d := absf((radial_pos(i) - RC).angle_to(mp - RC))
			if d < bd: bd = d; best = i
	elif radial.mode == "give": return
	if best != radial.sel: radial.sel = best; main.snd("blip", -12, 1.4)
func radial_close() -> void:
	if radial.get("mode", "") == "lead" and radial.sel != main.lead and main.can_lead(radial.sel): main.set_lead(radial.sel)
	radial = {}
func _radial_in(ev: InputEvent) -> void:
	var mp := get_local_mouse_position()
	if ev is InputEventKey and not ev.pressed and ev.physical_keycode == main.key_of("radial") and radial.mode == "give": radial = {}; return
	if ev is InputEventMouseButton and not ev.pressed and ev.button_index == MOUSE_BUTTON_MIDDLE and radial.mode == "lead": radial_close(); return
	if ev is InputEventMouseMotion:
		if radial.drag.is_empty(): _rsel(mp)
	elif ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		if radial.mode == "lead":
			if ev.pressed: _rsel(mp); radial_close()
			return
		if ev.pressed:   # взять зелье из кармана
			var h := _rhit(mp)
			if h.size() == 2 and h[1] >= 0 and main.pockets(main.heroes[h[0]])[h[1]] != "": radial.drag = {"i": h[0], "k": h[1]}; main.snd("blip", -10, 1.6)
		elif not radial.drag.is_empty():   # отпустить: в карман (занятый - обмен) или на портрет (в свободный карман)
			var h := _rhit(mp)
			if h.size() == 2: main.move_item(radial.drag.i, radial.drag.k, h[0], h[1])
			radial.drag = {}
	elif ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT: radial = {}
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.physical_keycode == KEY_ESCAPE: radial = {}; return
		var act: String = main.action_of(ev.physical_keycode)
		if act in ["h1", "h2", "h3", "h4"]:
			var n := int(act[1]) - 1
			if n < main.heroes.size() and (n != main.lead or radial.mode == "lead"): radial.sel = n; main.snd("blip", -12, 1.4)
			if radial.mode == "lead": radial_close()
		elif act in ["pz", "pc"] and radial.mode == "give" and radial.sel >= 0: main.give_pocket(main.POCKET_OF[act], radial.sel)
func _radial_step() -> void:
	if radial.is_empty(): return
	if radial.mode == "give" and not Input.is_physical_key_pressed(main.key_of("radial")): radial = {}   # ALT отпустили, пока окно было не в фокусе
	elif radial.mode == "lead" and not Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE): radial_close()
func _radial() -> void:
	var give: bool = radial.mode == "give"; var mp := get_local_mouse_position(); var dr: Dictionary = radial.drag
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.55))
	for i in 24: var q := RC + Vector2.from_angle(i * TAU / 24 + tm * 0.3) * 106; draw_rect(Rect2(q.round(), Vector2(1, 1)), Color(GOLD, 0.35))
	txt(Vector2(0, 16), "Передать зелье" if give else "Выбор героя", GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	var hov := _rhit(mp) if not dr.is_empty() else []
	for i in main.heroes.size():
		var h = main.heroes[i]; var p := radial_pos(i).round(); var on: bool = i == radial.sel; var me: bool = i == main.lead
		var off: bool = not give and not main.can_lead(i)
		if not me: draw_line(RC, p, Color(GOLD, 0.7) if on else Color(0.5, 0.45, 0.55, 0.35), 1.0)
		var pr := rface(i); var dropf: bool = hov.size() == 2 and hov[0] == i and hov[1] == -1
		draw_rect(pr.grow(2), INK); _frame(pr.grow(1), Color.WHITE if on or dropf else (GOLD if me else main.C[h.key].c.darkened(0.2)))
		draw_rect(pr, Color("0b0810")); draw_texture_rect(main.tex("p_" + h.key), pr, false, Color(0.35, 0.33, 0.4) if off else (Color.WHITE if on or me else Color(0.6, 0.58, 0.66)))
		txt(Vector2(p.x - 60, p.y - 30), Story.NAMES[h.key] + (" (вы)" if me else ""), GOLD if me else (Color.WHITE if on else PAPER), 8, HORIZONTAL_ALIGNMENT_CENTER, 120)
		txt(Vector2(p.x - 25, p.y - 2), str(i + 1), DIM, 8)
		if not give: continue
		var a: Array = main.pockets(h)
		for k in 2:
			var lift: bool = not dr.is_empty() and dr.i == i and dr.k == k
			_pocket_box(rbox(i, k), "" if lift else a[k], main.pocket_key(k) if me else "", k, hov.size() == 2 and hov[0] == i and hov[1] == k)
	if not dr.is_empty():   # зелье на курсоре
		var id: String = main.pockets(main.heroes[dr.i])[dr.k]
		if id != "": _icon(fl_ico(id), (mp - Vector2(5, 5)).round(), main.POT_COL[id])
	var hint := "Тащите зелье мышью · %s/%s - отдать выбранному · отпустите %s" % [main.kname("pz"), main.kname("pc"), main.kname("radial")] if give else "Наведите на героя и отпустите колесо мыши · цифра - сразу"
	txt(Vector2(0, 262), hint, Color(PAPER, 0.8), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
func _end() -> void:
	var k: int = main.end_kind
	if k == 1: draw_texture(main.tex("st_road"), Vector2.ZERO, Color(0.5, 0.45, 0.6))
	else:   # 2 - зал Бафомета (тизер главы 3), 3 - ночная стоянка в лесу, 4 - глава 3: Бафомет на троне, 5 - плохая концовка, 6 - Бафомет повержен
		var rm: String = "forest" if k == 3 else ("dungeon" if k == 6 else "altar"); var f: Dictionary = main.R_[rm]; var q := Vector2(82.0, 54.5) if k == 3 else (Vector2(6.0, 4.0) if k == 6 else (Vector2(3.6, 7.0) if k in [4, 5] else Vector2(7.6, 7.4)))
		var c := Vector2(f.ox + (q.x - q.y) * main.T * 0.70711, f.oy + (q.x + q.y) * main.T * 0.35355)
		draw_texture_rect_region(main.tex(rm), Rect2(0, 0, 480, 270), Rect2(c - Vector2(240, 150), Vector2(480, 270)), Color(0.25, 0.22, 0.4) if k == 3 else (Color(0.6, 0.2, 0.12) if k == 5 else Color(0.5, 0.45, 0.6)))
	draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, 0.4))
	var t: String = ["КОНЕЦ ПЕРВОЙ ГЛАВЫ", "КОНЕЦ ВТОРОЙ ГЛАВЫ", "СЕКРЕТНАЯ КОНЦОВКА", "ПРОДОЛЖЕНИЕ СЛЕДУЕТ", "ПЛОХАЯ КОНЦОВКА", "ФИНАЛ"][k - 1]
	var sub: String = ["Герцог Арион на базе культа Чёрного Рога. Гравано знает дорогу.", "Логово пройдено. За дверью ждёт Бафомет.", "Кристалл нежити нашёл себе нового хозяина.", "Глава 3. Тиран ждёт ответа.", "Не самое разумное решение - довериться Дьяволу, не находите?", "Хорошая концовка. Герцог Арион свободен."][k - 1]
	txt(Vector2(0, 80), t, GOLD if k != 3 and k != 5 else (Color("93d8e4") if k == 3 else Color("ff5a3a")), 24, HORIZONTAL_ALIGNMENT_CENTER, 480); txt(Vector2(0, 106), sub, PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	var dn: bool = k == 1 or k == 6
	var n: int = main.heroes.size() + (1 if dn else 0); var x0 := 240.0 - n * 30.0
	for i in main.heroes.size(): spr(main.heroes[i].key, Vector2(x0 - 26 + i * 60, 128), Color.WHITE if k != 3 and k != 5 else (Color(0.4, 0.45, 0.7) if k == 3 else Color(0.7, 0.25, 0.2)))
	if dn: spr("gravano" if k == 1 else "arion", Vector2(x0 - 26 + main.heroes.size() * 60, 128))
	if k <= 2 and end_t > 1.2 and int(tm * 2) % 2: txt(Vector2(0, 258), "Нажмите, чтобы начать главу %d" % (k + 1), PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
func how() -> Array:   # подсказки берут клавиши из настроек
	var k = main.kname
	return [[k.call("up") + k.call("left") + k.call("down") + k.call("right"), "ходить"], [k.call("use"), "говорить, читать, открывать"], ["ЛКМ / " + k.call("attack"), "атака, можно зажать"], [k.call("dash"), "рывок"],
		["ПКМ / " + k.call("skill1"), "первый навык"], [k.call("skill2"), "второй навык"], [k.call("next"), "следующий герой"], [k.call("h1") + " - " + k.call("h4"), "выбрать героя"],
		[k.call("pz") + " / " + k.call("pc"), "выпить зелье из кармана"], [k.call("radial") + " (держать)", "передать зелье, мышью перетащить"], [k.call("notes") + " / " + k.call("map"), "записки / карта леса"], ["КОЛЕСО МЫШИ", "сменить героя; нажать - круг героев"],
		["E / ПРОБЕЛ / ЛКМ", "дальше в разговоре"], ["W / S, затем E", "выбрать ответ, или цифрой 1 - 4"], ["X / ПКМ", "бросить чтение объявлений"], ["ESC", "закрыть окно, пропустить разговор; иначе пауза"], ["F11", "полный экран"]]
func _wood(r: Rect2) -> void:
	draw_rect(r.grow(3), INK); draw_rect(r.grow(2), Color("4a2e1f")); draw_rect(r, Color("231713"))
	for y in range(0, int(r.size.y), 14):
		draw_rect(Rect2(r.position + Vector2(0, y), Vector2(r.size.x, 1)), Color("170e0c"))
		for k in 7: draw_rect(Rect2(r.position + Vector2((k * 97 + y * 13) % int(r.size.x - 30), y + 4 + (k * 5) % 8), Vector2(10 + k % 3 * 7, 1)), Color("2c1d17"))
	draw_rect(r.grow(2), Color("7a4c2c"), false, 1.0)
	for c in [r.position, Vector2(r.end.x - 6, r.position.y), Vector2(r.position.x, r.end.y - 6), r.end - Vector2(6, 6)]: draw_rect(Rect2(c, Vector2(6, 6)), Color("323347")); draw_rect(Rect2(c + Vector2(2, 2), Vector2(2, 2)), Color("9aa0b4"))
func _chain(x: float, y1: float) -> void:
	for y in range(-2, int(y1), 6): draw_rect(Rect2(x, y, 4, 6), Color("70778a"), false, 1.0); draw_rect(Rect2(x + 1, y + 4, 2, 4), Color("323347"))
func _info_page() -> void:   # «Как играть» и «Достижения» в паузе
	_wood(Rect2(24, 36, 432, 194)); txt(Vector2(0, 28), "КАК ИГРАТЬ" if page == "how" else "ДОСТИЖЕНИЯ  %d / %d" % [main.achs.size(), Story.ACHS.size() + Story.ACHS2.size() + Story.ACHS3.size()], GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if page == "how":
		var HOW := how()
		for i in HOW.size():
			var y := 42.0 + i * 11; var w := font.get_string_size(HOW[i][0], 0, -1, 8).x + 10
			draw_rect(Rect2(186 - w, y, w, 11), INK); draw_rect(Rect2(187 - w, y, w - 2, 9), Color("4b4a60")); draw_rect(Rect2(187 - w, y, w - 2, 1), Color("8a8ca4"))
			txt(Vector2(191 - w, y + 8), HOW[i][0], Color("fff0b4")); txt(Vector2(198, y + 8), HOW[i][1], PAPER)
	else:
		var AL: Array = [Story.ACHS, Story.ACHS2, Story.ACHS3][ach_pg]; var st := 27 if AL.size() > 12 else 31
		for i in AL.size():
			var a = AL[i]; var on: bool = main.achs.has(a[0]); var r := Rect2(32 + (i % 2) * 211, 42 + (i / 2) * st, 205, 25)
			draw_rect(r, Color("3c281d") if on else Color("17100f")); draw_rect(r, GOLD if on else Color("3a2c26"), false, 1.0)
			_cup(r.position + Vector2(7, 5), on); txt(r.position + Vector2(28, 11), a[1], Color("ffe274") if on else Color("7a7068")); txt(r.position + Vector2(28, 22), a[2], PAPER if on else Color("5c544e"))
func _cup(p: Vector2, on: bool) -> void:
	var c := GOLD if on else Color("3a2c26"); var d := Color("a86f22") if on else Color("2a1f1b")
	draw_rect(Rect2(p + Vector2(3, 0), Vector2(8, 7)), c); draw_rect(Rect2(p + Vector2(0, 1), Vector2(14, 4)), c, false, 1.0); draw_rect(Rect2(p + Vector2(8, 1), Vector2(3, 6)), d)
	draw_rect(Rect2(p + Vector2(5, 7), Vector2(4, 1)), c); draw_rect(Rect2(p + Vector2(6, 8), Vector2(2, 4)), d); draw_rect(Rect2(p + Vector2(3, 12), Vector2(8, 3)), c)
func _pop() -> void:
	var a = pops[0]; var y := 6.0 - 46.0 * maxf(maxf(0, 1 - pop_t * 4), maxf(0, (pop_t - 3.1) * 3.4)); var r := Rect2(150, roundf(y), 200, 32)
	draw_rect(r.grow(1), INK); draw_rect(r, Color("3c281d")); draw_rect(r, GOLD, false, 1.0); _cup(r.position + Vector2(9, 8), true)
	txt(r.position + Vector2(32, 13), "ДОСТИЖЕНИЕ", Color("ffe274")); txt(r.position + Vector2(32, 25), a[1], PAPER)

# ---------------- экран дороги: небо по времени суток, холмы и лес плывут мимо, повозка с фонарём
const SKY_DAY := [Color(0.32, 0.5, 0.78), Color(0.7, 0.8, 0.9)]
const SKY_DUSK := [Color(0.24, 0.2, 0.42), Color(0.96, 0.55, 0.3)]
const SKY_NIGHT := [Color(0.025, 0.03, 0.09), Color(0.07, 0.09, 0.2)]
func _trip() -> void:
	var dn = main.dn; var h: float = dn.hour; var dk: float = dn.dark(); var tw: float = dn.twilight()
	var x: float = trip.get("x", 0.0)
	var top: Color = SKY_DAY[0].lerp(SKY_NIGHT[0], dk).lerp(SKY_DUSK[0], tw * 0.8)
	var hor: Color = SKY_DAY[1].lerp(SKY_NIGHT[1], dk).lerp(SKY_DUSK[1], tw * 0.85)
	for i in 21: draw_rect(Rect2(0, i * 10, 480, 10), top.lerp(hor, minf(1.0, i / 17.0)))   # до самой земли, чтобы не просвечивала площадь
	if dk > 0.35:   # звёзды
		for i in 46:
			var a := (dk - 0.35) * 1.5 * (0.6 + 0.4 * sin(tm * 2.0 + i * 1.7))
			draw_rect(Rect2((i * 97 + 13) % 480, (i * 53 + 7) % 120, 1, 1), Color(0.9, 0.9, 1.0, clampf(a, 0, 1)))
	var su := fposmod(h - 5.0, 24.0) / 16.0   # солнце: восход в 5, закат в 21
	if su <= 1.0: draw_circle(Vector2(40 + su * 400, 175 - sin(PI * su) * 135), 9, Color(1.0, 0.85 - tw * 0.3, 0.45 - tw * 0.2))
	var mo := fposmod(h - 19.0, 24.0) / 12.0   # луна с 19 до 7
	if mo <= 1.0:
		var mp := Vector2(40 + mo * 400, 175 - sin(PI * mo) * 125)
		draw_circle(mp, 7, Color(0.88, 0.9, 0.98, clampf(dk * 1.4, 0, 1))); draw_circle(mp + Vector2(3, -2), 6, top.lerp(hor, 0.2))
	var lt := 1.0 - dk * 0.78   # насколько освещена земля
	var far := Color(0.36, 0.44, 0.5).lerp(hor, 0.45) * Color(lt, lt, lt); far.a = 1
	var mid := Color(0.16, 0.25, 0.17) * Color(lt, lt, lt); mid.a = 1
	var gr := Color(0.24, 0.27, 0.16) * Color(lt, lt, lt); gr.a = 1
	for c in 240:   # дальние холмы
		var wx := c * 2 + x * 0.15
		draw_rect(Rect2(c * 2, 168 - 14 * sin(wx * 0.011) - 8 * sin(wx * 0.027 + 1.3), 2, 80), far)
	for c in 240:   # лес ближе: ели разной высоты
		var wx := c * 2 + x * 0.5; var t := fposmod(wx, 26.0); var hh := 22.0 + 12.0 * sin(floor(wx / 26.0) * 2.1)
		var y := 200.0 - maxf(0.0, hh - absf(t - 13.0) * hh / 9.0)
		draw_rect(Rect2(c * 2, minf(y, 196.0 - 4 * sin(wx * 0.05)), 2, 80), mid)
	draw_rect(Rect2(0, 206, 480, 64), gr)
	var road := Color(0.45, 0.36, 0.25) * Color(lt, lt, lt); road.a = 1
	draw_rect(Rect2(0, 222, 480, 16), road)
	for i in 14:   # камни и колеи на дороге
		var rx := fposmod(i * 61 - x, 520.0) - 20
		draw_rect(Rect2(rx, 226 + (i * 7) % 9, 6, 1), road.darkened(0.25))
	for i in 9:   # трава у дороги
		var gx := fposmod(i * 83 - x * 1.4, 540.0) - 30
		draw_rect(Rect2(gx, 244 + (i * 5) % 14, 2, 3), gr.lightened(0.15))
	_cart(Vector2(212, 230), x, dk)
	var b := Rect2(150, 8, 180, 34); draw_rect(b, Color(0, 0, 0, 0.45))
	if dn.ENABLED: txt(Vector2(0, 26), dn.clock(), GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	txt(Vector2(0, 32 if not dn.ENABLED else 38), trip.title, PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	var k := clampf(trip.t / trip.dur, 0, 1)
	draw_rect(Rect2(160, 258, 160, 3), Color(0, 0, 0, 0.5)); draw_rect(Rect2(160, 258, 160 * k, 3), GOLD)
	if not trip.fast: txt(Vector2(0, 254), "E - поторопить лошадей", Color(PAPER, 0.5), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if trip.t < 0.6: draw_rect(Rect2(0, 0, 480, 270), Color(0.01, 0.005, 0.03, 1.0 - trip.t / 0.6))
func _cart(p: Vector2, x: float, dk: float) -> void:   # фургон с возницей и лошадью: 8 кадров шага из road_cart.png (исходники/road_cart.py)
	var lt := 1.0 - dk * 0.62; var tint := Color(lt * (1.0 - dk * 0.08), lt * (1.0 - dk * 0.05), lt + dk * 0.08)
	var fr := int(x * 0.16) % 8; var tl := (p - Vector2(62, 54)).round()
	for i in 6:   # пыль из-под колёс плывёт назад (днём заметнее)
		var k := fposmod(x * 0.9 + i * 13.0, 78.0) / 78.0
		var dp := tl + Vector2(14 - k * 46 + (i % 3) * 5, 53 - k * 7 - (i % 2) * 2)
		draw_rect(Rect2(dp.round(), Vector2(2 if i % 2 else 1, 1)), Color(0.78, 0.66, 0.48, (1.0 - k) * 0.45 * (1.0 - dk * 0.7)))
	draw_ellipse_shadow(tl + Vector2(68, 56), 62.0)
	draw_texture_rect_region(main.tex("road_cart" + (cart_style if cart_style != "-" else CART_STYLE)), Rect2(tl, Vector2(136, 60)), Rect2(fr * 136, 0, 136, 60), tint)
	if dk > 0.2:   # фонарь на повозке
		var bob := roundf(sin(fr / 8.0 * TAU * 2.0) * 0.6)
		var l := tl + Vector2(68.5, 18.5 + bob); var e := (dk - 0.2) / 0.8 * (0.9 + 0.1 * sin(tm * 9.0))
		draw_circle(l, 16, Color(1.0, 0.55, 0.2, 0.08 * e)); draw_circle(l, 8, Color(1.0, 0.6, 0.25, 0.18 * e)); draw_rect(Rect2(l - Vector2(1, 1.5), Vector2(3, 3)), Color(1.0, 0.88, 0.5, e))
func draw_ellipse_shadow(c: Vector2, w: float) -> void:   # мягкая тень под повозкой и лошадью
	for i in 3: draw_rect(Rect2(c.x - w + i * 6, c.y - 1 + i * 0, (w - i * 6) * 2, 2), Color(0, 0, 0, 0.12))

# ================================================================ главное меню и пауза: свитки с восковыми печатями
# Картинки: исходники/menu_ui.py (логотип по слоям, свитки, печати, плашка). Меню всегда в колонке слева.
static var booted := false     # плашка «Внимание!» показывается один раз за запуск игры
static var boot_load := -1     # слот (0 - автосохранение), который загрузить после перезапуска сцены (загрузка из паузы)
static func take_boot() -> int:
	var n := boot_load; boot_load = -1; return n
const SPLASH := 6.5            # сколько держится плашка, если её не пропустить
const BX := 6.0                # левая колонка меню: свитки ровно под логотипом
const BW := 156.0              # ширина свитка-кнопки = ширина логотипа (картинка mb_btn шире на 4)
const LOGO_P := Vector2(6, 4)
const SEALS := ["new", "load", "save", "set", "ach", "how", "exit", "back", "resume", "menu", "warn"]
const WHERE := {"square": "Площадь", "auction": "Аукцион", "village": "Сожжённая деревня", "house": "Дом в деревне", "house_open": "Дом в деревне"}
const T_INK := Color("3a2216")
const T_HOT := Color("7a1a10")
var splash_t := -1.0
var logo_t := 0.0
var logo_a := 1.0
var open_t := -1.4             # разворачивание кнопок; меньше нуля - ещё ждут (логотип собирается)
var menu_t := 0.0              # время с появления главного меню
var shown_page := "main"
var mroll := {}                 # сворачивание кнопок перед переходом: {"t", "act"}
var slots_mode := "load"
var slot_data := {}
var slot_tex := {}
var has_save := false
var pause_t := 0.0
var pause_shot: Image
var embers: Array = []
var hov_snd: AudioStreamPlayer
var clk_snd: AudioStreamPlayer
var music   # musicbox.gd: музыка меню, повтор без шва
var music_v := 0.0

func _menu_ready() -> void:
	hov_snd = _ap("ui_hover", -15.0); clk_snd = _ap("ui_click", -6.9)   # наведение тише на 50%, нажатие на 20%
	music = load("res://scripts/musicbox.gd").new(); add_child(music); music.setup("res://assets/menu_music.mp3")
	if not booted and not main.bot and boot_load < 0: splash_t = 0.0
	booted = true; has_save = main.any_save()
func _ap(n: String, db: float, bus := "SFX") -> AudioStreamPlayer:
	var a := AudioStreamPlayer.new(); a.bus = bus; a.stream = load("res://assets/%s.mp3" % n); a.volume_db = db; add_child(a); return a

func _menu_step(dt: float) -> void:
	var inmenu: bool = (main.state == "menu" and page != "pick") or paused
	if splash_t >= 0:
		splash_t += dt
		if splash_t >= SPLASH: splash_t = -1.0; menu_t = 0.0; logo_t = 0.0; open_t = -1.4
	elif main.state == "menu": menu_t += dt
	if page != shown_page: shown_page = page; open_t = 0.0; has_save = main.any_save()
	if splash_t < 0 and inmenu: open_t += dt; logo_t += dt
	logo_a = move_toward(logo_a, 1.0 if page in ["main", "set", "exit", "keys"] else 0.0, dt * 4.0)
	pause_t = minf(1.0, pause_t + dt * 4.0) if paused else 0.0
	if not mroll.is_empty():
		mroll.t += dt
		if mroll.t >= _roll_dur():
			var f: Callable = mroll.act; mroll = {}; f.call()
	var want := 1.0 if main.state == "menu" and splash_t < 0 else 0.0   # музыка только в главном меню
	music_v = move_toward(music_v, want, dt * (0.35 if want > 0 else 0.9))
	music.step(dt, music_v * 0.55)
	if inmenu and logo_a > 0.5 and logo_t > 0.6 and randf() < dt * 7.0:   # угольки поднимаются от эмблемы
		var a := randf() * TAU
		embers.append({"p": LOGO_P + Vector2(79, 24) + Vector2.from_angle(a) * randf_range(14, 22), "v": Vector2(randf_range(-4, 4), randf_range(-14, -6)), "t": randf_range(1.0, 2.2)})
	for e in embers: e.p += e.v * dt; e.v.x += sin(tm * 3.0 + e.t * 5.0) * dt * 6.0; e.t -= dt
	embers = embers.filter(func(e): return e.t > 0)

func pause() -> void:
	paused = true; mcur = 0; page = "main"; shown_page = "main"; saved_s = ""; open_t = 0.0; pause_t = 0.0; logo_t = 0.9; mroll = {}
	pause_shot = get_viewport().get_texture().get_image()   # кадр игры без меню - для значка сохранения
	has_save = main.any_save(); clk_snd.play()

# ---------------- пункты: [надпись, действие, печать]
func items() -> Array:
	if page == "set":
		var rs: Vector2i = main.RES[clampi(int(main.cfg.res), 0, main.RES.size() - 1)]
		return [["Музыка", "mus", "set"], ["Эффекты", "sfx", "set"], ["Окружение", "amb", "set"], ["Полный экран: " + ("да" if main.cfg.full else "нет"), "full", "set"], ["Окно: %d x %d" % [rs.x, rs.y], "res", "set"], ["Клавиши", "keys", "how"], ["Назад", "back", "back"]]
	if page == "keys": return [["Сбросить", "kreset", "set"], ["Назад", "back", "back"]]
	if page == "ach": return [["Назад", "back", "back"], [["Глава 2  >", "Записки  >", "Глава 1  >"][ach_pg], "pg", "ach"]]
	if page in ["how", "slots"]: return [["Назад", "back", "back"]]
	if page == "exit": return [["В главное меню", "menu", "menu"], ["Выйти из игры", "exit", "exit"], ["Назад", "back", "back"]]
	if paused: return [["Вернуться", "resume", "resume"], ["Сохранить", "save", "save"], ["Загрузить", "load", "load"], ["Настройки", "set", "set"], ["Достижения", "ach", "ach"], ["Как играть", "how", "how"], ["Выход", "leave", "exit"]]
	return [["Новая игра", "new", "new"], ["Продолжить", "cont", "load"], ["Настройки", "set", "set"], ["Выход", "exit", "exit"]]
func _off() -> int: return 5 if page == "slots" else (main.KEY_ORDER.size() if page == "keys" else 0)   # на странице слотов первые 5 мест курсора - автосохранение и 4 слота
func btn(i: int) -> Rect2:
	if page == "keys": return Rect2(BX + 2, 216 + i * 26, BW, 22)
	if page in ["how", "ach", "slots"]: return Rect2(BX + 2 + i * (BW + 8), 242, BW, 22)
	var many := items().size() > 5   # в паузе пунктов больше - свитки плотнее
	return Rect2(BX + 2, (112.0 if many else 116.0) + i * (22.0 if many else 26.0), BW, 22)
func slot_r(k: int) -> Rect2: return Rect2(18 + k * 92, 40, 88, 164)   # 0 - автосохранение, 1-4 - слоты
func to_main() -> void:
	if page == "keys": page = "set"; mcur = 3; return   # из клавиш - обратно в настройки
	var back := {"slots": 1 if slots_mode == "save" else 2, "set": 3, "ach": 4, "how": 5, "exit": 6} if paused else {"slots": 1, "set": 2}
	mcur = int(back.get(page, 0)); page = "main"; saved_s = ""
func _roll_dur() -> float: return 0.3 + 0.045 * (items().size() + _off())
func _bp(i: int) -> float:   # 0 - свиток развёрнут, 1 - свёрнут влево (по очереди, сверху вниз)
	var p: float
	if not mroll.is_empty(): p = clampf((mroll.t - i * 0.045) / 0.26, 0, 1)
	else: p = 1.0 - clampf((open_t - i * 0.06) / 0.3, 0, 1)
	return p * p * (3.0 - 2.0 * p)
func _roll_to(f: Callable) -> void:
	if mroll.is_empty(): mroll = {"t": 0.0, "act": f}

# ---------------- ввод
func _menu_in(ev: InputEvent, mp: Vector2) -> void:
	if splash_t >= 0:
		var k: bool = (ev is InputEventKey and ev.pressed and not ev.echo) or (ev is InputEventMouseButton and ev.pressed)
		if k and splash_t > 0.4: splash_t = maxf(splash_t, SPLASH - 0.7)   # пропустить: плашка сразу гаснет
		return
	if main.state == "menu" and menu_t < 0.6: return
	if kwait != "":   # ждём клавишу для действия kwait
		if ev is InputEventKey and ev.pressed and not ev.echo:
			if ev.physical_keycode != KEY_ESCAPE: _bind(kwait, ev.physical_keycode)
			kwait = ""; clk_snd.play()
		return
	var it := items(); var off := _off(); var n := it.size() + off; var go := -1; var dv := 0
	if ev is InputEventMouseMotion or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT):
		var h := _hit(mp)
		if h >= 0: _cur(h)
		if h >= off and h < n and it[h - off][1] in SLIDERS and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and mroll.is_empty():   # ползунок: щёлкнуть или тянуть
			var sr := _slider_r(btn(h - off)); _set_vol(it[h - off][1], roundi(clampf((mp.x - sr.position.x) / sr.size.x, 0, 1) * 10)); return
		if ev is InputEventMouseButton: go = h
	elif ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_W, KEY_UP: _cur(posmod(mcur - 1, n))
			KEY_S, KEY_DOWN: _cur(posmod(mcur + 1, n))
			KEY_A, KEY_LEFT:
				if page == "slots": _cur(posmod(mcur - 1, n))
				elif page == "keys" and mcur < off: _cur(posmod(mcur - KROWS, off))
				else: dv = -1
			KEY_D, KEY_RIGHT:
				if page == "slots": _cur(posmod(mcur + 1, n))
				elif page == "keys" and mcur < off: _cur(posmod(mcur + KROWS, off))
				else: dv = 1
			KEY_ENTER, KEY_SPACE, KEY_E: go = mcur
			KEY_ESCAPE: _esc(); return
	if not mroll.is_empty(): return
	if dv != 0 and mcur >= off and mcur < n and it[mcur - off][1] in SLIDERS: _set_vol(it[mcur - off][1], int(main.cfg[it[mcur - off][1]]) + dv)
	if dv != 0 and mcur >= off and mcur < n and it[mcur - off][1] == "res": main.cfg.res = clampi(int(main.cfg.res) + dv, 0, main.RES.size() - 1); main.apply_cfg(); hov_snd.play()
	if go < 0 or go >= n: return
	if go < off:
		if page == "keys": kwait = main.KEY_ORDER[go]; clk_snd.play()
		else: _slot_pick(go)
		return
	_act(it[go - off][1])
func _hit(mp: Vector2) -> int:
	if page == "slots":
		for k in 5:
			if slot_r(k).has_point(mp): return k
	if page == "keys":
		for k in main.KEY_ORDER.size():
			if krow(k).has_point(mp): return k
	for i in items().size():
		if btn(i).has_point(mp): return i + _off()
	return -1
func _cur(h: int) -> void:
	if h != mcur: mcur = h; hov_snd.play()
func _esc() -> void:
	if not mroll.is_empty(): return
	if page == "keys": clk_snd.play(); to_main(); return
	if page != "main": clk_snd.play(); _roll_to(to_main)
	elif paused: clk_snd.play(); _roll_to(func(): paused = false)
func _act(id: String) -> void:
	if id == "cont" and not has_save: return
	clk_snd.play()
	match id:
		"new": _roll_to(func(): page = "pick"; tvs().enter())
		"cont", "load": _roll_to(func(): slots_mode = "load"; _slots_refresh(); page = "slots"; mcur = 0)
		"save": _roll_to(func(): slots_mode = "save"; _slots_refresh(); page = "slots"; mcur = clampi(main.save_slot, 1, 4))
		"set", "ach", "how": _roll_to(func(): page = id; mcur = 0; ach_pg = 0)
		"pg": ach_pg = (ach_pg + 1) % 3; clk_snd.play()
		"leave": _roll_to(func(): page = "exit"; mcur = 0)
		"exit": _roll_to(func():
			if paused: main.save_manual()
			get_tree().quit())
		"back": _roll_to(to_main)
		"resume": _roll_to(func(): paused = false)
		"menu": _roll_to(func(): main.save_manual(); get_tree().reload_current_scene())
		"mus", "sfx", "amb": _set_vol(id, (int(main.cfg[id]) + 1) % 11)
		"full": main.cfg.full = not main.cfg.full; main.apply_cfg()
		"res": main.cfg.res = (int(main.cfg.res) + 1) % main.RES.size(); main.apply_cfg()
		"keys": _roll_to(func(): page = "keys"; mcur = 0)
		"kreset": main.cfg.keys = {}; main.apply_cfg()
func _slot_pick(k: int) -> void:
	var n := k
	if slots_mode == "save":
		if n == 0: return   # автосохранение пишет только сама игра
		clk_snd.play(); saved_s = main.save_manual(n, pause_shot); _slots_refresh(); return
	if slot_data.get(n, {}).is_empty(): return
	clk_snd.play()
	if paused: _roll_to(func(): boot_load = n; get_tree().reload_current_scene())   # загрузка из игры: сцена начинается заново с этим слотом
	else: _roll_to(func(): main.continue_game(n))
func _slots_refresh() -> void:
	slot_data.clear(); slot_tex.clear()
	for n in range(0, 5):
		slot_data[n] = main.read_save(n)
		if not slot_data[n].is_empty() and FileAccess.file_exists(main.thumb_path(n)):
			var img := Image.load_from_file(ProjectSettings.globalize_path(main.thumb_path(n)))
			if img != null: slot_tex[n] = ImageTexture.create_from_image(img)
	has_save = main.any_save()

# ---------------- рисование
func _menu() -> void:
	if splash_t >= 0: _splash(); return
	if page == "pick": tvs().draw(); return
	for i in 26:   # колонка меню: тень слева, чтобы свитки читались поверх сцены
		var k := 1.0 - i / 26.0; draw_rect(Rect2(i * 8, 0, 8, 270), Color(0.01, 0.005, 0.03, 0.6 * k * k))
	_menu_pages()
	var f := 1.0 - clampf(menu_t / 1.4, 0, 1)   # меню выходит из темноты
	if f > 0: draw_rect(Rect2(0, 0, 480, 270), Color(0.01, 0.005, 0.03, f * f))
func _pause() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.01, 0.005, 0.03, 0.85 * pause_t))   # затемнение паузы 85%
	_menu_pages()
func _menu_pages() -> void:
	if logo_a > 0: _logo(LOGO_P, logo_t, logo_a)
	match page:
		"slots": _slot_cards()
		"how", "ach": _info_page()
		"keys": _keys_page()
	_buttons()
	if saved_s != "" and page != "slots": txt(Vector2(BX + 4, 266), saved_s, Color("9be07a"))
const SLIDERS := ["mus", "sfx", "amb"]   # громкость музыки, эффектов и окружения: 0-10
func _slider_r(r: Rect2) -> Rect2: return Rect2(r.position.x + 74, r.position.y + 8, r.size.x - 90, 6)
func _set_vol(id: String, v: int) -> void:
	v = clampi(v, 0, 10)
	if v == int(main.cfg[id]): return
	main.cfg[id] = v; main.apply_cfg(); hov_snd.play()
func _buttons() -> void:
	var it := items(); var off := _off()
	for i in it.size():
		var dis: bool = it[i][1] == "cont" and not has_save; var sl: bool = it[i][1] in SLIDERS
		_scroll_btn(i + off, btn(i), "" if sl else it[i][0], it[i][2], i + off == mcur and mroll.is_empty(), dis)
		if sl and _bp(i + off) < 0.12:   # ползунок на свитке: подпись слева, полоса с делениями справа
			var r := btn(i); var on: bool = i + off == mcur and mroll.is_empty(); var c: Color = T_HOT if on else T_INK; var sr := _slider_r(r); var v := int(main.cfg[it[i][1]])
			ptxt(r.position + Vector2(18, 14), it[i][0], c, 8)
			draw_rect(sr.grow(1), Color(0.23, 0.13, 0.08)); draw_rect(sr, Color(0.55, 0.42, 0.28))
			draw_rect(Rect2(sr.position, Vector2(roundf(sr.size.x * v / 10.0), sr.size.y)), Color(0.75, 0.2, 0.1) if on else Color(0.55, 0.18, 0.1))
			for k in range(1, 10): draw_rect(Rect2(sr.position.x + roundf(sr.size.x * k / 10.0), sr.position.y, 1, 2), Color(0.23, 0.13, 0.08, 0.6))
			var kx := sr.position.x + roundf(sr.size.x * v / 10.0); draw_rect(Rect2(kx - 2, sr.position.y - 2, 4, sr.size.y + 4), Color(0.2, 0.11, 0.06)); draw_rect(Rect2(kx - 1, sr.position.y - 1, 2, sr.size.y + 2), Color("f0c060") if on else Color("c89a50"))
func ptxt(p: Vector2, s_: String, c: Color, sz := 8, al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void: draw_string(font, p, s_, al, w, sz, c)   # чернилами по пергаменту
func _seal(n: String, p: Vector2, a := 1.0) -> void:
	draw_texture_rect_region(main.tex("mb_seals"), Rect2(p, Vector2(20, 20)), Rect2(SEALS.find(n) * 20, 0, 20, 20), Color(1, 1, 1, a))
func _scroll_btn(i: int, r: Rect2, label: String, seal: String, on: bool, dis: bool) -> void:
	var p := _bp(i); var o := r.position - Vector2(2, 2); var L := 13.0; var vis := roundf((BW - 22.0) * (1.0 - p))
	var t: Texture2D = main.tex("mb_btn_hi" if on and p <= 0.001 else "mb_btn"); var m := Color(1, 1, 1, 0.85 if dis else 1.0)
	draw_texture_rect_region(t, Rect2(o, Vector2(L, 26)), Rect2(0, 0, L, 26), m)   # левый рулон
	if vis > 0: draw_texture_rect_region(t, Rect2(o + Vector2(L, 0), Vector2(vis, 26)), Rect2(L, 0, vis, 26), m)   # полоса пергамента
	draw_texture_rect_region(t, Rect2(o + Vector2(L + vis, 0), Vector2(13, 26)), Rect2(BW - 9.0, 0, 13, 26), m)   # правый рулон катится влево
	_seal(seal, o + Vector2(-2, 3), m.a)
	if p < 0.12:   # надпись видна только на развёрнутом свитке
		var c: Color = Color("9a8466") if dis else (T_HOT if on else T_INK); c.a = 1.0 - p / 0.12
		ptxt(r.position + Vector2(18, 14), label, c, 8, HORIZONTAL_ALIGNMENT_CENTER, BW - 32.0)
	if on and p <= 0.001:   # огонёк справа от выбранного свитка
		var g := 0.6 + 0.4 * sin(tm * 5.0); var q := r.position + Vector2(r.size.x + 7, 11)
		draw_colored_polygon(PackedVector2Array([q + Vector2(0, -3), q + Vector2(3, 0), q + Vector2(0, 3), q + Vector2(-3, 0)]), Color(1.0, 0.55, 0.15, g))
		draw_rect(Rect2(q - Vector2(0.5, 0.5), Vector2(1, 1)), Color(1, 0.9, 0.6, g))
func _logo(p: Vector2, t: float, a: float) -> void:   # логотип собирается: эмблема, линии, надписи, подвеска; потом дышит и бликует
	var E: Texture2D = main.tex("logo_emblem"); var LN: Texture2D = main.tex("logo_lines"); var CU: Texture2D = main.tex("logo_cult")
	var BL: Texture2D = main.tex("logo_black"); var OR: Texture2D = main.tex("logo_orn"); var LW := float(E.get_width()); var LH := float(E.get_height())
	var c := p + Vector2(79, 24); var pulse := 0.5 + 0.5 * sin(tm * 1.7)
	var e1 := smoothstep(0.0, 0.8, t)
	for i in 4: draw_circle(c, 30.0 - i * 6.0, Color(1.0, 0.36, 0.1, (0.02 + 0.018 * pulse) * e1 * a))   # жар за эмблемой
	draw_texture(E, p + Vector2(0, roundf((1.0 - e1) * -6.0)), Color(1, 1, 1, e1 * a))
	var hw := roundf(LW * 0.5 * smoothstep(0.5, 1.1, t))   # линии расходятся от центра
	if hw > 0: draw_texture_rect_region(LN, Rect2(p + Vector2(LW * 0.5 - hw, 0), Vector2(hw * 2, LH)), Rect2(LW * 0.5 - hw, 0, hw * 2, LH), Color(1, 1, 1, a))
	var e3 := smoothstep(0.8, 1.3, t); draw_texture(CU, p + Vector2(0, roundf((1.0 - e3) * 3.0)), Color(1, 1, 1, e3 * a))
	var e4 := smoothstep(1.0, 1.9, t); var w := roundf(LW * e4)   # Black Horn проявляется слева направо
	if w > 0: draw_texture_rect_region(BL, Rect2(p, Vector2(w, LH)), Rect2(0, 0, w, LH), Color(1, 1, 1, a))
	var sx := -99.0
	if e4 > 0 and e4 < 1: sx = w - 5
	elif t > 2.6 and fposmod(t - 2.6, 7.0) < 1.3: sx = fposmod(t - 2.6, 7.0) / 1.3 * (LW + 30) - 15   # блик раз в 7 секунд
	if sx > -10:
		for tx in [BL, CU]:
			var x0 := clampf(sx, 0, LW); var x1 := clampf(sx + 5, 0, LW)
			if x1 > x0: draw_texture_rect_region(tx, Rect2(p + Vector2(x0, 0), Vector2(x1 - x0, LH)), Rect2(x0, 0, x1 - x0, LH), Color(1.8, 1.6, 1.3, 0.8 * a))
	draw_texture(OR, p, Color(1, 1, 1, smoothstep(1.6, 2.0, t) * a * (0.8 + 0.2 * pulse)))
	for e in embers: draw_rect(Rect2(e.p.round(), Vector2(1, 1)), Color(1.0, 0.5 + 0.3 * minf(1.0, e.t), 0.15, minf(1.0, e.t) * a))
func _splash() -> void:   # «Внимание!» перед главным меню
	draw_rect(Rect2(0, 0, 480, 270), Color("06040c"))
	var a := clampf(splash_t / 0.7, 0, 1) * clampf((SPLASH - splash_t) / 0.7, 0, 1)
	var pp := Vector2(73, 66); draw_texture(main.tex("mb_plaque"), pp, Color(1, 1, 1, a))
	_seal("warn", pp + Vector2(157, -9), a)
	ptxt(Vector2(0, pp.y + 34), "Внимание!", Color(0.55, 0.1, 0.06, a), 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	draw_multiline_string(font, Vector2(pp.x + 26, pp.y + 56), "Билд является бета-версией игры и не отображает финального качества продукта.", HORIZONTAL_ALIGNMENT_CENTER, 282, 8, -1, Color(0.22, 0.13, 0.08, a))
	draw_multiline_string(font, Vector2(pp.x + 26, pp.y + 90), "Игра включает контент, сгенерированный ИИ.", HORIZONTAL_ALIGNMENT_CENTER, 282, 8, -1, Color(0.22, 0.13, 0.08, a))
	if splash_t > 1.0: txt(Vector2(0, 250), "любая клавиша - продолжить", Color(PAPER, 0.35 * a), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
func _slot_cards() -> void:   # автосохранение и 4 свитка-слота: место, уровень, снимок из игры, дата и время сохранения
	txt(Vector2(0, 28), "Сохранить в слот" if slots_mode == "save" else "Загрузить игру", GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	for k in 5:
		var r := slot_r(k); var p := _bp(k); var off: bool = k == 0 and slots_mode == "save"; var on: bool = mcur == k and mroll.is_empty() and p <= 0.001 and not off
		var t: Texture2D = main.tex("mb_slot_hi" if on else "mb_slot"); var o := r.position - Vector2(2, 2); var vis := roundf(142.0 * (1.0 - p)); var W := r.size.x + 4
		var m := Color(0.62, 0.58, 0.55) if off else Color.WHITE
		draw_texture_rect_region(t, Rect2(o, Vector2(W, 13)), Rect2(0, 0, W, 13), m)   # верхний рулон
		if vis > 0: draw_texture_rect_region(t, Rect2(o + Vector2(0, 13), Vector2(W, vis)), Rect2(0, 13, W, vis), m)
		draw_texture_rect_region(t, Rect2(o + Vector2(0, 13 + vis), Vector2(W, 13)), Rect2(0, 155, W, 13), m)   # нижний рулон
		if p > 0.3: continue
		var al := 1.0 - p / 0.3; var ink := Color(T_HOT if on else T_INK, al * (0.55 if off else 1.0)); var soft := Color(0.36, 0.24, 0.16, al * (0.55 if off else 1.0))
		var d: Dictionary = slot_data.get(k, {})
		ptxt(Vector2(r.position.x, r.position.y + 26), "Авто" if k == 0 else "Слот %d" % k, ink, 16, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
		if d.is_empty():
			ptxt(Vector2(r.position.x, r.position.y + 90), "пусто", soft, 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x); continue
		var fl: Dictionary = d.get("flags", {}); var h := float(fl.get("hour", 10.0))
		ptxt(Vector2(r.position.x, r.position.y + 40), fit(WHERE.get(str(d.get("where", d.get("room", ""))), "В пути"), r.size.x - 8), soft, 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
		ptxt(Vector2(r.position.x, r.position.y + 51), "ур. %d   %02d:%02d" % [int(d.get("level", 1)), int(h), int(fmod(h, 1.0) * 60)], soft, 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
		var tr := Rect2(r.position + Vector2(6, 62), Vector2(76, 43)); draw_rect(tr.grow(1), Color(0.14, 0.08, 0.06, al))
		if slot_tex.has(k): draw_texture_rect(slot_tex[k], tr, false, Color(1, 1, 1, al * (0.6 if off else 1.0)))
		else:   # старое сохранение без снимка: эмблема культа
			draw_rect(tr, Color(0.1, 0.07, 0.08, al)); var em: Texture2D = main.tex("logo_emblem")
			draw_texture_rect_region(em, Rect2(tr.position + Vector2(17, 0), Vector2(42, 43)), Rect2(55, 0, 48, 50), Color(1, 1, 1, 0.8 * al))
		var dt: String = str(d.get("date", ""))   # "ГГГГ-ММ-ДД ЧЧ:ММ:СС"
		if dt.length() >= 16:
			ptxt(Vector2(r.position.x, r.position.y + 124), "%s.%s.%s" % [dt.substr(8, 2), dt.substr(5, 2), dt.substr(0, 4)], ink, 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
			ptxt(Vector2(r.position.x, r.position.y + 135), dt.substr(11, 5), soft, 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
		if off: ptxt(Vector2(r.position.x, r.position.y + 147), "только игра", soft, 8, HORIZONTAL_ALIGNMENT_CENTER, r.size.x)
	if saved_s != "": txt(Vector2(0, 226), saved_s, Color("9be07a"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if slots_mode == "load" and not has_save: txt(Vector2(0, 226), "Сохранений пока нет", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)

# ---------------- настройка клавиш: два столбца, щёлкнуть строку и нажать клавишу; занятая клавиша меняется местами
const KROWS := 10
var kwait := ""
func krow(k: int) -> Rect2: return Rect2(196 + (k / KROWS) * 140, 44 + (k % KROWS) * 18, 134, 16)
func _bind(a: String, code: int) -> void:
	var keys: Dictionary = main.cfg.get("keys", {}).duplicate(); var old: int = main.key_of(a)
	for b in main.KEY_ORDER:
		if b != a and main.key_of(b) == code: keys[b] = old   # клавиша была занята - другое действие получает старую
	keys[a] = code; main.cfg.keys = keys; main.apply_cfg()
func keycap(p: Vector2, s_: String, hot := false) -> float:   # клавиша-иконка, p - правый нижний угол; возвращает ширину
	var w := maxf(13.0, font.get_string_size(s_, 0, -1, 8).x + 8); var r := Rect2(p.x - w, p.y - 13, w, 13)
	draw_rect(r.grow(1), INK); draw_rect(r, Color("2a2636")); draw_rect(Rect2(r.position, Vector2(w, 11)), Color("8a6a3a") if hot else Color("5a5870"))
	draw_rect(Rect2(r.position + Vector2(1, 1), Vector2(w - 2, 9)), Color("b08a4a") if hot else Color("706e88")); draw_rect(Rect2(r.position + Vector2(1, 1), Vector2(w - 2, 1)), Color("d8b878") if hot else Color("9a98b4"))
	txt(Vector2(r.position.x, r.position.y + 9), s_, Color("fff0b4"), 8, HORIZONTAL_ALIGNMENT_CENTER, w); return w
func _keys_page() -> void:
	_wood(Rect2(190, 36, 284, 190)); txt(Vector2(190, 28), "УПРАВЛЕНИЕ", GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 284)
	var a := clampf(open_t / 0.3, 0, 1) if mroll.is_empty() else 1.0 - clampf(mroll.t / 0.2, 0, 1)
	for k in main.KEY_ORDER.size():
		var r := krow(k); var act: String = main.KEY_ORDER[k]; var on: bool = mcur == k; var w8 := kwait == act
		if on: draw_rect(r, Color(0.48, 0.3, 0.12, 0.35 * a)); draw_rect(r, Color(1.0, 0.6, 0.2, 0.8 * a), false, 1.0)
		txt(r.position + Vector2(4, 12), main.KEY_N[act], Color(PAPER, a) if not on else Color(1, 0.94, 0.7, a))
		if w8: txt(r.position + Vector2(0, 12), "нажмите...", Color(1, 0.6, 0.25, a * (0.6 + 0.4 * sin(tm * 8))), 8, HORIZONTAL_ALIGNMENT_RIGHT, r.size.x - 3)
		else: keycap(r.end - Vector2(3, 2), main.kname(act), on)
	txt(Vector2(190, 238), "ESC - отмена · стрелки и мышь работают всегда", Color(PAPER, 0.55 * a), 8, HORIZONTAL_ALIGNMENT_CENTER, 284)
