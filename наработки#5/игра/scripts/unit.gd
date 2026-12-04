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
var ti := 0.0
var tele := 0.0
var dieT := 0.0
# статы по rules.gd: уровень, попадание, модификатор, число костей, кость, СЛ, спас, радиус и кд основной атаки
var lvl := 1
var hit := 5
var mm := 3
var nd := 1
var die := 6
var dc := 13
var sv := 2
var rng := 24.0
var acd := 1.0
var proj := ""
# состояния от натуральных 20/1 (секунды) и защита от частых баффов в реалтайме
var insp := 0.0
var expo := 0.0
var coll := 0.0
var natcd := 0.0
var dcd := 0.0
var cd2 := 0.0
var xp_given := false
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
	at += dt; attack_t = maxf(0, attack_t - dt); flash = maxf(0, flash - dt * 5); cd = maxf(0, cd - dt); stun = maxf(0, stun - dt); inv = maxf(0, inv - dt); rage = maxf(0, rage - dt); mark = maxf(0, mark - dt); tele = maxf(0, tele - dt); insp = maxf(0, insp - dt); expo = maxf(0, expo - dt); coll = maxf(0, coll - dt); natcd = maxf(0, natcd - dt); dcd = maxf(0, dcd - dt); cd2 = maxf(0, cd2 - dt)
	for i in 2: cds[i] = maxf(0, cds[i] - dt)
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
