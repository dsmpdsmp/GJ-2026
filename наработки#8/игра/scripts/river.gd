extends Node2D
# Река на площади: анимированная рябь поверх фона (шейдер по маске воды square_water.png).

var main
var water: Sprite2D

func _ready() -> void:
	water = Sprite2D.new(); water.centered = false; water.texture = load("res://assets/square_water.png")
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/water.gdshader"); m.set_shader_parameter("sz", Vector2(water.texture.get_width(), water.texture.get_height()))
	water.material = m; add_child(water)

func _process(_dt: float) -> void:
	visible = main.state == "play" and main.room == "square"
