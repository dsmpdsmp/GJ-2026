extends Control
## Меню, диалоги, броски кубов, записки, HUD. Только пиксельный шрифт.
const Story = preload("res://scripts/story.gd")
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
var hint := ""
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
var shop := false   # окно торговли аукциона
var scur := 0
var smsg := ""
var sdet := false   # справа открыта карточка товара scur
var sscroll := 0    # прокрутка списка слева
var shover := -1
const CLS_N := {"all": "Все товары", "fighter": "Воин", "paladin": "Паладин", "barbarian": "Варвар", "rogue": "Плут", "mage": "Маг", "cleric": "Жрец", "ranger": "Следопыт", "necro": "Некромант", "misc": "Разное"}
const FILT := ["fighter", "paladin", "barbarian", "rogue", "mage", "cleric", "ranger", "necro"]   # по одному цвету на класс
const INK := Color("0d0912")
const PAPER := Color("ddd3b8")
const GOLD := Color("efc659")
const DIM := Color("958aa6")

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
	font = load("res://assets/pixel.ttf"); font.antialiasing = TextServer.FONT_ANTIALIASING_NONE; font.hinting = TextServer.HINTING_NONE; font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
func active() -> bool: return paused or talking or note_t != "" or ropts.size() > 0 or rolls.size() > 0 or fading or shop
func shop_open(i: int, msg: String) -> void:
	shop = true; sdet = false; smsg = msg; sscroll = 0; var l := slist(); scur = l[0] if l.size() > 0 else i; main.snd("blip")
func sfilt() -> String:   # сохранённый цвет героя; по умолчанию - класс ведущего героя
	var f := str(main.flags.get("shop_cls", ""))
	if not FILT.has(f): f = str(main.heroes[main.lead].key) if main.heroes.size() else "fighter"
	return f if FILT.has(f) else "fighter"
func icol(it: Dictionary) -> Color: return main.C[it.cls].c if it.get("cls", "") != "" else Color("c9a46a")   # цвет героя, которому подходит товар
func slist() -> Array:   # индексы товаров под выбранный цвет героя
	var f := sfilt(); var r := []; var m := []   # сначала вещи героя, ниже - общие товары (без класса)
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
	main.snd("blip", -4); li += 1; shown = 0; _special()
func note(s: String) -> void: note_t = s
func choose(t: String, o: Array, c: Callable) -> void: otitle = t; ropts = o; ocb = c; ocur = 0
func roll(t: String, dc: int, r: Array, c: Callable) -> void: rtitle = t; rdc = dc; rolls = r; rt = 0; rcb = c
func pause() -> void: paused = true; mcur = 0; page = "main"; main.snd("blip")
func fade_out(c: Callable) -> void: fading = true; fadecb = c
func titles(l: Array, c: Callable) -> void: title_l = l; ti_ = 0; tshown = 0; tcb = c; fade = 0.0
func tnext() -> void:
	if tshown < title_l[ti_].length(): tshown = 999; return
	main.snd("blip", -6); ti_ += 1; tshown = 0
	if ti_ >= title_l.size(): title_l = []; tcb.call()
func toast(s: String, t := 2.2) -> void: tst = s; tst_t = t
func _process(dt: float) -> void:
	tm += dt
	if talking:
		var b := int(shown / 3); shown += dt * 48
		if int(shown / 3) != b and shown < lines[li][1].length(): main.snd("blip", -16, 1.3)
	if rolls.size() > 0:
		var b := int(rt * 14); rt += dt
		if rt < 1.5 and int(rt * 14) != b: main.snd("dice", -4)
		if rt >= 1.5 and rt - dt < 1.5: main.snd("ok" if rolls[0].ok else "fail")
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
	var ok: bool = (ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode in [KEY_E, KEY_SPACE, KEY_ENTER, KEY_ESCAPE]) or (ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT)
	var mp := get_local_mouse_position()
	if title_l.size() > 0:
		if ok: tnext()
		return true
	if ev is InputEventKey and ev.pressed and not ev.echo and ev.physical_keycode == KEY_F11:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN); return true
	if main.state == "menu" and page == "pick":
		if ev is InputEventMouseMotion:
			for i in 8:
				if card(i).has_point(mp): cur = i
		if ev is InputEventKey and ev.pressed:
			match ev.physical_keycode:
				KEY_D, KEY_RIGHT: cur = (cur + 1) % 8
				KEY_A, KEY_LEFT: cur = (cur + 7) % 8
				KEY_W, KEY_S, KEY_UP, KEY_DOWN: cur = (cur + 4) % 8
				KEY_SPACE: pick(main.ORDER[cur])
				KEY_ENTER: confirm()
				KEY_ESCAPE: page = "main"
		if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
			for i in 8:
				if card(i).has_point(mp): cur = i; pick(main.ORDER[i])
			if mp.y > 246: confirm()
		return true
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
	elif ok and ad() > 0 and ev is InputEventKey and ev.physical_keycode == KEY_ESCAPE: ad_skip()
	elif ok: next()
	return true
# ---- окно аукциона: слева список (иконка, название, коротко статы, цена) и выбор цвета героя; справа карточка выбранного товара
const SL := Rect2(20, 34, 184, 186)     # список
const ROW := 26
const SW0 := Vector2(24, 240)           # первый квадратик цвета
const BTN := Rect2(220, 236, 230, 16)   # кнопка «Торговаться»
func srow(k: int) -> Rect2: return Rect2(SL.position.x, SL.position.y + (k - sscroll) * ROW, SL.size.x, ROW - 2)
func sswatch(k: int) -> Rect2: return Rect2(SW0 + Vector2(k * 23, 0), Vector2(19, 14))
func _sel(i: int) -> void:
	scur = i; sdet = true; var l := slist(); var k := l.find(i); var vis := int(SL.size.y / ROW)
	if k < sscroll: sscroll = k
	elif k >= sscroll + vis: sscroll = k - vis + 1
	main.snd("blip", -6)
func _set_filt(f: String) -> void:   # цвет героя запоминается в сохранении
	main.flags.shop_cls = f; sscroll = 0; sdet = false; var l := slist()
	if l.size() > 0: scur = l[0]
	main.save_game(); main.snd("blip", -4)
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
			KEY_ESCAPE:
				if sdet: sdet = false
				else: shop = false
				main.snd("blip")
	elif ev is InputEventMouseMotion:
		shover = -1
		for j in l.size():
			if srow(j).has_point(mp) and SL.has_point(mp): shover = l[j]
	elif ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP: sscroll = maxi(0, sscroll - 1)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN: sscroll = clampi(sscroll + 1, 0, maxi(0, l.size() - int(SL.size.y / ROW)))
		elif ev.button_index == MOUSE_BUTTON_RIGHT:
			if sdet: sdet = false
			else: shop = false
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
	# ---- список слева
	var l := slist(); var vis := int(SL.size.y / ROW); panel(SL.grow(2), Color("120e18f0"), Color("3a2f42"))
	if l.is_empty(): txt(SL.position + Vector2(0, 20), "Для этого героя\nтоваров нет", DIM, 8, HORIZONTAL_ALIGNMENT_CENTER, SL.size.x)
	for j in range(sscroll, mini(l.size(), sscroll + vis)):
		var i: int = l[j]; var it: Dictionary = main.SHOP[i]; var rr := srow(j); var on := i == scur and sdet; var c := icol(it); var sold: bool = main.sold(i)
		if on: draw_rect(rr, Color("2c2032"))
		elif i == shover: draw_rect(rr, Color("221a28"))
		draw_rect(Rect2(rr.position + Vector2(1, 1), Vector2(24, 22)), Color("0b0810")); _frame(Rect2(rr.position + Vector2(1, 1), Vector2(24, 22)), c)
		draw_texture_rect(main.tex("it_" + it.id), Rect2(rr.position + Vector2(1, 0), Vector2(24, 24)), false, Color(0.5, 0.5, 0.55) if sold else Color.WHITE)
		draw_rect(Rect2(rr.position.x + rr.size.x - 3, rr.position.y + 2, 2, ROW - 6), c)
		txt(rr.position + Vector2(30, 10), fit(it.n, 112), Color("fff0b4") if on else PAPER, 8, HORIZONTAL_ALIGNMENT_LEFT, 112)
		txt(rr.position + Vector2(30, 20), fit(str(it.get("st", "без особых свойств")), 148), DIM, 8, HORIZONTAL_ALIGNMENT_LEFT, 148)
		var pr: int = main.price(i)
		if sold: txt(rr.position + Vector2(0, 10), "ваше", Color("45e06a"), 8, HORIZONTAL_ALIGNMENT_RIGHT, rr.size.x - 6)
		else: txt(rr.position + Vector2(0, 10), str(pr), Color("ff7044") if pr != int(it.p) else GOLD, 8, HORIZONTAL_ALIGNMENT_RIGHT, rr.size.x - 6)
	if l.size() > vis:   # полоса прокрутки
		var h := SL.size.y * vis / l.size(); draw_rect(Rect2(SL.end.x + 3, SL.position.y + SL.size.y * sscroll / l.size(), 2, h), Color("6a5a7a"))
	# ---- выбор цвета героя (снизу слева)
	var f := sfilt(); txt(Vector2(24, 234), "Цвет героя: " + CLS_N[f], DIM)
	for j in FILT.size():
		var q := sswatch(j); var k: String = FILT[j]
		draw_rect(q.grow(1), INK)
		draw_rect(q, main.C[k].c)
		if k == f: _frame(q.grow(2), Color.WHITE)
	# ---- карточка справа
	var R := Rect2(212, 36, 246, 222); panel(R, Color("120e18f0"), Color("3a2f42"))
	if not sdet:
		txt(Vector2(R.position.x, 120), "Выберите товар слева", DIM, 8, HORIZONTAL_ALIGNMENT_CENTER, R.size.x)
		txt(Vector2(R.position.x, 136), "WS - товар · AD - цвет героя", DIM, 8, HORIZONTAL_ALIGNMENT_CENTER, R.size.x)
	else:
		var it: Dictionary = main.SHOP[scur]; var c := icol(it); var ic := Rect2(R.position + Vector2(8, 8), Vector2(100, 100))
		draw_rect(ic, Color("0b0810")); _frame(ic, c, 3); draw_texture_rect(main.tex("itb_" + it.id), Rect2(ic.position + Vector2(2, 2), Vector2(96, 96)), false)
		var x := ic.end.x + 8; var w := R.end.x - x - 6
		draw_multiline_string(font, Vector2(x, R.position.y + 18), it.n, HORIZONTAL_ALIGNMENT_LEFT, w, 16, 2, GOLD)
		txt(Vector2(x, R.position.y + 56), ("Для: " + CLS_N[it.cls]) if it.get("cls", "") != "" else "Разное", c)
		var pr: int = main.price(scur)
		if main.sold(scur): txt(Vector2(x, R.position.y + 72), "Куплено", Color("45e06a"))
		elif pr != int(it.p): txt(Vector2(x, R.position.y + 72), "Цена: %d (было %d)" % [pr, it.p], Color("ff7044"))
		else: txt(Vector2(x, R.position.y + 72), "Цена: %d монет" % pr, GOLD)
		txt(Vector2(x, R.position.y + 88), "Торг: к20+%d против к20+5" % (main.R.P(main.plvl()) + int(main.C[main.heroes[main.lead].key].cha)), DIM)
		var y := ic.end.y + 14; var stats: Array = it.get("stats", [])
		txt(Vector2(R.position.x + 8, y), "ХАРАКТЕРИСТИКИ", GOLD); y += 11
		if stats.is_empty(): txt(Vector2(R.position.x + 8, y), "Без боевых свойств", DIM); y += 10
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
	if paused: return [["ВЕРНУТЬСЯ", "resume"], ["НАСТРОЙКИ", "set"], ["В ГЛАВНОЕ МЕНЮ", "menu"]]
	return [["НАЧАТЬ ИГРУ", "new"], ["ПРОДОЛЖИТЬ ИГРУ", "cont"], ["НАСТРОЙКИ", "set"], ["ВЫХОД", "exit"]]
func btn(i: int) -> Rect2: return Rect2(136 if paused else 26, 100 + i * 36, 208, 26)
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
				if page == "set": page = "main"; mcur = 0
				elif paused: paused = false
	if dv != 0 and it[mcur][1] == "vol": main.cfg.vol = clampi(int(main.cfg.vol) + dv, 0, 10); main.apply_cfg(); main.snd("blip")
	if go < 0: return
	main.snd("blip")
	match it[go][1]:
		"new": page = "pick"
		"cont": main.continue_game()
		"set": page = "set"; mcur = 0
		"exit": get_tree().quit()
		"vol": main.cfg.vol = (int(main.cfg.vol) + 1) % 11; main.apply_cfg()
		"full": main.cfg.full = not main.cfg.full; main.apply_cfg()
		"back": page = "main"; mcur = 0
		"resume": paused = false
		"menu": get_tree().reload_current_scene()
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
	draw_string(font, Vector2(36, 258), "E - дальше" + ("   ESC - хватит читать" if n > 0 else ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color("8d7547"))
	draw_string(font, Vector2(36, 258), "%d / %d" % [n + 1, Story.ADS.size()], HORIZONTAL_ALIGNMENT_RIGHT, 396, 8, Color("8d7547"))
	if shown >= lines[li][1].length() and int(tm * 3) % 2: draw_rect(Rect2(446, 253, 5, 5), Color("7a1c24"))
func fit(s: String, w: float, sz := 8) -> String:   # обрезает строку под ширину с многоточием
	if font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x <= w: return s
	while s.length() > 1 and font.get_string_size(s + "...", HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x > w: s = s.substr(0, s.length() - 1)
	return s.strip_edges() + "..."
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
	var S := Vector2(480, 270)
	if title_l.size() > 0:
		draw_rect(Rect2(Vector2.ZERO, S), Color("06040c")); draw_multiline_string(font, Vector2(40, 120), title_l[ti_].substr(0, int(tshown)), HORIZONTAL_ALIGNMENT_CENTER, 400, 16, -1, PAPER)
		if tshown > title_l[ti_].length(): txt(Vector2(0, 250), "[ПРОБЕЛ] - далее", Color("615c70"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
			var r := optr(i); var hov: bool = i == ocur; panel(r, Color("2a2036f4") if hov else Color("16121ef4"), GOLD if hov else Color("54452f")); txt(r.position + Vector2(12, 14), "%d. %s" % [i + 1, ropts[i]])
	if talking and not fading: _dialog()
	if note_t != "":
		draw_rect(Rect2(Vector2.ZERO, S), Color(0, 0, 0, 0.6)); var r := Rect2(110, 34, 260, 196); draw_rect(r.grow(2), INK); draw_rect(r, Color("c9b68a")); draw_rect(r.grow(-4), Color("8d7547"), false, 1.0)
		for k in 9: draw_rect(Rect2(r.position + Vector2((k * 71) % 240, (k * 47) % 180), Vector2(6 + k % 4 * 3, 3)), Color("b39c6c"))
		draw_multiline_string(font, r.position + Vector2(16, 24), note_t, HORIZONTAL_ALIGNMENT_LEFT, 228, 8, -1, Color("2c1818")); txt(Vector2(0, 250), "E - закрыть", GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if rolls.size() > 0: _rolls()
	if tst_t > 0 and not talking and note_t == "" and rolls.is_empty(): txt(Vector2(0, 100), tst, Color(1, 0.85, 0.29, minf(1, tst_t * 2)), 16, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if flash > 0: draw_rect(Rect2(Vector2.ZERO, S), Color(1, 0.95, 0.85, flash))
	if paused: draw_rect(Rect2(Vector2.ZERO, S), Color(0.01, 0.005, 0.03, 0.75)); txt(Vector2(0, 80), "ПАУЗА", GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480); _buttons()
	if fade > 0: draw_rect(Rect2(Vector2.ZERO, S), Color(0.01, 0.005, 0.03, fade))
func _hud() -> void:
	if main.heroes.is_empty(): return
	for i in main.heroes.size():
		var h = main.heroes[i]; var y: float = 6 + i * 13; var on: bool = i == main.lead
		txt(Vector2(8, y + 8), ("> " if on else "  ") + str(i + 1) + " " + Story.NAMES[h.key], Color("615c70") if h.down else (Color("f4c542") if on else Color("c9bfd8")))
		draw_rect(Rect2(76, y + 2, 44, 6), INK); draw_rect(Rect2(77, y + 3, 42 * h.hp / h.maxhp, 4), Color("c8323c") if h.hp > h.maxhp * 0.3 else Color("ff4a3a").lerp(Color.WHITE, 0.3 * (sin(tm * 12) + 1)))
		for k in 2:
			var c := Color("2c283c") if h.mem <= k else (Color("8657b5") if h.cds[k] > 0 else Color("e0a2ff")); draw_rect(Rect2(124 + k * 8, y + 2, 6, 6), INK); draw_rect(Rect2(125 + k * 8, y + 3, 4, 4), c)
	if main.room != "" and not active():
		var L: int = main.plvl(); var yy: float = 6 + main.heroes.size() * 13 + 8
		txt(Vector2(8, yy), "Монеты: %d" % main.coins(), GOLD); txt(Vector2(8, yy + 11), "Ур. %d" % L + ("" if L >= 20 else " · опыт %d/%d" % [int(main.flags.get("xp", 0)), main.R.XP_NEXT(L)]), Color("c9bfd8"))
	var a = main.heroes[main.lead]
	if not active():
		for k in 2:
			var q: Rect2 = Rect2(8, 236 + k * 14, 128, 12); var has: bool = a.mem > k; var left: float = a.cds[k] / float(main.R.SKILL_CD[a.key][k])
			draw_rect(q, Color("16121ee0"))
			if has: draw_rect(Rect2(q.position, Vector2(q.size.x * (1 - left), q.size.y)), Color("4a2c70"))
			draw_rect(q, Color("54452f") if has else Color("2c283c"), false, 1.0); txt(q.position + Vector2(5, 9), ["ПКМ ", "Q   "][k] + (Story.SKILLS[a.key][k] if has else "???"), PAPER if has else Color("615c70"))
	if active(): return
	var p = main.cur_point()
	if p != null and not main.fighting():
		var t: String = str(p.get("key", "E")) + " - " + str(p.t); var w := font.get_string_size(t, 0, -1, 8).x + 16; panel(Rect2(240 - w / 2, 204, w, 20)); txt(Vector2(0, 217), t, GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	if objective != "": txt(Vector2(140, 262), objective, Color("eadfc8"), 8, HORIZONTAL_ALIGNMENT_CENTER, 250)
	if hint != "":
		var hl := hint.split("|")
		for k in hl.size(): txt(Vector2(230, 10 + k * 11), hl[k], Color("958aa6"), 8, HORIZONTAL_ALIGNMENT_RIGHT, 242)
func _dialog() -> void:
	if ad() >= 0: _ad(ad()); return
	var l = lines[li]; var k := face(l[0]); var r := Rect2(20, 196, 440, 68); panel(r); var x := 36.0; var w := 408.0
	if k != "nar":
		draw_rect(Rect2(28, 203, 54, 54), INK); draw_texture_rect(main.tex("p_" + k), Rect2(29, 204, 52, 52), false); x = 94; w = 352
		txt(Vector2(x, 214), Story.NAMES[k], GOLD); draw_multiline_string(font, Vector2(x, 228), l[1].substr(0, int(shown)), HORIZONTAL_ALIGNMENT_LEFT, w, 8, -1, PAPER)
	else: draw_multiline_string(font, Vector2(x, 218), l[1].substr(0, int(shown)), HORIZONTAL_ALIGNMENT_LEFT, w, 8, -1, Color("a89cb4"))
	if shown >= l[1].length() and int(tm * 3) % 2: draw_rect(Rect2(446, 253, 5, 5), GOLD)
func _rolls() -> void:
	draw_rect(Rect2(0, 0, 480, 270), Color(0.02, 0.01, 0.05, 0.75)); txt(Vector2(0, 46), rtitle, GOLD, 16, HORIZONTAL_ALIGNMENT_CENTER, 480); txt(Vector2(0, 64), ("Нужно выкинуть больше, чем у торговца" if rdc < 0 else "Нужно %d или больше" % rdc), PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	for i in rolls.size():
		var q = rolls[i]; var c := Vector2(240 + (i - (rolls.size() - 1) * 0.5) * 108, 132); var done: bool = rt > 1.5; var sh := Vector2.ZERO if done else Vector2(randf_range(-3, 3), randf_range(-3, 3)); var v: int = q.d if done else randi_range(1, 20)
		var col := (Color("45e06a") if q.ok else Color("c8403a")) if done else Color("8657b5"); var pts := PackedVector2Array()
		for n in 7: pts.append(c + sh + Vector2.from_angle(n * TAU / 6 - PI / 2) * 28)
		draw_colored_polygon(pts, Color("1c1428")); draw_polyline(pts, col, 2.0)
		var t := PackedVector2Array(); for n in 4: t.append(c + sh + Vector2.from_angle(n * TAU / 3 - PI / 2) * 17)
		draw_polyline(t, Color(col, 0.6), 1.0)
		for n in 3: draw_line(t[n], pts[n * 2], Color(col, 0.4), 1.0); draw_line(t[n], pts[(n * 2 + 1) % 6], Color(col, 0.4), 1.0); draw_line(t[n], pts[(n * 2 + 5) % 6], Color(col, 0.4), 1.0)
		txt(c + sh + Vector2(-30, 7), str(v), Color.WHITE, 16, HORIZONTAL_ALIGNMENT_CENTER, 60); txt(c + Vector2(-60, 46), q.get("n", Story.NAMES.get(q.k, "")), q.get("c", main.C.get(q.k, {"c": PAPER}).c), 8, HORIZONTAL_ALIGNMENT_CENTER, 120)
		if done: txt(c + Vector2(-60, 60), q.get("t1", "%d + %d = %d" % [q.d, q.m, q.d + q.m]), PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 120); txt(c + Vector2(-60, 74), q.get("t2", "УСПЕХ" if q.ok else "НЕУДАЧА"), col, 8, HORIZONTAL_ALIGNMENT_CENTER, 120)
	if rt > 1.8: txt(Vector2(0, 236), "E - дальше", GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
func _menu() -> void:
	if page != "pick":
		draw_texture(main.tex("menu_bg"), Vector2.ZERO); _buttons()
		if page == "set": txt(Vector2(26, 94), "НАСТРОЙКИ", GOLD)
		return
	draw_texture(main.tex("st_road"), Vector2.ZERO, Color(0.4, 0.36, 0.5)); draw_rect(Rect2(0, 0, 480, 270), Color(0.03, 0.02, 0.06, 0.55))
	txt(Vector2(0, 30), "ВЫБЕРИТЕ ЧЕТВЕРЫХ", GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480); txt(Vector2(0, 50), "Они ещё не знакомы. Их сведёт доска заданий.", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	for i in 8:
		var k: String = main.ORDER[i]; var r := card(i); var s := sel.has(k); var c: Dictionary = main.C[k]; panel(r, Color("2a2036f0") if s else Color("16121ee8"), c.c if s else (GOLD if cur == i else Color("54452f")))
		if cur == i: draw_rect(r.grow(1), GOLD, false, 1.0)
		spr(k, r.position + Vector2(-24, -20), Color.WHITE, 0 if not s and cur != i else -1); txt(r.position + Vector2(48, 16), Story.WHO[k], c.c)
		txt(r.position + Vector2(58, 30), Story.NAMES[k], Color("a89cb4")); txt(r.position + Vector2(58, 43), "ОЗ %d" % c.hp); txt(r.position + Vector2(58, 55), "КБ %d" % c.ac); txt(r.position + Vector2(58, 67), "%dк%d+%d" % [c.n, c.d, c.b], Color("e8735a"))
	var q: String = main.ORDER[cur]; txt(Vector2(0, 240), "%s:  убеждение +%d · ловкость рук +%d · %s · %s" % [Story.NAMES[q], main.C[q].cha, main.C[q].dex, Story.SKILLS[q][0], Story.SKILLS[q][1]], Color("c9bfd8"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	txt(Vector2(0, 260), ("WASD - выбор · ПРОБЕЛ - взять/убрать · ENTER - начать" if sel.size() == main.PARTY else "Выбрано %d из %d · WASD - выбор · ПРОБЕЛ - взять/убрать" % [sel.size(), main.PARTY]), GOLD if sel.size() == main.PARTY else PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
func _end() -> void:
	draw_texture(main.tex("st_road"), Vector2.ZERO, Color(0.5, 0.45, 0.6)); draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, 0.4))
	txt(Vector2(0, 80), "КОНЕЦ ПЕРВОЙ ГЛАВЫ", GOLD, 24, HORIZONTAL_ALIGNMENT_CENTER, 480); txt(Vector2(0, 106), "Герцог Арион на базе культа Чёрного Рога. Гравано знает дорогу.", PAPER, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
	for i in main.heroes.size(): spr(main.heroes[i].key, Vector2(64 + i * 60, 128))
	spr("gravano", Vector2(64 + main.heroes.size() * 60, 128)); txt(Vector2(0, 258), "ENTER - в меню", Color("a89cb4"), 8, HORIZONTAL_ALIGNMENT_CENTER, 480); draw_rect(Rect2(0, 0, 480, 270), Color(0, 0, 0, clampf(1 - end_t, 0, 1)))
