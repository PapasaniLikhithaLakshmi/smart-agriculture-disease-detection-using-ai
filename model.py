"""
Convolutional Neural Network (CNN) Architecture & Image Transformations for AgriDoctor AI.
Builds a multi-layer CNN for leaf disease classification with batch normalization,
dropout regularization, and adaptive pooling.
"""

import os
import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image

IMAGE_SIZE = (224, 224)

# Normalization constants based on ImageNet standard distribution
NORM_MEAN = [0.485, 0.456, 0.406]
NORM_STD = [0.229, 0.224, 0.225]


class CropDiseaseCNN(nn.Module):
    """
    Deep Convolutional Neural Network for Crop Disease Image Classification.
    Architecture:
    - Conv Block 1: Conv2D(3->32) -> BatchNorm -> ReLU -> MaxPool2D
    - Conv Block 2: Conv2D(32->64) -> BatchNorm -> ReLU -> MaxPool2D
    - Conv Block 3: Conv2D(64->128) -> BatchNorm -> ReLU -> MaxPool2D
    - Conv Block 4: Conv2D(128->256) -> BatchNorm -> ReLU -> MaxPool2D
    - Adaptive Avg Pool -> Flatten
    - Classifier: Linear(256 -> 128) -> ReLU -> Dropout(0.4) -> Linear(128 -> num_classes)
    """

    def __init__(self, num_classes=2):
        super(CropDiseaseCNN, self).__init__()

        self.features = nn.Sequential(
            # Block 1: (3, 224, 224) -> (32, 112, 112)
            nn.Conv2d(3, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),

            # Block 2: (32, 112, 112) -> (64, 56, 56)
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),

            # Block 3: (64, 56, 56) -> (128, 28, 28)
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2),

            # Block 4: (128, 28, 28) -> (256, 14, 14)
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )

        self.adaptive_pool = nn.AdaptiveAvgPool2d((1, 1))

        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(0.4),
            nn.Linear(128, num_classes)
        )

    def forward(self, x):
        x = self.features(x)
        x = self.adaptive_pool(x)
        x = self.classifier(x)
        return x


def get_inference_transforms():
    """Returns the torchvision transform pipeline for evaluating an image."""
    return transforms.Compose([
        transforms.Resize(IMAGE_SIZE),
        transforms.ToTensor(),
        transforms.Normalize(mean=NORM_MEAN, std=NORM_STD)
    ])


def get_training_transforms():
    """Returns data augmentation and preprocessing transforms for training."""
    return transforms.Compose([
        transforms.Resize(IMAGE_SIZE),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.3),
        transforms.RandomRotation(degrees=20),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize(mean=NORM_MEAN, std=NORM_STD)
    ])
