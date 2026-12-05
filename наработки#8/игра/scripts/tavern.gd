extends RefCounted
## Выбор отряда: таверна, за столом восемь героев; клик по герою - его экран с характеристиками.
## Картинки рендерит исходники/tavern.py (TO_GAME=1): фон таверны 960x540 и комнаты 480x270 кадрами столбиком,
## слои героев (вдох туда-обратно), контуры подсветки, карта попаданий tv_ids и рамки в tv.json.
const Story = preload("res://scripts/story.gd")
const TAG := {"fighter": "Павший страж короля", "paladin": "Клятва держит его в теле", "barbarian": "Чем ближе смерть, тем злее", "rogue": "Украл имя у мертвеца",
	"mage": "Глаза видели изнанку", "cleric": "Слеп, но видит души", "ranger": "Носит череп своего бога", "necro": "Торгуется с Королём"}
const GOLD := Color("efc659")
const PAPER := Color("ddd3b8")
const DIM := Color("a89cb4")
const INK := Color("0d0912")
const R_L := Rect2(148, 104, 28, 66)
const R_R := Rect2(304, 104, 28, 66)
const R_MENU := Rect2(448, 8, 24, 18)
const R_TAKE := Rect2(176, 246, 128, 18)
const R_GO := Rect2(172, 246, 136, 18)
var ui
var main
var J: Dictionary
var ids: Image
var O: Array
var page := "tavern"
var cur := 0
var hov := -1
var t := 0.0
var zoom := 0.0
var zh := -1
var fade := 1.0
var fdir := -1.0
var nxt := Callable()
var slide := 0.0
var bars := 0.0
var note := ""
var note_t := 0.0
var mp := Vector2(-1, -1)
var cat := {}            # пасхалка: кот Максвелл на камине, клик - крутится и пританцовывает под песню, как в меме
var spin := {}
var cat_on := false
var cat_t := 0.0
var cat_snd: AudioStreamPlayer

func _init(u) -> void:
	ui = u; main = u.main; O = main.ORDER
	J = JSON.parse_string(FileAccess.get_file_as_string("res://assets/tv.json"))
	ids = main.tex("tv_ids").get_image()
	if FileAccess.file_exists("res://assets/tv_cat.json"): cat = JSON.parse_string(FileAccess.get_file_as_string("res://assets/tv_cat.json"))
	if FileAccess.file_exists("res://assets/tv_cat_spin.json"): spin = JSON.parse_string(FileAccess.get_file_as_string("res://assets/tv_cat_spin.json"))
func cat_rect() -> Rect2: return Rect2(Vector2(cat.x, cat.y) * 0.5, Vector2(cat.w, cat.h) * 0.5)
func cat_hit(p: Vector2) -> bool: return not cat.is_empty() and cat_rect().grow(2).has_point(p)
func cat_set(on: bool) -> void:
	if cat.is_empty(): return
	if cat_snd == null:
		cat_snd = AudioStreamPlayer.new(); cat_snd.bus = "SFX"; cat_snd.stream = load("res://assets/maxwell.mp3"); main.add_child(cat_snd)
		cat_snd.finished.connect(func(): if cat_on and ui.page == "pick" and main.state == "menu": cat_snd.play())
	cat_on = on; cat_t = 0.0
	if on: cat_snd.play()
	else: cat_snd.stop()
func enter() -> void:   # из главного меню: таверна, отряд пустой
	cat_set(false); page = "tavern"; hov = -1; zoom = 0; zh = -1; fade = 1; fdir = -1; nxt = Callable(); slide = 0; ui.sel.clear()
func sel() -> Array: return ui.sel
func col(k: String) -> Color: return main.C[k].c

# ---------------- логика
func step(dt: float) -> void:
	dt = minf(dt, 0.05); t += dt; cat_t += dt
	if zoom > 0: zoom = minf(1, zoom + dt * 2.6)
	fade = clampf(fade + fdir * dt * 2.6, 0, 1)
	if fade == 1 and nxt.is_valid(): var f := nxt; nxt = Callable(); fdir = -1; f.call()
	if slide != 0:
		slide *= pow(0.0008, dt); slide = 0.0 if absf(slide) < 3 else float(int(slide))
	bars = minf(1, bars + dt * 2.5); note_t -= dt
func go(f: Callable) -> void:
	if nxt.is_valid(): return
	nxt = f; fdir = 1
func open(i: int) -> void:
	if zoom > 0: return
	zh = i; hov = -1; zoom = 0.01; main.snd("blip"); cat_set(false)
	go(func(): cur = i; page = "hero"; bars = 0; zoom = 0)
func back() -> void: main.snd("blip"); go(func(): page = "tavern"; hov = cur)
func turn(d: int) -> void:
	if slide != 0 or page != "hero": return
	cur = (cur + d + 8) % 8; slide = d * 480; bars = 0; main.snd("blip", -6)
func take() -> void:
	var k: String = O[cur]
	if sel().has(k): sel().erase(k); main.snd("blip")
	elif sel().size() < main.PARTY: sel().append(k); main.snd("ok", -6)
	else: say("В отряде уже четверо")
func say(s: String) -> void: note = s; note_t = 2
func start() -> void:
	if sel().size() == main.PARTY: cat_set(false); ui.confirm()
func order() -> Array:
	var o := range(8); o.sort_custom(func(a, b): var p: Array = J.hbox[O[a]]; var q: Array = J.hbox[O[b]]; return p[0] + p[2] < q[0] + q[2]); return o
func hit(p: Vector2) -> int:
	if p.x < 0 or p.y < 0 or p.x >= 480 or p.y >= 270: return -1
	var i := int(round(ids.get_pixel(int(p.x) * 2, int(p.y) * 2).r * 255 / 25.0)) - 1
	if i >= 0: return i
	for j in 8:
		var b: Array = J.hbox[O[j]]
		if p.x > b[0] + 6 and p.x < b[2] - 6 and p.y > b[1] + 8 and p.y < minf(b[3], b[1] + 60): return j
	return -1
func busy() -> bool: return nxt.is_valid() or zoom > 0
func input(ev: InputEvent, m: Vector2) -> void:
	mp = m
	if ev is InputEventMouseMotion and page == "tavern" and not busy():
		var h := hit(mp)
		if h != hov and h >= 0: main.snd("blip", -14)
		hov = h
	if busy(): return
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.physical_keycode; var l := k in [KEY_A, KEY_LEFT]; var r := k in [KEY_D, KEY_RIGHT]
		if page == "hero":
			if l: turn(-1)
			if r: turn(1)
			if k in [KEY_E, KEY_SPACE]: take()
			if k == KEY_ESCAPE: back()
			if k == KEY_ENTER:
				if sel().size() == main.PARTY: start()
				else: take()
		else:
			var o := order(); var i := o.find(hov)
			if l: hov = o[0 if i < 0 else (i + 7) % 8]; main.snd("blip", -10)
			if r: hov = o[(i + 1) % 8]; main.snd("blip", -10)
			if k == KEY_ENTER and sel().size() == main.PARTY: start()
			elif k in [KEY_E, KEY_SPACE, KEY_ENTER] and hov >= 0: open(hov)
			elif k == KEY_ESCAPE: cat_set(false); ui.page = "main"; main.snd("blip")
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		if page == "tavern":
			if sel().size() == main.PARTY and R_GO.has_point(mp): start(); return
			if cat_hit(mp): cat_set(not cat_on); return
			var i := hit(mp)
			if i >= 0: open(i)
		else:
			if R_L.has_point(mp): turn(-1)
			elif R_R.has_point(mp): turn(1)
			elif R_MENU.has_point(mp): back()
			elif R_TAKE.has_point(mp): take()

# ---------------- рисование (всё в координатах 480x270; фон таверны вдвое детальнее)
func rect(x: float, y: float, w: float, h: float, c: Color) -> void: ui.draw_rect(Rect2(x, y, w, h), c)
func frame(r: Rect2, c: Color) -> void: ui.draw_rect(Rect2(r.position.x + 0.5, r.position.y + 0.5, r.size.x - 1, r.size.y - 1), c, false, 1.0)
func txt(s: String, x: float, y: float, c := PAPER, sz := 8, al := 0) -> void:   # y - верх строки, al: 0 влево, 1 по центру, 2 вправо
	var w := 0.0 if al == 0 else 600.0; var px := x if al == 0 else (x - 300 if al == 1 else x - 600)
	ui.txt(Vector2(px, y + sz), s, c, sz, [HORIZONTAL_ALIGNMENT_LEFT, HORIZONTAL_ALIGNMENT_CENTER, HORIZONTAL_ALIGNMENT_RIGHT][al], w)
func tw(s: String, sz := 8) -> float: return ui.font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, sz).x
func breath() -> int:
	var n: int = 2 * int(J.nh) - 2; var f := int(t * 20) % n
	return f if f < int(J.nh) else n - f
func bg(k: String, dx := 0.0) -> void:
	var nb: int = J.nb; var f := int(t * 20) % nb; var tv := k == "tavern"
	var w := 960.0 if tv else 480.0; var h := 540.0 if tv else 270.0; var z := 0.5 if tv else 1.0; var b: Array = J.box[k]
	ui.draw_texture_rect_region(main.tex("tv_bg" if tv else "tv_room"), Rect2(dx, 0, 480, 270), Rect2(0, f * h, w, h))
	ui.draw_texture_rect_region(main.tex("tv_h_" + k), Rect2(dx + b[0] * z - (5 if k == "barbarian" else 0), b[1] * z, b[2] * z, b[3] * z), Rect2(0, breath() * b[3], b[2], b[3]))
func outline(i: int, c: Color) -> void:
	var k: String = O[i]; var tx: Texture2D = main.tex("tv_ol_" + k); var p: Array = J.ol[k]
	ui.draw_texture_rect(tx, Rect2(Vector2(p[0], p[1]) * 0.5, tx.get_size() * 0.5), false, c)
func party(x: float, y: float) -> void:
	for i in 4:
		var k: String = sel()[i] if i < sel().size() else ""
		rect(x + i * 12 - 1, y - 1, 11, 11, INK); rect(x + i * 12, y, 9, 9, col(k) if k != "" else Color("2c283c")); frame(Rect2(x + i * 12, y, 9, 9), Color("fff0b4") if k != "" else Color("54452f"))
	txt("%d из %d" % [sel().size(), main.PARTY], x + 52, y, DIM)
func btn(r: Rect2, s: String, on: bool, c: Color) -> void:
	ui.draw_rect(r.grow(2), INK); ui.draw_rect(r, Color("5c3a26") if on else Color("30201c")); frame(r, Color("ffe274") if on else c)
	txt(s, r.position.x + r.size.x / 2, r.position.y + 4, Color("fff0b4") if on else PAPER, 8, 1)
func draw() -> void:
	rect(0, 0, 480, 270, Color("06040c"))
	if page == "hero": _hero()
	else: _tavern()
	if note_t > 0:
		var w := tw(note) + 20; var r := Rect2(roundf(240 - w / 2), 220, roundf(w), 18); rect(r.position.x, r.position.y, r.size.x, r.size.y, Color("16121e")); frame(r, GOLD); txt(note, 240, 224, GOLD, 8, 1)
	if fade > 0: rect(0, 0, 480, 270, Color(0.012, 0.008, 0.04, ceilf(fade * 8) / 8))
func _tavern() -> void:
	if zoom > 0 and zh >= 0:
		var b: Array = J.hbox[O[zh]]; var k := 1 + floorf(zoom * 8) / 8 * 1.6; var c := Vector2(b[0] + b[2], b[1] + b[3]) / 2
		ui.draw_set_transform(Vector2(240, 135) + k * (Vector2(-240, -135) + (Vector2(240, 135) - c) * zoom), 0, Vector2(k, k))
	bg("tavern")
	if cat_on and zoom == 0 and not spin.is_empty():   # кот крутится на месте и подпрыгивает в такт (кадры оборота: исходники/maxwell_spin.py)
		var r := cat_rect(); var n: int = int(spin.n); var w: float = spin.w; var h: float = spin.h
		ui.draw_texture_rect(main.tex("tv_cat_bg"), r, false)
		var f := int(cat_t * 14.0) % n; var hop := roundf(absf(sin(cat_t * PI * 2.1)) * 3.0)
		var at := (r.position + Vector2(r.size.x * 0.5, r.size.y) - Vector2(spin.fx, spin.fy) * 0.5 - Vector2(0, hop)).round()
		ui.draw_texture_rect_region(main.tex("tv_cat_spin"), Rect2(at, Vector2(w, h) * 0.5), Rect2(f * w, 0, w, h))
	for k in sel(): outline(O.find(k), Color(col(k), 0.75))
	if hov >= 0: outline(hov, Color("ffe274"))
	if zoom == 0:
		for k in sel():
			var b: Array = J.hbox[k]; var x := roundf((b[0] + b[2]) / 2.0); var y: float = b[1] - 9
			for i in 4: rect(x - 3 + i, y + i, 7 - 2 * i, 1, col(k))
	if hov >= 0 and zoom == 0:
		var k: String = O[hov]; var b: Array = J.hbox[k]; var nm: String = Story.NAMES[k].to_upper(); var who: String = Story.WHO[k]
		var w := maxf(tw(nm), tw(who)) + 14; var x := clampf(roundf((b[0] + b[2] - w) / 2), 3, 477 - w); var y := maxf(3, b[1] - 42)
		rect(x - 1, y - 1, w + 2, 28, INK); rect(x, y, w, 26, Color("16121e")); frame(Rect2(x, y, w, 26), col(k)); txt(nm, x + w / 2, y + 3, GOLD, 8, 1); txt(who, x + w / 2, y + 13, PAPER, 8, 1)
	ui.draw_set_transform(Vector2.ZERO, 0, Vector2.ONE)
	if zoom > 0: return
	if sel().size() == main.PARTY: btn(R_GO, "ENTER  В ПУТЬ", R_GO.has_point(mp), GOLD)
	else: txt("Кто ещё пойдёт с вами?" if sel().size() > 0 else "Кто пойдёт искать герцога?", 240, 249, PAPER, 8, 1)
	party(10, 252)
func panel(x: float, w: float) -> void:
	rect(x, 52, w, 186, Color(0.04, 0.027, 0.067, 0.62)); rect(x, 52, w, 1, Color("54452f")); rect(x, 237, w, 1, Color("54452f"))
func bar(lab: String, val: String, k: float, x: float, y: float, w: float, right: bool, c: Color) -> void:
	var X := x + 132 - w if right else x
	txt(lab, x + 132 if right else x, y, DIM, 8, 2 if right else 0); txt(val, X if right else X + w, y, PAPER, 8, 0 if right else 2)
	rect(X - 1, y + 12, w + 2, 9, INK); rect(X, y + 13, w, 7, Color("2c283c")); var n := roundf((w - 2) * minf(1, k) * bars)
	var bx := X + w - 1 - n if right else X + 1
	rect(bx, y + 14, n, 5, c); rect(bx, y + 14, n, 1, Color(1, 1, 1, 0.35))
	for i in range(1, 10): rect(X + roundf(i * w / 10), y + 13, 1, 7, INK)
func arrow(x: float, y: float, d: int, on: bool) -> void:
	for o in [[2, INK], [0, Color("ffe274") if on else GOLD]]:
		for i in range(-16, 17): rect(x + d * roundf(absf(i) * 0.72) - 2 - o[0] / 2.0, y + i - o[0] / 2.0, 5 + o[0], 1 + o[0], o[1])
	for i in range(-16, 1): rect(x + d * roundf(absf(i) * 0.72) - 2, y + i, 1, 1, Color("fff0a8"))
func keycap(ch: String, x: float, y: float, on: bool) -> void:
	rect(x - 1, y - 1, 15, 15, INK); rect(x, y, 13, 13, Color("8d4f22") if on else Color("323347")); rect(x, y, 13, 10, Color("c98a33") if on else Color("4d5066")); rect(x, y, 13, 1, Color("fff0a8") if on else Color("9aa6b4"))
	txt(ch, x + 6.5, y + 1, Color("fff0b4"), 8, 1)
func _hero() -> void:
	var k: String = O[cur]; var c: Dictionary = main.C[k]; var hc: Color = c.c
	bg(k, slide)
	if slide != 0: bg(O[(cur + (7 if slide > 0 else 1)) % 8], slide - signf(slide) * 480)
	txt(Story.NAMES[k].to_upper(), 12, 4, GOLD, 24); txt("%s. %s" % [Story.WHO[k], TAG[k]], 13, 37, hc)
	panel(8, 140); panel(332, 140)
	var avg: float = c.n * (c.d + 1) / 2.0 + c.b
	bar("ЖЕРТВЫ", "0", 0, 12, 58, 132, false, Color("c8323c"))
	bar("ЗДОРОВЬЕ", str(c.hp), c.hp / 70.0, 12, 88, 132, false, hc); bar("ЗАЩИТА", str(c.ac), c.ac / 20.0, 12, 118, 132, false, hc)
	bar("УРОН", "%dк%d+%d" % [c.n, c.d, c.b], avg / 11.0, 12, 148, 132, false, hc); bar("ТОЧНОСТЬ", "+%d" % c.atk, c.atk / 8.0, 12, 178, 132, false, hc)
	bar("СКОРОСТЬ", "%.1f в сек" % (1.0 / c.cd), 0.28 / c.cd, 12, 208, 132, false, hc)
	bar("УБЕЖДЕНИЕ", ("+%d" if c.cha else "%d") % c.cha, c.cha / 6.0, 336, 58, 132, true, Color("e0a2ff")); bar("ЛОВКОСТЬ РУК", ("+%d" if c.dex else "%d") % c.dex, c.dex / 6.0, 336, 88, 132, true, Color("e0a2ff"))
	txt("НАВЫКИ", 468, 124, GOLD, 8, 2)
	for i in 2:
		var y := 138 + i * 40; rect(340, y, 128, 32, Color("16121e")); frame(Rect2(340, y, 128, 32), hc)
		txt("Q" if i else "K", 346, y + 4, DIM); txt(Story.SKILLS[k][i], 462, y + 4, PAPER, 8, 2); txt("откроется в пути" if i else "есть сразу", 462, y + 17, DIM, 8, 2)
	var b := roundf(sin(t * 4)); arrow(155 - b, 124, 1, R_L.has_point(mp)); arrow(324 + b, 124, -1, R_R.has_point(mp)); keycap("A", 156, 154, R_L.has_point(mp)); keycap("D", 311, 154, R_R.has_point(mp))
	var m := R_MENU.has_point(mp); rect(447, 7, 26, 20, INK); rect(448, 8, 24, 18, Color("5c3a26") if m else Color("30201c")); frame(R_MENU, Color("ffe274") if m else GOLD)
	for i in 3: rect(453, 12 + i * 4, 14, 2, Color("fff0b4") if m else PAPER)
	var on := sel().has(k)
	btn(R_TAKE, "E  УБРАТЬ" if on else ("E  ВЗЯТЬ В ОТРЯД" if sel().size() < main.PARTY else "ОТРЯД СОБРАН"), R_TAKE.has_point(mp), hc if on else GOLD)
	party(10, 252)
	for i in 8: rect(400 + i * 9, 256, 6, 3, GOLD if i == cur else (col(O[i]) if sel().has(O[i]) else Color("54452f")))
