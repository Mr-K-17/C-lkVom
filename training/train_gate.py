"""
train_gate.py – Training script for binary Silkworm vs Non-Silkworm gate classifier.
Outputs: ml_model/gate_model.pth
Used in Stage 2 of detect-v2 pipeline to filter out non-silkworm photos (leaves, hands, trays, etc.)
"""
import os
import sys
import argparse
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(description="Train Silkworm vs Not-Silkworm Gate Model")
    parser.add_argument("--data_dir", type=str, default="ml_model/gate_dataset",
                        help="Root folder with 0_not_silkworm and 1_silkworm subfolders")
    parser.add_argument("--output_path", type=str, default="ml_model/gate_model.pth",
                        help="Path to save trained gate model")
    parser.add_argument("--epochs", type=int, default=10, help="Training epochs")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size")
    parser.add_argument("--lr", type=float, default=1e-3, help="Learning rate")
    parser.add_argument("--val_split", type=float, default=0.2, help="Validation fraction")
    return parser.parse_args()


def main():
    args = parse_args()

    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, random_split
    from torchvision import transforms, datasets, models

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Using device: {device}")

    data_path = Path(args.data_dir)
    if not data_path.is_dir():
        logger.error(f"Gate dataset directory not found: {data_path}")
        logger.info("Expected subdirectories: 0_not_silkworm/ and 1_silkworm/")
        return

    train_transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])

    dataset = datasets.ImageFolder(str(data_path), transform=train_transform)
    num_total = len(dataset)
    num_val = int(num_total * args.val_split)
    num_train = num_total - num_val

    train_set, val_set = random_split(dataset, [num_train, num_val])
    val_set.dataset.transform = val_transform

    train_loader = DataLoader(train_set, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=args.batch_size, shuffle=False)

    # ResNet-18 lightweight gate
    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    # Freeze backbone initially for fast convergence
    for p in model.parameters():
        p.requires_grad = False

    model.fc = nn.Linear(model.fc.in_features, 2)
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.fc.parameters(), lr=args.lr)

    logger.info(f"Training gate classifier on {num_train} train and {num_val} val images...")

    best_loss = float("inf")
    best_weights = None

    for epoch in range(args.epochs):
        model.train()
        running_loss = 0.0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            running_loss += loss.item()

        # Validation
        model.eval()
        val_loss = 0.0
        correct = 0
        total = 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                val_loss += criterion(outputs, labels).item()
                preds = outputs.argmax(dim=1)
                correct += (preds == labels).sum().item()
                total += labels.size(0)

        val_loss /= max(len(val_loader), 1)
        val_acc = (correct / total * 100.0) if total > 0 else 0.0
        logger.info(f"Epoch {epoch+1}/{args.epochs} - Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%")

        if val_loss < best_loss:
            best_loss = val_loss
            best_weights = model.state_dict()

    if best_weights:
        model.load_state_dict(best_weights)

    out_path = Path(args.output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), str(out_path))
    logger.info(f"Gate model successfully saved to: {out_path}")


if __name__ == "__main__":
    main()
