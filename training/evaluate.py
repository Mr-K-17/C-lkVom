"""
evaluate.py – Independent evaluation script for SilkWorm models on held-out field photos.
Reports accuracy, precision, recall, F1, and confusion matrix.
Does not make accuracy claims.
"""
import os
import sys
import json
import argparse
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(description="Evaluate SilkWorm Model on Field Photos")
    parser.add_argument("--model_path", type=str, default="ml_model/silkworm_model.pth",
                        help="Path to trained .pth model file")
    parser.add_argument("--test_dir", type=str, default="ml_model/test_dataset",
                        help="Path to directory containing held-out test folders")
    parser.add_argument("--output_report", type=str, default="training/eval_report.json",
                        help="Path to save evaluation summary JSON")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size")
    return parser.parse_args()


def main():
    args = parse_args()

    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader
    from torchvision import transforms, datasets, models

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    test_path = Path(args.test_dir)
    if not test_path.is_dir():
        logger.error(f"Test directory not found: {test_path}")
        logger.info("Provide a folder structured with class subdirectories (e.g. 0_diseased, 1_healthy).")
        return

    model_path = Path(args.model_path)
    if not model_path.is_file():
        logger.error(f"Model file not found: {model_path}")
        return

    # Build model architecture (standard ResNet-18)
    model = models.resnet18(weights=None)
    in_features = model.fc.in_features
    model.fc = nn.Sequential(
        nn.Linear(in_features, 256),
        nn.ReLU(),
        nn.Dropout(0.6),
        nn.Linear(256, 64),
        nn.ReLU(),
        nn.Dropout(0.4),
        nn.Linear(64, 2)
    )

    try:
        model.load_state_dict(torch.load(str(model_path), map_location=device))
    except Exception as e:
        logger.error(f"Failed loading model weights: {e}")
        return

    model = model.to(device)
    model.eval()

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])

    test_dataset = datasets.ImageFolder(str(test_path), transform=val_transform)
    test_loader = DataLoader(test_dataset, batch_size=args.batch_size, shuffle=False)
    class_names = test_dataset.classes

    all_preds = []
    all_targets = []

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            outputs = model(images)
            preds = outputs.argmax(dim=1).cpu().tolist()
            all_preds.extend(preds)
            all_targets.extend(labels.tolist())

    total = len(all_targets)
    if total == 0:
        logger.warning("No images evaluated.")
        return

    # Compute metrics
    # Assuming binary: 0=diseased, 1=healthy
    tp = sum(1 for p, t in zip(all_preds, all_targets) if p == 0 and t == 0)
    fp = sum(1 for p, t in zip(all_preds, all_targets) if p == 0 and t == 1)
    fn = sum(1 for p, t in zip(all_preds, all_targets) if p == 1 and t == 0)
    tn = sum(1 for p, t in zip(all_preds, all_targets) if p == 1 and t == 1)

    acc = (tp + tn) / total
    precision_diseased = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall_diseased = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1_diseased = (2 * precision_diseased * recall_diseased / (precision_diseased + recall_diseased)) if (precision_diseased + recall_diseased) > 0 else 0.0

    report = {
        "model_path": str(model_path),
        "test_dir": str(test_path),
        "total_samples": total,
        "classes": class_names,
        "accuracy": round(acc * 100, 2),
        "diseased_metrics": {
            "precision": round(precision_diseased * 100, 2),
            "recall": round(recall_diseased * 100, 2),
            "f1_score": round(f1_diseased * 100, 2)
        },
        "confusion_matrix": {
            "true_diseased_pred_diseased": tp,
            "true_diseased_pred_healthy": fn,
            "true_healthy_pred_diseased": fp,
            "true_healthy_pred_healthy": tn
        },
        "disclaimer": "Evaluated on held-out field dataset. Real-world performance may vary based on lighting and sensor conditions."
    }

    out_rep = Path(args.output_report)
    out_rep.parent.mkdir(parents=True, exist_ok=True)
    with open(out_rep, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    logger.info(f"Evaluation complete. Accuracy: {acc*100:.2f}%, Diseased F1: {f1_diseased*100:.2f}%")
    logger.info(f"Report written to: {out_rep}")


if __name__ == "__main__":
    main()
