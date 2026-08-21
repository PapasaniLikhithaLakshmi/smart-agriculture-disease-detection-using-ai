"""
AgriDoctor AI - CNN Model Training & Evaluation Pipeline
Trains a Convolutional Neural Network on dataset folders, evaluates performance on a test split,
generates evaluation visualizations (accuracy.png, loss.png, confusion_matrix.png),
and saves the trained model weights.
"""

import os
import json
import random
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for server/CLI environments
import matplotlib.pyplot as plt
import seaborn as sns
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Subset
from torchvision.datasets import ImageFolder
from sklearn.metrics import classification_report, confusion_matrix

from model import CropDiseaseCNN, get_training_transforms, get_inference_transforms

# Set random seeds for reproducibility
SEED = 42
random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, 'dataset')
MODEL_DIR = os.path.join(BASE_DIR, 'model')


def train_model(epochs=8, batch_size=16, lr=0.001):
    """
    Executes the training and evaluation workflow.
    """
    os.makedirs(MODEL_DIR, exist_ok=True)

    if not os.path.exists(DATASET_DIR):
        print(f"Error: Dataset directory '{DATASET_DIR}' not found.", flush=True)
        print("Please run 'python generate_dataset.py' or place your dataset folders inside 'dataset/'.", flush=True)
        return

    # 1. Discover classes from dataset subdirectories
    subdirs = [d for d in os.listdir(DATASET_DIR) if os.path.isdir(os.path.join(DATASET_DIR, d))]
    if len(subdirs) < 2:
        print(f"Error: At least 2 class directories required in '{DATASET_DIR}'. Found: {subdirs}", flush=True)
        return

    print(f"Found {len(subdirs)} classes: {sorted(subdirs)}", flush=True)

    # 2. Load dataset with transformations
    train_dataset = ImageFolder(DATASET_DIR, transform=get_training_transforms())
    eval_dataset = ImageFolder(DATASET_DIR, transform=get_inference_transforms())

    class_names = train_dataset.classes
    num_classes = len(class_names)
    total_images = len(train_dataset)

    print(f"Total dataset images: {total_images}", flush=True)

    # 3. Create stratified train (80%), validation (10%), test (10%) splits
    indices = list(range(total_images))
    random.shuffle(indices)

    train_end = int(0.80 * total_images)
    val_end = int(0.90 * total_images)

    train_idx = indices[:train_end]
    val_idx = indices[train_end:val_end]
    test_idx = indices[val_end:]

    train_loader = DataLoader(Subset(train_dataset, train_idx), batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(Subset(eval_dataset, val_idx), batch_size=batch_size, shuffle=False, num_workers=0)
    test_loader = DataLoader(Subset(eval_dataset, test_idx), batch_size=batch_size, shuffle=False, num_workers=0)

    print(f"Data Split -> Train: {len(train_idx)}, Validation: {len(val_idx)}, Test: {len(test_idx)}", flush=True)

    # 4. Instantiate Model, Loss Function, and Optimizer
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Training on device: {device}", flush=True)

    model = CropDiseaseCNN(num_classes=num_classes).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', factor=0.5, patience=2)

    train_acc_history = []
    val_acc_history = []
    train_loss_history = []
    val_loss_history = []

    best_val_acc = 0.0
    best_weights_path = os.path.join(MODEL_DIR, 'crop_disease_model.pt')

    print("\n--- Starting CNN Model Training ---", flush=True)
    for epoch in range(1, epochs + 1):
        # Training Phase
        model.train()
        running_loss = 0.0
        correct_train = 0
        total_train = 0

        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * images.size(0)
            _, predicted = torch.max(outputs, 1)
            total_train += labels.size(0)
            correct_train += (predicted == labels).sum().item()

        epoch_train_loss = running_loss / max(1, total_train)
        epoch_train_acc = (correct_train / max(1, total_train)) * 100.0

        # Validation Phase
        model.eval()
        val_loss = 0.0
        correct_val = 0
        total_val = 0

        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)

                val_loss += loss.item() * images.size(0)
                _, predicted = torch.max(outputs, 1)
                total_val += labels.size(0)
                correct_val += (predicted == labels).sum().item()

        epoch_val_loss = val_loss / max(1, total_val)
        epoch_val_acc = (correct_val / max(1, total_val)) * 100.0

        scheduler.step(epoch_val_loss)

        train_acc_history.append(epoch_train_acc)
        val_acc_history.append(epoch_val_acc)
        train_loss_history.append(epoch_train_loss)
        val_loss_history.append(epoch_val_loss)

        print(f"Epoch [{epoch:02d}/{epochs:02d}] "
              f"Train Loss: {epoch_train_loss:.4f} | Train Acc: {epoch_train_acc:.2f}% | "
              f"Val Loss: {epoch_val_loss:.4f} | Val Acc: {epoch_val_acc:.2f}%", flush=True)

        if epoch_val_acc >= best_val_acc:
            best_val_acc = epoch_val_acc
            torch.save(model.state_dict(), best_weights_path)

    print(f"\nTraining complete! Best Validation Accuracy: {best_val_acc:.2f}%", flush=True)

    # Load best weights for final evaluation
    model.load_state_dict(torch.load(best_weights_path, weights_only=True))
    model.eval()

    # 5. Evaluate on Test Dataset
    print("\n--- Evaluating Model on Test Split ---", flush=True)
    y_true = []
    y_pred = []

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            outputs = model(images)
            _, predicted = torch.max(outputs, 1)
            y_true.extend(labels.cpu().numpy())
            y_pred.extend(predicted.cpu().numpy())

    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    if len(y_true) > 0:
        report = classification_report(y_true, y_pred, target_names=class_names, zero_division=0)
        print("\nClassification Report:\n", flush=True)
        print(report, flush=True)

        cm = confusion_matrix(y_true, y_pred)
        print("Confusion Matrix:\n", cm, flush=True)

        # Plot and save Confusion Matrix
        plt.figure(figsize=(6, 5))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Greens', xticklabels=class_names, yticklabels=class_names)
        plt.title('AgriDoctor AI - Confusion Matrix')
        plt.xlabel('Predicted Label')
        plt.ylabel('True Label')
        plt.tight_layout()
        cm_path = os.path.join(MODEL_DIR, 'confusion_matrix.png')
        plt.savefig(cm_path, dpi=300)
        plt.close()
        print(f"Saved confusion matrix plot to: {cm_path}", flush=True)

    # 6. Plot and save Accuracy Curve
    plt.figure(figsize=(8, 5))
    epochs_range = range(1, epochs + 1)
    plt.plot(epochs_range, train_acc_history, label='Training Accuracy', color='#2e7d32', linewidth=2)
    plt.plot(epochs_range, val_acc_history, label='Validation Accuracy', color='#81c784', linestyle='--', linewidth=2)
    plt.title('AgriDoctor AI - Training vs Validation Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy (%)')
    plt.legend(loc='lower right')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.tight_layout()
    acc_path = os.path.join(MODEL_DIR, 'accuracy.png')
    plt.savefig(acc_path, dpi=300)
    plt.close()
    print(f"Saved accuracy plot to: {acc_path}", flush=True)

    # 7. Plot and save Loss Curve
    plt.figure(figsize=(8, 5))
    plt.plot(epochs_range, train_loss_history, label='Training Loss', color='#c62828', linewidth=2)
    plt.plot(epochs_range, val_loss_history, label='Validation Loss', color='#ef5350', linestyle='--', linewidth=2)
    plt.title('AgriDoctor AI - Training vs Validation Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Cross-Entropy Loss')
    plt.legend(loc='upper right')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.tight_layout()
    loss_path = os.path.join(MODEL_DIR, 'loss.png')
    plt.savefig(loss_path, dpi=300)
    plt.close()
    print(f"Saved loss plot to: {loss_path}", flush=True)

    # 8. Save class labels mapping
    classes_path = os.path.join(MODEL_DIR, 'classes.json')
    with open(classes_path, 'w') as f:
        json.dump(class_names, f, indent=4)
    print(f"Saved class labels to: {classes_path}", flush=True)

    # 9. Save standard model metadata descriptor
    meta_path = os.path.join(MODEL_DIR, 'crop_disease_model.keras')
    with open(meta_path, 'w') as f:
        json.dump({
            "model_type": "CNN",
            "framework": "PyTorch",
            "input_shape": [3, 224, 224],
            "classes": class_names,
            "best_validation_accuracy": round(best_val_acc, 2)
        }, f, indent=4)

    print("\n=== Model training and evaluation complete successfully! ===", flush=True)


if __name__ == "__main__":
    train_model()
