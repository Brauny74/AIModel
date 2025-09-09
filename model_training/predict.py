from torchvision import transforms
from PIL import Image
import torch
import segmentation_models_pytorch as smp
from PIL import Image
import numpy as np
from conf import COLOR_MAP
from conf import CLASS_COLORS
import albumentations as A
from albumentations.pytorch import ToTensorV2
import os
from conf import PIC_SIZE

is_cuda = False
if torch.cuda.is_available():
    is_cuda = True

def predict_mask(image_path, model, color_map, device='cpu'):
    model.eval()
    model.to(device)

    # Load and preprocess the image
    image = Image.open(image_path).convert("RGB")
    transform = transforms.Compose([
        transforms.ToTensor(),  
        transforms.Resize((PIC_SIZE[0], PIC_SIZE[1])),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],  # Same as albumentations default
            std=[0.229, 0.224, 0.225]
        ),
    ])
    input_tensor = transform(image).unsqueeze(0).to(device)  # [1, 3, H, W]

    with torch.no_grad():
        output = model(input_tensor)  # shape: [1, C, H, W]
        predicted = torch.argmax(output.squeeze(0), dim=0)  # shape: [H, W]

    predicted = predicted.cpu()
    return predicted

def save_mask(mask, save_path):
    mask_np = mask.numpy().astype(np.uint8)
    Image.fromarray(mask_np).save(save_path)

def save_mask_rgb(mask, save_path, class_colors):
    if torch.is_tensor(mask):
        if mask.is_cuda:
            mask = mask.cpu()
        mask = mask.numpy()

    h, w = mask.shape
    rgb = np.zeros((h, w, 3), dtype=np.uint8)

    for class_idx, color in class_colors.items():
        rgb[mask == class_idx] = color

    img = Image.fromarray(rgb).resize((1152, 672))
    img.save(save_path)


def predict_for_all_in_folder(input_folder, model, model_path='simulation_agent_segmentation_unet_resnet101_30', device = 'cpu'):
    model.load_state_dict(torch.load(f"{model_path}.pth"))
    for filename in os.listdir(input_folder):
        if filename.lower().endswith('.png') and not 'mask' in filename.lower():
            file_path = os.path.join(input_folder, filename)
            output_path = filename.split('.')[0] + "_mask.png"
            output_path = os.path.join(input_folder, output_path)
            mask = predict_mask(file_path, model, CLASS_COLORS, device)
            save_mask_rgb(mask, output_path, CLASS_COLORS)
            print('Processed', output_path)

m_inp = input("Choose model:\n[1] - 10 eps\n[2] - 30 eps\n[3] - 50 eps\n[4] - linknet\n> ")

chosen_model = 1
if int(m_inp) == 1:
    model_path = 'simulation_agent_segmentation_unet_resnet101_10'
elif int(m_inp) == 2:
    model_path = 'simulation_agent_segmentation_unet_resnet101_30'
elif int(m_inp) == 3:
    model_path = 'simulation_agent_segmentation_unet_resnet101_50'
elif int(m_inp) == 4:
    chosen_model = 2
    model_path = "simulation_agent_segmentation_linknet_resnet34_30"
else:
    print("Incorrect input")
    quit()

if chosen_model == 1:
    model = smp.Unet(
        encoder_name="resnet101",
        encoder_weights='imagenet',
        in_channels=3,
        classes=4   
        )
elif chosen_model == 2:
    model = smp.Linknet(
        encoder_name="resnet34",
        encoder_weights='imagenet',
        in_channels=3,
        classes=4           
    )

predict_for_all_in_folder('.\\test_set\\', model, model_path, "cuda" if is_cuda else "cpu")



