# architecture.md

## Stack
Django + DRF + simplejwt, SQLite; PyTorch ResNet-18; vanilla JS frontend served on :5500; Leaflet (CDN) for map only.

## Existing modules (do not alter)
accounts | disease_detection | farm_management | market_prices | treatment | frontend/

## New code (additive)
```
disease_detection/
  pipeline.py        # stage1 quality gate, stage2 call to existing model, stage3 disease
  fusion.py          # per-disease score from diseased prob + symptoms
  quality.py         # numpy blur/brightness/size
  precautions.py     # loads JSON, returns by lang
  v2_views.py        # DetectV2View -> api/disease/detect-v2/, refine endpoint
  data/fusion_config.json, precautions.json
  tests_v2.py
ml_model/            # new model files only, new names
training/            # train_resnet.py, evaluate.py, train_gate.py, TRAINING_GUIDE.md [DONE]
farm_management/data/rearing_guide.json  + guide_views.py
chatbot/             # new app: kb.json (50 Q&A), matcher.py, views.py -> api/chat/
market_prices/forecast.py  (numpy)  + advice rules JSON
frontend/js/chat_widget.js, rearing.html, outbreak.html
TRANSLATION_REVIEW.md, CHANGES.md
```

## Detection flow (detect-v2)
photo -> quality gate (fail => status `retake`) -> [optional gate model, skip if file absent] -> model load fail => 503 -> ResNet healthy/diseased -> if healthy: same as old -> if diseased: fusion(diseased_prob, symptoms=[], priors) -> {possible_disease, score, alternatives[2], precautions[lang], general_precautions, disclaimer}.
Checklist submit -> POST refine (report_id/symptoms) -> recomputed card.

## API (new)
- POST api/disease/detect-v2/ (multipart image, lang)
- POST api/disease/refine/ (report_id, symptoms[], lang)
- GET api/farm/guide/?stage=&schedule_id=&lang=
- POST api/chat/ {q, lang}; GET api/chat/suggestions/
- GET api/market/forecast/?cocoon_type=; GET api/farm/advice/<schedule_id>/
- GET api/disease/outbreaks/ (aggregated)

## Data / migrations (nullable only)
DiseaseReport: possible_disease, fusion_json, village, taluk, lat, lng (all null). Backup DB first.

## Config (settings.py, new keys only)
MODEL_FILE, GATE_MODEL_FILE, USE_GEMINI_GATE=False, RETAKE_THRESHOLD, OUTBREAK_MIN_COUNT, OUTBREAK_DAYS.

## Content format
{id, lang:{en,kn,hi}, source, verified:false}
