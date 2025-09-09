@tool
extends Node3D

func _ready() -> void:
	visible = Engine.is_editor_hint()
