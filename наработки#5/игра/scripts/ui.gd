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
const INK := Color("0d0912")
const PAPER := Color("ddd3b8")
const GOLD := Color("efc659")

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE
	font = load("res://assets/pixel.ttf"); font.antialiasing = TextServer.FONT_ANTIALIASING_NONE; font.hinting = TextServer.HINTING_NONE; font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
func active() -> bool: return paused or talking or note_t != "" or ropts.size() > 0 or rolls.size() > 0 or fading or shop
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
func scard(i: int) -> Rect2:   # сетка 5 + 4, второй ряд по центру
	var row := i / 5; var col := i % 5; var cnt: int = mini(5, main.SHOP.size() - row * 5)
	return Rect2(240 - cnt * 42 + 2 + col * 84, 36 + row * 94, 80, 90)
func _shop_in(ev: InputEvent, mp: Vector2) -> void:
	var n: int = main.SHOP.size()
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.physical_keycode:
			KEY_A, KEY_LEFT: scur = posmod(scur - 1, n); main.snd("blip", -6)
			KEY_D, KEY_RIGHT: scur = posmod(scur + 1, n); main.snd("blip", -6)
			KEY_W, KEY_UP, KEY_S, KEY_DOWN: scur = clampi(scur + (5 if scur < 5 else -5), 0, n - 1); main.snd("blip", -6)
			KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9: scur = mini(ev.physical_keycode - KEY_1, n - 1); main.snd("blip", -6)
			KEY_E, KEY_ENTER, KEY_SPACE: main.shop_try(scur)
			KEY_ESCAPE: shop = false; main.snd("blip")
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
		var ip := c.position + Vector2(16, 1 - (2 if on and int(tm * 3) % 2 else 0)); draw_rect(Rect2(c.position + Vector2(22, 42), Vector2(36, 4)), Color(0, 0, 0, 0.35))
		draw_texture(main.tex("it_" + it.id), ip, Color(0.55, 0.55, 0.6) if sold else Color.WHITE)
		draw_multiline_string(font, c.position + Vector2(3, 58), it.n, HORIZONTAL_ALIGNMENT_CENTER, c.size.x - 6, 8, 3, Color("fff0b4") if on else PAPER)
		var pr: int = main.price(i); var base: int = it.p
		if sold: txt(c.position + Vector2(0, 86), "ПРОДАНО", Color("45e06a"), 8, HORIZONTAL_ALIGNMENT_CENTER, c.size.x)
		elif pr != base:
			txt(c.position + Vector2(10, 86), str(base), Color("958aa6")); draw_line(c.position + Vector2(9, 82), c.position + Vector2(24, 82), Color("c8403a"))
			txt(c.position + Vector2(30, 86), "→ %d" % pr, Color("ff7044"))
		else: txt(c.position + Vector2(0, 86), "%d монет" % pr, GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, c.size.x)
	var cur: Dictionary = main.SHOP[scur]
	txt(Vector2(34, 232), cur.n + ": " + cur.d, Color("c9bfd8"), 8, HORIZONTAL_ALIGNMENT_LEFT, 412)
	txt(Vector2(34, 246), "Хитрован:", GOLD); txt(Vector2(92, 246), "«" + smsg + "»", PAPER, 8, HORIZONTAL_ALIGNMENT_LEFT, 354)
	txt(Vector2(0, 260), "WASD - выбор · E - торг: к20 + %d (убеждение) против к20 + 5 · ESC - уйти" % (main.R.P(main.plvl()) + int(main.C[main.heroes[main.lead].key].cha)), GOLD, 8, HORIZONTAL_ALIGNMENT_CENTER, 480)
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
