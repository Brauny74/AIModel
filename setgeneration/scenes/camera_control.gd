extends Node3D

class_name CamerasControl

@onready var albedo_camera : Camera3D = $Camera3D_World
@onready var mask_camera : Camera3D = $Camera3D_Mask

var photo_number = 0

func switch_mode(is_new_mode_mask: bool = true):
	if is_new_mode_mask:
		albedo_camera.current = false
		mask_camera.current =  true
	else:
		mask_camera.current = false
		albedo_camera.current = true 

func save_camera_view():
	albedo_camera.current = true 
	await RenderingServer.frame_post_draw
	if photo_number % 10 == 0:
		albedo_camera.get_viewport().get_texture().get_image().save_png("C:/Users/kazin/Documents/Study/Image and Video/data_set/test_pics/" + str(photo_number) + ".png")
	else:
		albedo_camera.get_viewport().get_texture().get_image().save_png("C:/Users/kazin/Documents/Study/Image and Video/data_set/test_pics/" + str(photo_number) + ".png")
	mask_camera.current =  true
	await RenderingServer.frame_post_draw
	if photo_number % 10 == 0:
		albedo_camera.get_viewport().get_texture().get_image().save_png("C:/Users/kazin/Documents/Study/Image and Video/data_set/test_pics/" + str(photo_number) + "_mask.png")
	else:
		albedo_camera.get_viewport().get_texture().get_image().save_png("C:/Users/kazin/Documents/Study/Image and Video/data_set/test_pics/" + str(photo_number) + "_mask.png")
	photo_number += 1
	albedo_camera.current = true
