from PIL import Image
import numpy as np
import os

#calculate mIoU for two pictures
def compare_images(img_path1, img_path2):
    # Load images
    img1 = Image.open(img_path1).convert("RGB")
    img2 = Image.open(img_path2).convert("RGB")
    
    # Ensure same size
    if img1.size != img2.size:
        print("Resizing second image to match first...")
        img2 = img2.resize(img1.size)
    
    # Convert to NumPy arrays
    arr1 = np.array(img1)
    arr2 = np.array(img2)
    
    # Compare pixel by pixel
    same = np.sum(np.all(arr1 == arr2, axis=-1))   # pixels where all channels match
    full = arr1.shape[0] * arr1.shape[1]

    return same / full

avg_iou = {
    '_linknet': 0,
    '_unet_10': 0,
    '_unet_30': 0,
    '_unet_50': 0
}
num_pic = 0 
input_folder = "comp_set"
for picture in os.listdir(input_folder):
        if picture.lower().endswith('.png') and not '_' in picture:
            print(picture)
            pic_name = picture.split('.')[0]
            og_mask = pic_name + '_mask.png'
            og_mask_path = os.path.join(input_folder, og_mask)
            num_pic += 1
            for gen_mask in ['_linknet', '_unet_10', '_unet_30', '_unet_50']:
                mask_name = pic_name + gen_mask + '.png'                
                mask_path = os.path.join(input_folder, mask_name)
                c = compare_images(og_mask_path, mask_path)
                avg_iou[gen_mask] += c
                print(mask_name, c)

for gen_mask in ['_linknet', '_unet_10', '_unet_30', '_unet_50']:
     avg_iou[gen_mask] /= num_pic
     print(f"Average IOU for {gen_mask}", avg_iou[gen_mask])


    
    