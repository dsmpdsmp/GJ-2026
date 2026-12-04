extends Node2D
## Боец на изометрической карте. p - координаты на полу.
var inf := false
var main
var key := ""
var team := 0
var p := Vector2.ZERO
var face := Vector2(1, 0)
var hp := 10.0
var maxhp := 10.0
var spd := 70.0
var cd := 0.0
var cds := [0.0, 0.0]
var mem := 0
var down := false
var dead := false
var boss := false
var anim := "idle"
var at := 0.0
var attack_t := 0.0
var flash := 0.0
var stun := 0.0
var inv := 0.0
var dash := 0.0
var dashv := Vector2.ZERO
var kb := Vector2.ZERO
var rage := 0.0
var mark := 0.0
var poison := 0.0   # яд от Склянки тихой смерти
var pois_t := 0.0
var shield := 0.0   # щит от Серпа жатвы
var art_n := 0       # счётчик ударов для артефактов
var art_last = null  # последняя цель (Склянка)
var life := -1.0
var path: Array = []
var path_t := 0.0
var moving := false
var hero := false
var sleep := false
var ac := 10
var ghost := false
var wait := false
var patrol: Array = []
var pi := 0
var chase := Callable()
var grp := -1          # отряд культистов: жрец и 2-4 подчинённых
var st := ""           # тактика: circle, strike, back, mend
var st_t := 0.0
var slot_a := 0.0
var heal_cd := 0.0
var dash_cd := 0.0
var lvl := 1           # уровень бойца: от него попадание, кости урона и модификатор (баланс_игры.md)
var react := 0.0       # задержка реакции культиста
var near_t := 0.0
var regen_t := 0.0      # зелье регенерации: осталось секунд
var swift_t := 0.0      # зелье стремительности или маны
var ti := 0.0
var tele := 0.0
var dieT := 0.0
var wet := false   # стоит в луже (для брызг при входе)
var spr: Sprite2D
var mat: ShaderMaterial

func setup(m, k: String, t: int, pos: Vector2, o := {}) -> void:
	main = m; key = k; team = t; p = pos
	for q in o: set(q, o[q])
	maxhp = hp
	spr = Sprite2D.new()
	spr.texture = main.tex(k); spr.hframes = 15; spr.vframes = 4; spr.centered = false
	mat = ShaderMaterial.new(); mat.shader = main.unit_shader; spr.material = mat
	add_child(spr); tick(0.0)

func play_attack() -> void:
	attack_t = 0.3; at = 0.0

func tick(dt: float) -> void:
	at += dt; attack_t = maxf(0, attack_t - dt); flash = maxf(0, flash - dt * 5); var fast := 1.0 / 0.6 if swift_t > 0 else 1.0; cd = maxf(0, cd - dt * fast); stun = maxf(0, stun - dt); inv = maxf(0, inv - dt); rage = maxf(0, rage - dt); mark = maxf(0, mark - dt); tele = maxf(0, tele - dt); st_t = maxf(0, st_t - dt); heal_cd = maxf(0, heal_cd - dt); dash_cd = maxf(0, dash_cd - dt * fast); swift_t = maxf(0, swift_t - dt); react = maxf(0, react - dt)
	cds[0] = maxf(0, cds[0] - dt * fast); cds[1] = maxf(0, cds[1] - dt)   # зелье ускоряет всё, кроме навыка на Q
	if regen_t > 0:   # регенерация разгоняется: от 0,5% до 4% здоровья в секунду за 30 секунд
		if not down and not dead: hp = minf(maxhp, hp + maxhp * (0.005 + 0.035 * (1.0 - regen_t / 30.0)) * dt)
		regen_t = maxf(0, regen_t - dt)
	var row := 0
	if absf(face.x) >= absf(face.y): row = 0 if face.x > 0 else 2
	else: row = 1 if face.y > 0 else 3
	var fr := 0
	if attack_t > 0: fr = 10 + mini(4, int((0.3 - attack_t) / 0.06))
	elif moving: fr = 4 + int(at * 10) % 6
	else: fr = int(at * 4) % 4
	spr.frame = row * 15 + fr
	position = main.w2s(p).round()
	if down or dead:
		spr.rotation = lerpf(spr.rotation, PI / 2, minf(1, dt * 12)); spr.position = Vector2(36, -38)
	else:
		spr.rotation = 0; spr.position = Vector2(-56, -88) if boss else Vector2(-36, -58)
	if dead:
		dieT += dt; modulate.a = clampf(1.0 - dieT * 2, 0.2, 1)
	mat.set_shader_parameter("feet", position)
	mat.set_shader_parameter("feet_d", (p.x + p.y) * 0.61237)
	var l = main.light_at(p)
	mat.set_shader_parameter("light", Vector3(l.r, l.g, l.b))
	mat.set_shader_parameter("flash", flash)
	var tc := Color(0, 0, 0, 0)
	if rage > 0: tc = Color(0.9, 0.1, 0.05, 0.25)
	elif mark > 0: tc = Color(0.3, 0.9, 0.3, 0.2)
	elif tele > 0: tc = Color(1, 0.2, 0.1, 0.35)
	elif life > 0: tc = Color(0.2, 0.9, 0.4, 0.3)
	mat.set_shader_parameter("tint", tc)
