import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms, models
from torch.utils.data import DataLoader, random_split
import json
import os
import time

DATASET_PATH  = 'ml_model/dataset'
MODEL_PATH    = 'ml_model/silkworm_model.pth'
LABELS_PATH   = 'ml_model/class_labels.json'
IMG_SIZE      = 224
BATCH_SIZE    = 8       # ← smaller batch
EPOCHS        = 10      # ← fewer epochs to avoid overfitting
LEARNING_RATE = 0.0001  # ← lower learning rate
NUM_CLASSES   = 2

print("=" * 50)
print("  Silkworm Disease Detection — Retraining")
print("=" * 50)

# ── Stronger Augmentation to avoid overfitting ──
train_transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(30),
    transforms.ColorJitter(
        brightness=0.4,
        contrast=0.4,
        saturation=0.4,
        hue=0.1
    ),
    transforms.RandomGrayscale(p=0.1),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])

val_transform = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize(
        [0.485, 0.456, 0.406],
        [0.229, 0.224, 0.225]
    )
])

# ── Load Dataset ─────────────────────────────
print("\n📂 Loading dataset...")
full_dataset = datasets.ImageFolder(
    DATASET_PATH, transform=train_transform
)

class_labels = {v: k for k, v in full_dataset.class_to_idx.items()}
with open(LABELS_PATH, 'w') as f:
    json.dump(class_labels, f)
print(f"✅ Classes: {full_dataset.class_to_idx}")

# 70% train, 30% validation
total      = len(full_dataset)
train_size = int(0.7 * total)
val_size   = total - train_size
train_dataset, val_dataset = random_split(
    full_dataset, [train_size, val_size]
)
val_dataset.dataset.transform = val_transform

print(f"✅ Training:   {train_size} images")
print(f"✅ Validation: {val_size} images")

train_loader = DataLoader(
    train_dataset, batch_size=BATCH_SIZE, shuffle=True
)
val_loader = DataLoader(
    val_dataset, batch_size=BATCH_SIZE, shuffle=False
)

# ── Model with stronger Dropout ──────────────
print("\n🧠 Building model...")
model = models.resnet18(weights='IMAGENET1K_V1')

# Only unfreeze last 2 layers
for name, param in model.named_parameters():
    param.requires_grad = False

# Unfreeze layer4 and fc
for param in model.layer4.parameters():
    param.requires_grad = True

model.fc = nn.Sequential(
    nn.Linear(model.fc.in_features, 256),
    nn.ReLU(),
    nn.Dropout(0.6),    # ← stronger dropout
    nn.Linear(256, 64),
    nn.ReLU(),
    nn.Dropout(0.4),
    nn.Linear(64, NUM_CLASSES)
)
print("✅ Model ready!")

# ── Training ─────────────────────────────────
device    = torch.device('cpu')
model     = model.to(device)
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(
    filter(lambda p: p.requires_grad, model.parameters()),
    lr=LEARNING_RATE,
    weight_decay=1e-4   # ← L2 regularization
)
scheduler = optim.lr_scheduler.ReduceLROnPlateau(
    optimizer, patience=3, factor=0.5
)

print(f"\n🚀 Training for {EPOCHS} epochs...")
print("-" * 50)

best_val_acc = 0.0

for epoch in range(EPOCHS):
    start = time.time()
    model.train()
    train_correct = train_total = 0

    for images, labels_batch in train_loader:
        images = images.to(device)
        labels_batch = labels_batch.to(device)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels_batch)
        loss.backward()
        optimizer.step()
        _, predicted = outputs.max(1)
        train_total   += labels_batch.size(0)
        train_correct += predicted.eq(labels_batch).sum().item()

    model.eval()
    val_correct = val_total = val_loss_total = 0

    with torch.no_grad():
        for images, labels_batch in val_loader:
            images = images.to(device)
            labels_batch = labels_batch.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels_batch)
            val_loss_total += loss.item()
            _, predicted = outputs.max(1)
            val_total   += labels_batch.size(0)
            val_correct += predicted.eq(labels_batch).sum().item()

    train_acc = 100. * train_correct / train_total
    val_acc   = 100. * val_correct   / val_total
    epoch_time = time.time() - start

    print(f"Epoch [{epoch+1:2d}/{EPOCHS}] "
          f"Train: {train_acc:.1f}% | "
          f"Val: {val_acc:.1f}% | "
          f"Time: {epoch_time:.1f}s")

    scheduler.step(val_loss_total)

    if val_acc > best_val_acc:
        best_val_acc = val_acc
        torch.save(model.state_dict(), MODEL_PATH)
        print(f"  💾 Best model saved! Val: {val_acc:.1f}%")

print("-" * 50)
print(f"\n✅ Training complete!")
print(f"🏆 Best Validation Accuracy: {best_val_acc:.1f}%")
print(f"💾 Model saved: {MODEL_PATH}")