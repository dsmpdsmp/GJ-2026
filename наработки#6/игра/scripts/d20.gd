extends RefCounted
## Пиксельный д20 для хотбара: икосаэдр гранью к игроку. При повышении уровня крутится и встаёт на новое число.
const N := 39           # сторона картинки, центр в точке 19
const C := 19
const R := 18.5
const KS := 0.5         # размер чисел на гранях
const TIME := 1.6
const TURNS := 3.0
const DIGITS := ["111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001", "111100111001111", "111100111101111", "111001010010010", "111101111101111", "111101111001111"]
const PAL := ["3d2a6b", "5b3d94", "7a55b8"]   # крайние грани, соседние, передняя
const LINE := Color("0d0912")
# числа вокруг передней грани в покое: направление от центра (градусы, вверх = 90), сначала соседние грани, потом крайние
const NEAR := {150: 2, 30: 14, 270: 8}
const FAR := {112: 18, 68: 4, 188: 12, 352: 6, 232: 10, 308: 16}
var tex: ImageTexture
var value := 1          # число на кубике
var target := 1
var t := -1.0           # < 0 - покой
var glow := 0.0         # вспышка после остановки
var nums: Array = []    # видимые числа: {s, p, a, k, front}
var img: Image
var vs: Array = []
var fs: Array = []
var ns: Array = []      # нормали граней
var ups: Array = []     # где у числа верх
var ids: Array = []     # числа граней
var axis := Vector3(0.78, 0.6, 0.18).normalized()
var last := -1

func _init() -> void:
	var g := (1.0 + sqrt(5.0)) / 2.0; var raw: Array = []
	for a in [-1.0, 1.0]:
		for b in [-g, g]: raw.append(Vector3(0, a, b).normalized()); raw.append(Vector3(a, b, 0).normalized()); raw.append(Vector3(b, 0, a).normalized())
	for i in 12:
		for j in range(i + 1, 12):
			for k in range(j + 1, 12):
				if raw[i].distance_to(raw[j]) < 1.1 and raw[j].distance_to(raw[k]) < 1.1 and raw[i].distance_to(raw[k]) < 1.1: fs.append([i, j, k])
	# покой: грань 0 смотрит на игрока, вершиной вверх
	var z: Vector3 = (raw[fs[0][0]] + raw[fs[0][1]] + raw[fs[0][2]]).normalized()
	var y: Vector3 = (raw[fs[0][0]] - z * raw[fs[0][0]].dot(z)).normalized(); var base := Basis(y.cross(z), y, z).transposed()
	vs = raw.map(func(v): return base * v)
	var odd := 1
	for i in fs.size():
		var c: Vector3 = (vs[fs[i][0]] + vs[fs[i][1]] + vs[fs[i][2]]) / 3.0; var n := c.normalized(); ns.append(n)
		ups.append(Vector3.UP if i == 0 else (n * n.z - Vector3(0, 0, 1)).normalized())
		if i == 0: ids.append(20)
		elif n.z > 0.01:
			var d: Dictionary = NEAR if n.z > 0.6 else FAR; var deg := rad_to_deg(atan2(n.y, n.x)); var best = null
			for q in d:
				if best == null or absf(angle_difference(deg_to_rad(q), deg_to_rad(deg))) < absf(angle_difference(deg_to_rad(best), deg_to_rad(deg))): best = q
			ids.append(d[best])
		else: ids.append(odd); odd += 2
	img = Image.create(N, N, false, Image.FORMAT_RGBA8); tex = ImageTexture.create_from_image(img); set_value(1)
func set_value(v: int) -> void: value = v; target = v; t = -1.0; glow = 0.0; _render(Basis.IDENTITY)
func roll_to(v: int) -> void: target = v; t = 0.0
func rolling() -> bool: return t >= 0
func step(dt: float) -> String:   # "tick" - перекат через грань, "stop" - остановка
	glow = maxf(0, glow - dt * 1.1)
	if t < 0: return ""
	var was := last; t += dt
	if t >= TIME: set_value(target); glow = 1.0; return "stop"
	_render(Basis(axis, -TAU * TURNS * pow(1.0 - t / TIME, 2.2)))
	return "tick" if last != was else ""
func num(i: int) -> int:   # грань 0 несёт уровень; такое же число на другой грани заменено на 20
	var cur := value if t < 0.3 else target
	return cur if i == 0 else (20 if ids[i] == cur else ids[i])
func _render(b: Basis) -> void:
	img.fill(Color(0, 0, 0, 0)); nums = []; var edges := {}; var best := 0.0
	var q: Array = vs.map(func(v): return b * v); var pr: Array = q.map(func(v): return Vector2(C + v.x * R, C - v.y * R))
	for i in fs.size():
		var n: Vector3 = b * ns[i]; var f: Array = fs[i]
		if n.z < 0.03: continue
		_tri(f.map(func(k): return pr[k] + Vector2(0.5, 0.5)), Color(PAL[0]).lerp(Color(PAL[1]), clampf((n.z - 0.33) / 0.41, 0, 1)) if n.z < 0.745 else Color(PAL[1]).lerp(Color(PAL[2]), (n.z - 0.745) / 0.255))
		for e in 3: edges[[mini(f[e], f[(e + 1) % 3]), maxi(f[e], f[(e + 1) % 3])]] = true
		if n.z < 0.2: continue
		var u: Vector3 = b * ups[i]; var c: Vector3 = (q[f[0]] + q[f[1]] + q[f[2]]) / 3.0
		nums.append({"i": i, "s": str(num(i)), "p": Vector2(c.x, -c.y) * R, "a": atan2(u.x, u.y), "z": n.z, "front": false,
			"k": KS * (lerpf(0.75, 1.25, clampf((n.z - 0.33) / 0.41, 0, 1)) if n.z < 0.745 else lerpf(1.25, 2.0, (n.z - 0.745) / 0.255))})
		if n.z > best: best = n.z; last = i
	for x in nums: x.front = x.i == last
	for e in edges: _line(pr[e[0]], pr[e[1]])
	tex.update(img)
func _tri(s: Array, c: Color) -> void:
	var lo: Vector2 = s[0].min(s[1]).min(s[2]).floor(); var hi: Vector2 = s[0].max(s[1]).max(s[2]).ceil()
	for y in range(maxi(0, int(lo.y)), mini(N, int(hi.y) + 1)):
		for x in range(maxi(0, int(lo.x)), mini(N, int(hi.x) + 1)):
			var p := Vector2(x + 0.5, y + 0.5); var a: float = (s[1] - s[0]).cross(p - s[0]); var b: float = (s[2] - s[1]).cross(p - s[1]); var d: float = (s[0] - s[2]).cross(p - s[2])
			if (a >= 0 and b >= 0 and d >= 0) or (a <= 0 and b <= 0 and d <= 0): img.set_pixel(x, y, c)
func _line(a: Vector2, b: Vector2) -> void:
	var n := maxi(1, int(ceilf(maxf(absf(a.x - b.x), absf(a.y - b.y)))))
	for i in n + 1:
		var q := a.lerp(b, float(i) / n); img.set_pixel(clampi(C + int(signf(q.x - C) * roundf(absf(q.x - C))), 0, N - 1), clampi(int(roundf(q.y)), 0, N - 1), LINE)
