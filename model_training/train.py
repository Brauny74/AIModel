import os
import torch
from torch.utils.data import DataLoader, random_split
import torch.nn as nn
import numpy as np
import albumentations as A
from albumentations.pytorch import ToTensorV2
from torchvision import utils
import matplotlib.pyplot as plt
import torchvision.transforms.functional as F
import segmentation_models_pytorch as smp

from dataset import RobotVisionDataset

from conf import CLASS_COLORS
from conf import PIC_SIZE

chosen_model = 0
epochs_num = 0

file_name = "simulation_agent_segmentation_{model}_{encoder}_{epochs}.pth"

def menu():
    global chosen_model, epochs_num
    print("Choose base model:")
    print("[1] - UNet\n[2] - LinkNet\n[0] - Quit\n")
    choice = int(input("> "))
    if choice == 1 or choice == 2:
        chosen_model = choice
    else:
        quit()
    print("Enter for how many epochs to train:")
    epochs_num = int(input("> "))


def mask_to_rgb(mask, class_colors):
    if torch.is_tensor(mask):
        mask = mask.cpu().numpy()
    h, w = mask.shape
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    for class_idx, color in class_colors.items():
        rgb[mask == class_idx] = color
    return rgb

def display_image_and_mask(image, mask, class_colors, title=None):
    if mask.ndim == 3:
        mask = mask.squeeze(0)
    image = image.clone().detach()
    if image.dtype == torch.uint8:
        image = image.float() / 255.0

    image_np = image.permute(1, 2, 0).cpu().numpy()  # [3, H, W] → [H, W, 3]
    mask_rgb = mask_to_rgb(mask, class_colors)

    plt.figure(figsize=(10, 5))
    if title:
        plt.suptitle(title, fontsize=16)

    plt.subplot(1, 2, 1)
    plt.imshow(image_np)
    plt.title("Image")
    plt.axis("off")

    plt.subplot(1, 2, 2)
    plt.imshow(mask_rgb)
    plt.title("Segmentation Mask")
    plt.axis("off")

    plt.tight_layout()
    plt.show()

transform = A.Compose([
    A.Resize(PIC_SIZE[0], PIC_SIZE[1]),
    A.Normalize(),
    ToTensorV2(),
])

train_transform = A.Compose([
    A.Resize(PIC_SIZE[0], PIC_SIZE[1]),
    A.ShiftScaleRotate(p=0.5, shift_limit=0.1, scale_limit=0.1, rotate_limit=15),
    A.ColorJitter(p=0.5),
    A.Normalize(),
    ToTensorV2(),
])

menu()

dataset = RobotVisionDataset('.\\dataset\\resized_set\\', train_transform)

image, mask = dataset[0]
print(np.unique(mask.numpy()))

train_size = int(0.8 * len(dataset))
val_size = len(dataset) - train_size
train_dataset, val_dataset = random_split(dataset, [train_size, val_size])

train_loader = DataLoader(train_dataset, batch_size=8, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=8)

if chosen_model == 1:
    file_name = file_name.format(model="unet", encoder="resnet101", epochs=epochs_num)
    model = smp.Unet(
        encoder_name='resnet101',
        encoder_weights='imagenet',
        in_channels=3,
        classes=4
    )
elif chosen_model == 2:
    file_name = file_name.format(model="linknet", encoder="resnet34", epochs=epochs_num)
    model = smp.Linknet(
        encoder_name="resnet34",
        encoder_weights='imagenet',
        in_channels=3,
        classes=4
    )

loss_fn = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)

if torch.cuda.is_available():
    print("CUDA available")

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device)

print(PIC_SIZE[0], PIC_SIZE[1])

for epoch in range(epochs_num):
    model.train()
    total_loss = 0
    k = 0
    for images, masks in train_loader:
        k += 1
        print(f'\rEpoch done: {round((k / len(train_loader))*100, 4)} %', end='', flush=True)
        images, masks = images.to(device), masks.to(device)

        outputs = model(images)
        loss = loss_fn(outputs, masks)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    print(f"\nEpoch {epoch+1}, Loss: {total_loss:.4f}")
    #if the loss is too low, stop training to avoid overfitting
    if total_loss < 10.0:
        break

def calculate_iou(preds, labels, num_classes):
    preds = torch.argmax(preds, dim=1)
    ious = []
    for cls in range(num_classes):
        pred_inds = (preds == cls)
        label_inds = (labels == cls)
        intersection = (pred_inds & label_inds).sum().float()
        union = (pred_inds | label_inds).sum().float()
        if union == 0:
            ious.append(torch.tensor(1.0))  #ignore empty class
        else:
            ious.append(intersection / union)
    return torch.mean(torch.stack(ious))

model.eval()
with torch.no_grad():
    for images, masks in val_loader:
        images, masks = images.to(device), masks.to(device)
        outputs = model(images)
        iou = calculate_iou(outputs, masks, num_classes=4)
        print(f"Validation mIoU: {iou:.4f}")

torch.save(model.state_dict(), file_name)