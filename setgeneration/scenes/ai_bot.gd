extends CharacterBody3D

@onready var nav_agent : NavigationAgent3D = $NavigationAgent3D
@onready var cameras_control : CamerasControl = $Cameras
var moving : bool
var path : Array[Node3D]
var current_point : int

@export var speed : float = 1.0
@export var path_node : Node3D

func _ready():
	var path_nodes = path_node.get_children()
	for path_node in path_nodes:
		if path_node is Node3D:
			path.append(path_node)
	current_point = 0
	nav_agent.target_position = path[current_point].global_position
	moving = true


func turn_to(pos: Vector3):
	var target = pos
	target.y = global_position.y
	look_at(target, Vector3.UP, true)


func stop_and_save_camera_view():
	velocity = Vector3.ZERO
	moving = false
	await cameras_control.save_camera_view()
	moving = true


func _physics_process(delta: float) -> void:
	if NavigationServer3D.map_get_iteration_id(nav_agent.get_navigation_map()) == 0:
		return
	if nav_agent.is_navigation_finished():
		return
	if moving:
		var next_pos : Vector3 = nav_agent.get_next_path_position()		
		var new_velocity = global_position.direction_to(next_pos) * speed
		look_at(next_pos, Vector3(0, 1, 0), true)
		#turn_to(global_position.direction_to(nav_agent.target_position))
		if nav_agent.avoidance_enabled:
			nav_agent.set_velocity(new_velocity)
		else:
			_on_navigation_agent_3d_velocity_computed(new_velocity)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey:
		if event.pressed and event.keycode == KEY_SPACE:
			await stop_and_save_camera_view()


func _on_timer_timeout() -> void:
	stop_and_save_camera_view()


func _on_navigation_agent_3d_velocity_computed(safe_velocity: Vector3) -> void:
	velocity = safe_velocity
	move_and_slide()


func _on_navigation_agent_3d_navigation_finished() -> void:
	if current_point == 0:
		$AudioStreamPlayer.play()
	current_point += 1
	if current_point >= path.size():
		current_point = 0
	nav_agent.target_position = path[current_point].global_position
	nav_agent.get_next_path_position()
	print(current_point)
