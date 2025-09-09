@tool
extends EditorScript


var model_path : String = "res://models/Objects_Interior(Village)_Demo/"
var output_path : String = "res://scenes/interior_village/"
const SHADER = preload("res://shaders/two_cameras_shader.gdshader")

func get_all_child_meshes(root: Node) -> Array[MeshInstance3D]:
	var res : Array[MeshInstance3D]
	for child in root.get_children():
		if child is MeshInstance3D:
			res.append(child)
		res.append_array(get_all_child_meshes(child))
	return res


func get_mask_color_for_scene(scene_name: String) -> Color:
	if scene_name.contains("wall"):
		return Color.BLUE
	if scene_name.contains("floor"):
		return Color.GREEN
	return Color.RED


func try_make_model_scene(file_name : String):
	if file_name.ends_with(".glb") or file_name.ends_with(".gltf"):
		var obj_res := load(model_path + file_name)
		var scene_name := file_name.get_slice(".", 0)
		var scene_tree : Node = obj_res.instantiate()
		var sb = StaticBody3D.new()
		scene_tree.add_child(sb)
		sb.owner = scene_tree
		if is_instance_valid(scene_tree):
			var meshes := get_all_child_meshes(scene_tree)
			for mesh in meshes:
				mesh.set_layer_mask_value(1, true)
				mesh.set_layer_mask_value(2, true)
				for i in range(3, 21):
					mesh.set_layer_mask_value(i, false)
				var albedo = Color.WHITE
				var alb_text = null
				var rough = 1.0
				var rough_text = null
				var metal = 0.0
				var metal_text = null
				var i = 0
				var mat : StandardMaterial3D = mesh.get_active_material(i)
				var mask : Color = get_mask_color_for_scene(scene_name)
				while mat != null:
					albedo = mat.albedo_color
					alb_text = mat.albedo_texture
					rough = mat.roughness
					rough_text = mat.roughness_texture
					metal = mat.metallic
					metal_text = mat.metallic_texture
					var shader_mat = ShaderMaterial.new()
					shader_mat.shader = SHADER
					mesh.set_surface_override_material(i, shader_mat)
					mesh.get_surface_override_material(i).set_shader_parameter("mask_color", mask)
					mesh.get_surface_override_material(i).set_shader_parameter("albedo", albedo)
					mesh.get_surface_override_material(i).set_shader_parameter("texture_albedo", alb_text)
					mesh.get_surface_override_material(i).set_shader_parameter("roughness", rough)
					mesh.get_surface_override_material(i).set_shader_parameter("texture_roughness", rough_text)
					mesh.get_surface_override_material(i).set_shader_parameter("metallic", metal)
					mesh.get_surface_override_material(i).set_shader_parameter("texture_metallic", metal_text)
					mesh.get_surface_override_material(i).set_shader_parameter("uv1_scale", Vector3.ONE)					
					i += 1
					mat = mesh.get_active_material(i)
				var collider = CollisionShape3D.new()
				collider.shape = BoxShape3D.new()
				collider.shape.set_size(mesh.get_aabb().size)
				sb.add_child(collider)
				collider.owner = scene_tree
				collider.position = Vector3.ZERO#(mesh.position + (mesh.get_aabb().size / 2)) #* Vector3(0, 1, 1)
		var packed_scene = PackedScene.new()
		packed_scene.pack(scene_tree)
		ResourceSaver.save(packed_scene, output_path+scene_name+".tscn")
		print(output_path+scene_name+".tscn done!")
		

func _run() -> void:
	var dir = DirAccess.open(model_path)
	if dir:
		dir.list_dir_begin()
		var file_name = dir.get_next()
		while file_name != "":
			if dir.current_is_dir():
				print("Found directory: " + file_name)
			else:
				try_make_model_scene(file_name)
			file_name = dir.get_next()
	else:
		print("An error occurred when trying to access the path.")
