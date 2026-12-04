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
var xp_shown := 0.0     # полоска опыта догоняет настоящий опыт
var xp_pops: Array = [] # всплывающие "+10 ОП" у полоски
var ready_t := [0.0, 0.0, 0.0]   # вспышка ячейки, когда навык перезарядился
var was_cd := [0.0, 0.0, 0.0]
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
func active() -> bool: return paused or talking or note_t != "" or ropts.size() > 0 or rolls.size() > 0 or fading or shop
func shop_open(i: int, msg: String) -> void:
	shop = true; sdet = false; smsg = msg; sscroll = 0; var l := slist(); scur = l[0] if l.size() > 0 else i; main.snd("blip")
func sfilt() -> String:   # сохранённый цвет героя; по умолчанию - класс ведущего героя
	var f := str(main.flags.get("shop_cls", ""))
	if not FILT.has(f): f = str(main.heroes[main.lead].key) if main.heroes.size() else "fighter"
	return f if FILT.has(f) else "fighter"
func icol(it: Dictionary) -> Color: return main.C[it.cls].c if it.get("cls", "") != "" else Color("c9a46a")   # цвет героя, которому подходит товар
func slist() -> Array:   # индексы товаров под выбранный цвет героя: сначала вещи героя, ниже - общие товары (без класса)
	var f := sfilt(); var r := []; var m := []
	for i in main.SHOP.size():
		var c: String = main.SHOP[i].get("cls", "")
		if c == f: r.append(i)
		elif c == "": m.append(i)
	return r + m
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
func roll(t: String, dc: int, r: Array, c: Callable) -> void: rtitle = t; rdc = dc; rolls = r; rt = 0; rcb = c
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
	var mv: bool = main.state == "menu" and page != "pick"
	if mv and mbg == null: mbg = load("res://scripts/menu_bg.gd").new(); add_child(mbg)
	if mbg != null: mbg.visible = mv; mbg.set_process(mv)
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
	tst_t -= dt; flash = maxf(0, flash - dt * 2.2)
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
		main.shot("choice"); var seen: bool = bseen.has(otitle); bseen[otitle] = true; pick_opt(0 if seen else mini(1, ropts.size() - 1))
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
		if ok and end_t > 1: get_tree().reload_current_scene()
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
	elif shop and not talking: _shop_in(ev, mp)
	elif ad() > 0 and ((ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_X) or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_RIGHT)): ad_skip()
	elif ok: next()
	return true
const SL := Rect2(20, 34, 184, 186)     # список товаров
const ROW := 26
const SW0 := Vector2(24, 240)           # первый квадратик цвета героя
const BTN := Rect2(220, 236, 230, 16)   # кнопка «Торговаться» во всю ширину карточки
func srow(k: int) -> Rect2: return Rect2(SL.position.x, SL.position.y + (k - sscroll) * ROW, SL.size.x, ROW - 2)
func sswatch(k: int) -> Rect2: return Rect2(SW0 + Vector2(k * 23, 0), Vector2(19, 14))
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
	var l := slist(); var k := l.find(scur); var fi := FILT.find(sfilt())
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_W, KEY_UP:
				if l.size() > 0: _sel(l[maxi(0, k - 1)])
			KEY_S, KEY_DOWN:
				if l.size() > 0: _sel(l[mini(l.size() - 1, k + 1)])
			KEY_A, KEY_LEFT: _set_filt(FILT[posmod(fi - 1, FILT.size())])
			KEY_D, KEY_RIGHT: _set_filt(FILT[posmod(fi + 1, FILT.size())])
			KEY_E, KEY_ENTER, KEY_SPACE:
				if sdet: main.shop_try(scur)
				elif l.size() > 0: _sel(l[maxi(0, k)])
			KEY_ESCAPE, KEY_X: _shop_close()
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
			for j in FILT.size():
				if sswatch(j).grow(1).has_point(mp): _set_filt(FILT[j]); return
			if sdet and BTN.has_point(mp): main.shop_try(scur)
func _frame(r: Rect2, c: Color, w := 1) -> void:
	for q in w: draw_rect(r.grow(q), c, false, 1.0)
func _shop() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.6)); var r := Rect2(12, 6, 456, 258); draw_rect(r.grow(2), INK); panel(r, Color("1a1420f6"), GOLD)
	txt(Vector2(22, 26), "АУКЦИОН ХИТРОВАНА", GOLD, 16)
	draw_rect(Rect2(372, 15, 7, 7), INK); draw_rect(Rect2(373, 16, 5, 5), GOLD); txt(Vector2(382, 22), "%d монет" % main.coins(), Color("fff0b4"))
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
		txt(rr.position + Vector2(30, 20), fit(str(it.get("st", "расходник, карман Z/C" if it.get("use", false) else "без особых свойств")), 148), DIM, 8, HORIZONTAL_ALIGNMENT_LEFT, 148)
		var pr: int = main.price(i)
		if sold: txt(rr.position + Vector2(0, 10), "ваше", Color("45e06a"), 8, HORIZONTAL_ALIGNMENT_RIGHT, rr.size.x - 6)
		else: txt(rr.position + Vector2(0, 10), str(pr), Color("ff7044") if pr != int(it.p) else GOLD, 8, HORIZONTAL_ALIGNMENT_RIGHT, rr.size.x - 6)
	if l.size() > vis:   # полоса прокрутки
		var h := SL.size.y * vis / l.size(); draw_rect(Rect2(SL.end.x + 3, SL.position.y + SL.size.y * sscroll / l.size(), 2, h), Color("6a5a7a"))
	# ---- выбор цвета героя (снизу слева), сохраняется
	var f := sfilt(); txt(Vector2(24, 234), "Цвет героя: " + CLS_N[f], DIM)
	for j in FILT.size():
		var q := sswatch(j); var k: String = FILT[j]
		draw_rect(q.grow(1), INK); draw_rect(q, main.C[k].c)
		if k == f: _frame(q.grow(2), Color.WHITE)
	# ---- карточка товара справа
	var R := Rect2(212, 36, 246, 222); panel(R, Color("120e18f0"), Color("3a2f42"))
	if not sdet:
		txt(Vector2(R.position.x, 120), "Выберите товар слева", DIM, 8, HORIZONTAL_ALIGNMENT_CENTER, R.size.x)
		txt(Vector2(R.position.x, 136), "WS - товар · AD - цвет героя · X - уйти", DIM, 8, HORIZONTAL_ALIGNMENT_CENTER, R.size.x)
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
		if stats.is_empty(): txt(Vector2(R.position.x + 8, y), "Расходник: карман Z/C" if it.get("use", false) else "Без боевых свойств", DIM); y += 10
		for q in stats:
			txt(Vector2(R.position.x + 8, y), "· " + str(q[0]), PAPER); txt(Vector2(R.position.x + 8, y), str(q[1]), Color("8fdcff"), 8, HORIZONTAL_ALIGNMENT_RIGHT, R.size.x - 16); y += 10
		y += 4; txt(Vector2(R.position.x + 8, y), "ЧТО ДЕЛАЕТ", GOLD); y += 4
		draw_multiline_string(font, Vector2(R.position.x + 8, y + 7), it.d, HORIZONTAL_ALIGNMENT_LEFT, R.size.x - 16, 8, 3, Color("c9bfd8"))
		if not main.sold(scur):
			var hb := BTN.has_point(get_local_mouse_position()); panel(BTN, Color("3a2a1a") if hb else Color("261c14"), GOLD)
			txt(BTN.position + Vector2(0, 11), "E - ТОРГОВАТЬСЯ", Color("fff0b4"), 8, HORIZONTAL_ALIGNMENT_CENTER, BTN.size.x)
	txt(Vector2(212, 31), "Хитрован: «" + smsg + "»", PAPER, 8, HORIZONTAL_ALIGNMENT_LEFT, 246)
func items() -> Array:
	if page == "set": return [["ГРОМКОСТЬ: %d" % main.cfg.vol, "vol"], ["ПОЛНЫЙ ЭКРАН: " + ("ДА" if main.cfg.full else "НЕТ"), "full"], ["НАЗАД", "back"]]
	if page in ["how", "ach"]: return [["НАЗАД", "back"]]
	if page == "exit": return [["В ГЛАВНОЕ МЕНЮ", "menu"], ["ИЗ ИГРЫ", "exit"], ["НАЗАД", "back"]]
	if paused: return [["ПРОДОЛЖИТЬ", "resume"], ["СОХРАНИТЬ", "save"], ["НАСТРОЙКИ", "set"], ["ДОСТИЖЕНИЯ", "ach"], ["КАК ИГРАТЬ", "how"], ["ВЫХОД", "leave"]]
	return [["НАЧАТЬ ИГРУ", "new"], ["ПРОДОЛЖИТЬ ИГРУ", "cont"], ["НАСТРОЙКИ", "set"], ["ВЫХОД", "exit"]]
func btn(i: int) -> Rect2:
	if not paused: return Rect2(26, 100 + i * 36, 208, 26)
	if page in ["how", "ach"]: return Rect2(136, 237, 208, 26)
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
		"ach", "how": page = it[go][1]; mcur = 0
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
	if ropts.size() > 0:
		draw_rect(Rect2(Vector2.ZERO, S), Color(0, 0, 0, 0.45)); txt(Vector2(0, 138), otitle, GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
		for i in ropts.size():
			var r := optr(i); var hov: bool = i == ocur; panel(r, Color("2a2036f4") if hov else Color("16121ef4"), GOLD if hov else Color("54452f")); txt(r.position + Vector2(12, 14), ropts[i])
	if talking and not fading: _dialog()
	if note_t != "":
		draw_rect(Rect2(Vector2.ZERO, S), Color(0, 0, 0, 0.6)); var r := Rect2(110, 34, 260, 196); draw_rect(r.grow(2), INK); draw_rect(r, Color("c9b68a")); draw_rect(r.grow(-4), Color("8d7547"), false, 1.0)
		for k in 9: draw_rect(Rect2(r.position + Vector2((k * 71) % 240, (k * 47) % 180), Vector2(6 + k % 4 * 3, 3)), Color("b39c6c"))
		draw_multiline_string(font, r.position + Vector2(16, 24), note_t, HORIZONTAL_ALIGNMENT_LEFT, 228, 8, -1, Color("2c1818"))
	if rolls.size() > 0: _rolls()
	if tst_t > 0 and not talking and note_t == "" and rolls.is_empty(): txt(Vector2(0, 100), tst, Color(1, 0.85, 0.29, minf(1, tst_t * 2)), 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
	var ow := font.get_string_size(objective, 0, -1, 8).x + 12
	if objective != "": draw_rect(Rect2(265 - ow / 2, 252, ow, 14), Color(0.04, 0.03, 0.07, 0.62))
	if objective != "": txt(Vector2(140, 262), objective, Color("eadfc8"), 8, HORIZONTAL_ALIGNMENT_CENTER, 250)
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
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.75)); txt(Vector2(0, 46), rtitle, GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480); if rdc >= 0: txt(Vector2(0, 64), "Нужно %d или больше" % rdc, PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
		draw_texture(main.tex("mb_title"), Vector2(15, 15)); _buttons()
		if page == "set": txt(Vector2(26, 94), "НАСТРОЙКИ", GOLD)
		return
	tvs().draw()
func _end() -> void:
	draw_texture(main.tex("st_road"), Vector2.ZERO, Color(0.5, 0.45, 0.6)); draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, 0.4))
	txt(Vector2(0, 80), "КОНЕЦ ПЕРВОЙ ГЛАВЫ", GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480); txt(Vector2(0, 106), "Герцог Арион на базе культа Чёрного Рога. Гравано знает дорогу.", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	for i in main.heroes.size(): spr(main.heroes[i].key, Vector2(64 + i * 60, 128))
	spr("gravano", Vector2(64 + main.heroes.size() * 60, 128)); draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, clampf(1 - end_t, 0, 1)))

# ---------------- пауза
const HOW := [["WASD", "ходить"], ["E", "говорить, читать, открывать"], ["ЛКМ / J", "атака, можно зажать"], ["ПРОБЕЛ", "рывок"], ["ПКМ / K", "первый навык"], ["Q", "второй навык"], ["TAB", "следующий герой"], ["1 - 4", "выбрать героя"],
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
			_wood(Rect2(24, 36, 432, 194)); txt(Vector2(0, 28), "КАК ИГРАТЬ" if page == "how" else "ДОСТИЖЕНИЯ  %d / %d" % [main.achs.size(), Story.ACHS.size()], GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480)
			if page == "how":
				for i in HOW.size():
					var y := 43.0 + i * 13; var w := font.get_string_size(HOW[i][0], 0, -1, 8).x + 10
					draw_rect(Rect2(186 - w, y, w, 11), INK); draw_rect(Rect2(187 - w, y, w - 2, 9), Color("4b4a60")); draw_rect(Rect2(187 - w, y, w - 2, 1), Color("8a8ca4"))
					txt(Vector2(191 - w, y + 8), HOW[i][0], Color("fff0b4")); txt(Vector2(198, y + 8), HOW[i][1], PAPER)
			else:
				for i in Story.ACHS.size():
					var a = Story.ACHS[i]; var on: bool = main.achs.has(a[0]); var r := Rect2(32 + (i % 2) * 211, 42 + (i / 2) * 31, 205, 27)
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
