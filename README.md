# Kazin Fedor - 908385
## Semantic Segmentation for AI Agent in the simulated environment

This project presents the development of a semantic segmentation model designed to analyze visual data from the perspective of a simulated mobile agent navigating indoor environments. The model distinguishes between floors, walls, obstacles, and irrelevant elements using screenshots generated within a custom-built simulation created in the Godot engine. A U-Net architecture with a ResNet101 encoder was trained on a dataset of 6,786 image-mask pairs, with various data augmentation techniques applied to improve robustness. Three models were trained for 10, 30, and 50 epochs respectively, with performance evaluated using mean Intersection over Union (mIoU). This work serves as a foundation for future development of AI agents capable of using visual input for autonomous navigation in both virtual and real-world spaces.

The models are too big to be pushed to GitHub, they can be downloaded from:  
https://drive.google.com/file/d/1WhBREpV4uA6ZtfavJ-_Miks4hF2iIXWN/view?usp=sharing  
This archive needs to be unpacked into model_training folder directly.  

