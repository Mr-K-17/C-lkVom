# prd.md — Seric AI enhancements

## Goal
Help silkworm farmers detect disease from a photo, act immediately, and manage rearing and selling, in English/Kannada/Hindi, honestly and offline-friendly.

## Users
Small sericulture farmers (low literacy, mobile, mixed languages); project guide/evaluator; sericulture officer (content reviewer).

## Current features (keep unchanged)
Login/register, photo detect (healthy/diseased) + symptom checklist, farm batch schedules, market prices + alerts + harvest advisory + travel-cost ranking, treatment guide.

## Requirements
| ID | Requirement | Phase | Priority |
|---|---|---|---|
| R1 | detect-v2: quality gate -> health model -> disease stage, per-stage results | 1 | Must |
| R2 | 503 + 3-language warning if model fails | 1 | Must |
| R3 | Diseased result shows Possible disease card + precautions immediately; checklist optional ("Confirm with symptoms") | 3 | Must |
| R4 | Fusion score (JSON weights/priors), top + 2 alternatives + evidence | 3 | Must |
| R5 | Retake status with reasons when poor quality/low confidence | 4 | Should |
| R6 | Training/eval scripts + guide (no claimed accuracy) | 2 | Must |
| R7 | Rearing guide egg->harvest, timeline, reminders (JSON, unverified) | 5* | Should |
| R8 | Offline chatbot, 50 Q&A, 3 languages, fallback + top-3 | 6* | Should |
| R9 | Disease-aware harvest/market advice | 7* | Could |
| R10 | 7-day price forecast + backtest MAE (numpy) | 8* | Could |
| R11 | Outbreak map (Leaflet), anonymised | 9* | Could |
| R12 | Grad-CAM heatmap | 10* | Could |
| R13 | Trilingual audit + regression + CHANGES.md | 11-12 | Must |
*Order in phases.md (value per token).

## Honest limits (state in UI/docs)
Binary model cannot name a disease from the photo; disease suggestion = possible diagnosis from score + symptoms + priors. 95% accuracy is a target, not achieved. KN/HI and agronomy content need expert review.

## Data notes (for training, Phase 2)
Roboflow "silkworm" (sicau-wjypc, CC BY 4.0, YOLO boxes: healthy/sick; label order may be reversed vs repo: repo 0=diseased,1=healthy). Roboflow "fl" (asiak, CC BY 4.0, COCO polygons). Silkynet licence unverified. Split by scene/batch, keep a separate field-photo test set. Verify owner/format on Roboflow pages.

## Success criteria
Diseased -> possible disease+precautions with no checklist; Healthy and old detect unchanged; all text in 3 languages; all tests pass.
