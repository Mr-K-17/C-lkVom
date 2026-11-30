# TRAINING_GUIDE.md — Seric AI Model Training Tooling

This guide outlines steps for training the ResNet-18 disease classifier and the Silkworm Gate model on Google Colab.
**Note:** No accuracy targets or production claims are made until independent field validation is completed.

---

## 1. Roboflow Dataset & Label Mapping

- **Label order in Seric AI repo:**
  - `0`: `diseased`
  - `1`: `healthy`
- **Important:** Verify Roboflow export format and owner on the download page. Different public datasets may map classes in reverse order (`0: healthy, 1: diseased`). Always verify `class_labels.json` and directory names before training.
- **Folder structure expected by ImageFolder:**
  ```text
  dataset/
    0_diseased/
      img1.jpg
      img2.jpg
    1_healthy/
      img3.jpg
      img4.jpg
  ```

---

## 2. Dataset Splitting Best Practices (Prevent Data Leakage)

- **Avoid random image-level slicing:** Images from the same batch or rearing tray photographed multiple times will artificially inflate validation metrics if split randomly.
- **Split by Farm / Batch:** Ensure all photos of an entire rearing batch belong exclusively to either train, validation, or test.

---

## 3. Training on Google Colab

### Step A: Setup Colab Environment
```python
# Check GPU acceleration
!nvidia-smi

# Clone or upload project
%cd /content/SilkWorm-main
!pip install -q torch torchvision pillow matplotlib
```

### Step B: Train ResNet-18 Disease Model
```bash
python training/train_resnet.py \
    --data_dir /content/dataset \
    --output_name silkworm_resnet18_v2.pth \
    --epochs_head 5 \
    --epochs_fine 15 \
    --batch_size 32
```
- Saves checkpoint to `ml_model/silkworm_resnet18_v2.pth`.
- Safety rule: `train_resnet.py` refuses to overwrite the original `ml_model/silkworm_model.pth`.
- Outputs `ml_model/metrics.json` and `ml_model/confusion_matrix.png`.

### Step C: Evaluate on Held-out Field Dataset
```bash
python training/evaluate.py \
    --model_path ml_model/silkworm_resnet18_v2.pth \
    --test_dir /content/field_test_photos \
    --output_report training/eval_report.json
```

---

## 4. Gate Classifier (Silkworm vs Not-Silkworm)

The detect-v2 pipeline includes an optional Gate Model in Stage 2 (`ml_model/gate_model.pth`). If absent, it is skipped silently.

### What to collect for `0_not_silkworm` negative class:
1. **Empty mulberry leaves** (fresh, withered, diseased leaves without larvae)
2. **Rearing trays and nets** (bamboo trays, plastic mesh, rearing beds with droppings/frass)
3. **Farmer hands and gloves** (holding leaves or tending trays)
4. **Other insects** (mulberry pests, uzi fly, beetles, spiders)
5. **Silkworm cocoons and pupae** (distinct from larvae)
6. **Room background** (rearing room walls, curtains, lighting fixtures)

### Train the Gate Model:
```bash
python training/train_gate.py \
    --data_dir /content/gate_dataset \
    --output_path ml_model/gate_model.pth \
    --epochs 10 \
    --batch_size 32
```
Once `ml_model/gate_model.pth` exists in the repository, `pipeline.py` will automatically run it and reject non-silkworm photos with the `"not_silkworm"` status card.
