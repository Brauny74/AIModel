import torch
from torch.utils.data import Dataset
import torchvision.transforms.functional as F
from torchvision import transforms
from torch.utils.data import random_split, DataLoader
import lightning as L
from dataset import RobotVisionDataset

class RobotVisionDataModule(L.LightningDataModule):
    def __init__(self, root_dir, batch_size=64, num_workers=0, split_ratio=(0.8, 0.1, 0.1)):
        super().__init__()
        self.root_dir = root_dir
        
        self.full_set = None

        self.batch_size = batch_size
        self.num_workers = num_workers
        self.split_ratio = split_ratio

        if not torch.isclose(torch.tensor(sum(split_ratio)), torch.tensor(1.0)):
            raise ValueError(f"Split ratios must sum to 1.0, got sum={sum(split_ratio)}")

    def setup(self, stage=None):
        
        transform = transforms.Compose([
            transforms.ToTensor(),  # Converts image to tensor in [0, 1]
            transforms.Resize((128, 128)),
            transforms.Grayscale(3), # Optional, experiment with and without!
        ])

        self.full_set = RobotVisionDataset(self.root_dir,transform=transform,target_transform=transform)
        
        dataset_len = len(self.full_set)

        train_len = int(self.split_ratio[0] * dataset_len)
        val_len = int(self.split_ratio[1] * dataset_len)
        test_len = dataset_len - train_len - val_len

        self.train_set, self.val_set, self.test_set = random_split(
            self.full_set, [train_len, val_len, test_len]
        )

    def train_dataloader(self):
        return DataLoader(self.train_set, batch_size=self.batch_size, shuffle=True, num_workers=self.num_workers)

    def val_dataloader(self):
        return DataLoader(self.val_set, batch_size=self.batch_size, shuffle=False, num_workers=self.num_workers)

    def test_dataloader(self):
        return DataLoader(self.test_set, batch_size=self.batch_size, shuffle=False, num_workers=self.num_workers)