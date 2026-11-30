"""
train_resnet.py – Production-grade training script for silkworm disease classifier.
Uses PyTorch ResNet-18 with two-phase fine-tuning, data augmentation, class weighting,
label smoothing, weight decay, early stopping, and test-time augmentation (TTA).

Safety: Never overwrites ml_model/silkworm_model.pth.
"""
import os
import sys
import json
import argparse
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PROTECTED_MODEL = "silkworm_model.pth"


def parse_args():
    parser = argparse.ArgumentParser(description="Train SilkWorm Disease ResNet-18 Classifier")
    parser.add_argument("--data_dir", type=str, default="ml_model/dataset",
                        help="Path to dataset root with subfolders (0_diseased, 1_healthy)")
    parser.add_argument("--output_name", type=str, default="silkworm_resnet18_v2.pth",
                        help="Model filename to save in ml_model/ (never silkworm_model.pth)")
    parser.add_argument("--output_dir", type=str, default="ml_model",
                        help="Directory to save model and metrics")
    parser.add_argument("--epochs_head", type=int, default=5,
                        help="Phase 1: epochs training classifier head only")
    parser.add_argument("--epochs_fine", type=int, default=15,
                        help="Phase 2: epochs fine-tuning backbone + head")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size")
    parser.add_argument("--lr_head", type=float, default=1e-3, help="Learning rate for Phase 1")
    parser.add_argument("--lr_fine", type=float, default=1e-4, help="Learning rate for Phase 2")
    parser.add_argument("--weight_decay", type=float, default=1e-4, help="Weight decay")
    parser.add_argument("--label_smoothing", type=float, default=0.1, help="Label smoothing epsilon")
    parser.add_argument("--patience", type=int, default=5, help="Early stopping patience")
    parser.add_argument("--val_split", type=float, default=0.2, help="Validation split fraction")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    return parser.parse_args()


def plot_confusion_matrix(cm, class_names, out_path):
    """Plot and save confusion matrix (matplotlib with PIL fallback)."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np

        fig, ax = plt.subplots(figsize=(6, 5))
        cax = ax.matshow(cm, cmap="Blues")
        fig.colorbar(cax)

        ax.set_xticks(range(len(class_names)))
        ax.set_yticks(range(len(class_names)))
        ax.set_xticklabels(class_names)
        ax.set_yticklabels(class_names)
        plt.xlabel("Predicted")
        plt.ylabel("True")
        plt.title("Confusion Matrix")

        for i in range(len(class_names)):
            for j in range(len(class_names)):
                ax.text(j, i, str(cm[i][j]), ha="center", va="center", color="red", fontsize=14)

        plt.tight_layout()
        plt.savefig(out_path, dpi=150)
        plt.close()
        logger.info(f"Saved confusion matrix plot: {out_path}")
    except Exception as e:
        logger.warning(f"Could not plot with matplotlib ({e}), skipping PNG generation.")


def main():
    args = parse_args()

    if args.output_name == PROTECTED_MODEL:
        logger.error(f"Cannot overwrite protected production model {PROTECTED_MODEL}! Choose another name.")
        sys.exit(1)

    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, random_split
    from torchvision import transforms, datasets, models

    torch.manual_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Using device: {device}")

    # Warning on data splitting methodology
    logger.warning("=" * 70)
    logger.warning("DATA LEAKAGE WARNING: When creating field datasets, split by")
    logger.warning("FARM / BATCH rather than random image slicing, so worms from")
    logger.warning("the same rearing tray do not appear in both train and test.")
    logger.warning("=" * 70)

    # Data Augmentation & Normalization
    train_transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])

    data_path = Path(args.data_dir)
    if not data_path.is_dir():
        logger.error(f"Dataset directory not found: {data_path}")
        logger.info("Run --help for usage details.")
        return

    full_dataset = datasets.ImageFolder(str(data_path), transform=train_transform)
    num_total = len(full_dataset)
    num_val = int(num_total * args.val_split)
    num_train = num_total - num_val

    train_set, val_set = random_split(full_dataset, [num_train, num_val],
                                      generator=torch.Generator().manual_seed(args.seed))
    # Apply deterministic transform to val set
    val_set.dataset.transform = val_transform

    train_loader = DataLoader(train_set, batch_size=args.batch_size, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=args.batch_size, shuffle=False)

    # Calculate class weights for class imbalance
    targets = [s[1] for s in full_dataset.samples]
    class_counts = torch.bincount(torch.tensor(targets), minlength=2)
    total_samples = len(targets)
    class_weights = total_samples / (2.0 * class_counts.float().clamp(min=1.0))
    class_weights = class_weights.to(device)
    logger.info(f"Class distribution: {class_counts.tolist()}, weights: {class_weights.tolist()}")

    # Build model (ResNet-18)
    model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
    in_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Linear(in_features, 256),
        nn.ReLU(),
        nn.Dropout(0.5),
        nn.Linear(256, 64),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(64, 2)
    )
    model = model.to(device)

    criterion = nn.CrossEntropyLoss(weight=class_weights, label_smoothing=args.label_smoothing)

    # --- Phase 1: Train classifier head only ---
    logger.info("Starting Phase 1: Training classifier head...")
    for param in model.parameters():
        param.requires_grad = False
    for param in model.fc.parameters():
        param.requires_grad = True

    optimizer_head = torch.optim.AdamW(model.fc.parameters(), lr=args.lr_head, weight_decay=args.weight_decay)

    for epoch in range(args.epochs_head):
        model.train()
        running_loss = 0.0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer_head.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer_head.step()
            running_loss += loss.item()
        logger.info(f"Phase 1 Epoch {epoch+1}/{args.epochs_head} - Loss: {running_loss/max(len(train_loader),1):.4f}")

    # --- Phase 2: Fine-tune backbone (layer4 + fc) ---
    logger.info("Starting Phase 2: Fine-tuning backbone layer4 and head...")
    for param in model.layer4.parameters():
        param.requires_grad = True

    optimizer_fine = torch.optim.AdamW([
        {"params": model.layer4.parameters(), "lr": args.lr_fine * 0.1},
        {"params": model.fc.parameters(), "lr": args.lr_fine}
    ], weight_decay=args.weight_decay)

    best_val_loss = float("inf")
    patience_counter = 0
    best_weights = None

    for epoch in range(args.epochs_fine):
        model.train()
        train_loss = 0.0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer_fine.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer_fine.step()
            train_loss += loss.item()

        # Validation
        model.eval()
        val_loss = 0.0
        correct = 0
        total = 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                val_loss += loss.item()
                preds = outputs.argmax(dim=1)
                correct += (preds == labels).sum().item()
                total += labels.size(0)

        val_loss /= max(len(val_loader), 1)
        val_acc = (correct / total * 100.0) if total > 0 else 0.0
        logger.info(f"Phase 2 Epoch {epoch+1}/{args.epochs_fine} - Val Loss: {val_loss:.4f}, Val Acc: {val_acc:.2f}%")

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            best_weights = model.state_dict()
        else:
            patience_counter += 1
            if patience_counter >= args.patience:
                logger.info(f"Early stopping triggered at epoch {epoch+1}")
                break

    if best_weights:
        model.load_state_dict(best_weights)

    # --- Test-Time Augmentation (TTA) Evaluation on Validation Set ---
    logger.info("Running Test-Time Augmentation (TTA) evaluation...")
    model.eval()
    all_preds = []
    all_targets = []
    with torch.no_grad():
        for images, labels in val_loader:
            images = images.to(device)
            out1 = torch.softmax(model(images), dim=1)
            # Flipped
            out2 = torch.softmax(model(torch.flip(images, dims=[3])), dim=1)
            out = (out1 + out2) / 2.0
            preds = out.argmax(dim=1).cpu().tolist()
            all_preds.extend(preds)
            all_targets.extend(labels.tolist())

    # Confusion matrix
    cm = [[0, 0], [0, 0]]
    for t, p in zip(all_targets, all_preds):
        cm[t][p] += 1

    total_eval = len(all_targets)
    correct_eval = sum(cm[i][i] for i in range(2))
    eval_acc = (correct_eval / total_eval) if total_eval > 0 else 0.0

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_model_path = out_dir / args.output_name
    torch.save(model.state_dict(), str(out_model_path))
    logger.info(f"Saved new model to: {out_model_path}")

    metrics = {
        "model_file": args.output_name,
        "validation_samples": total_eval,
        "validation_accuracy": round(eval_acc * 100, 2),
        "confusion_matrix": {
            "true_diseased_pred_diseased": cm[0][0],
            "true_diseased_pred_healthy": cm[0][1],
            "true_healthy_pred_diseased": cm[1][0],
            "true_healthy_pred_healthy": cm[1][1]
        },
        "notes": "Field validation required before deploying to production."
    }

    metrics_path = out_dir / "metrics.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    logger.info(f"Saved metrics: {metrics_path}")

    plot_confusion_matrix(cm, ["diseased", "healthy"], out_dir / "confusion_matrix.png")


if __name__ == "__main__":
    main()
