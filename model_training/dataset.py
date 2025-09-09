import os
import torch
import numpy as np
from PIL import Image
from torch.utils.data import Dataset
import albumentations as A
from albumentations.pytorch import ToTensorV2
from conf import COLOR_MAP

def rgb_to_class(mask_rgb, color_map):
    height, width, _ = mask_rgb.shape
    mask_class = np.zeros((height, width), dtype=np.uint8)

    for rgb, class_idx in color_map.items():
        match = np.all(mask_rgb == rgb, axis=-1)
        mask_class[match] = class_idx

    return mask_class

class RobotVisionDataset(Dataset):
    def __init__(self, root_dir, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.image_files = sorted([
            f for f in os.listdir(root_dir)
            if f.endswith(".png") and not f.endswith("_mask.png")
        ])

    def __len__(self):
        return len(self.image_files)

    def __getitem__(self, idx):
        img_filename = self.image_files[idx]
        img_path = os.path.join(self.root_dir, img_filename)

        base_name = img_filename.split(".")[0]  # e.g., "00001"
        mask_filename = f"{base_name}_mask.png"
        mask_path = os.path.join(self.root_dir, mask_filename)
        
        image = np.array(Image.open(img_path).convert("RGB"))
        mask_rgb = np.array(Image.open(mask_path).convert("RGB"))
        mask = rgb_to_class(mask_rgb, COLOR_MAP)

        if self.transform:
            augmented = self.transform(image=image, mask=mask)
            image = augmented["image"]
            mask = augmented["mask"]

        return image, mask.long()
    
    def _get_samples_indices(self, idx):
        a = []
        for i in range(0, len(self.image_files), 10):
            a.append(i)
        return a
    
    def get_samples(self, idx):
        return [self[i] for i in self._get_samples_indices(idx)]
