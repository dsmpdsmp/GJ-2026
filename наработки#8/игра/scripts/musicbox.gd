extends Node
## Музыкальная дорожка без шва: под конец трека с начала запускается вторая копия, и они плавно меняются местами.
const XF := 4.0   # секунд перехода от конца к началу
var p: Array = []
var cur := 0
var x := -1.0     # ход перехода 0..1; меньше нуля - перехода нет

func setup(path: String) -> Node:
	var s = load(path)
	if s is AudioStreamMP3: s = s.duplicate(); s.loop = false   # повтор делаем сами, с перекрёстным переходом
	for i in 2:
		var a := AudioStreamPlayer.new(); a.bus = "Music"; a.stream = s; a.volume_db = -80; add_child(a); p.append(a)
	return self

func step(dt: float, v: float) -> void:   # v - громкость 0..1; 0 - стоп
	if v <= 0.0001:
		for a in p:
			if a.playing: a.stop()
		x = -1.0; return
	var a: AudioStreamPlayer = p[cur]; var b: AudioStreamPlayer = p[1 - cur]
	if not a.playing and x < 0: a.play()
	var L: float = a.stream.get_length()
	if x < 0 and L > XF * 3 and a.get_playback_position() > L - XF: b.play(0.0); x = 0.0
	var k := 0.0
	if x >= 0:
		x += dt / XF; k = minf(x, 1.0)
		if x >= 1.0: a.stop(); cur = 1 - cur; x = -1.0; a = p[cur]; b = p[1 - cur]; k = 0.0
	a.volume_db = linear_to_db(maxf(0.0001, v * cos(k * PI / 2)))
	b.volume_db = linear_to_db(maxf(0.0001, v * sin(k * PI / 2)))
