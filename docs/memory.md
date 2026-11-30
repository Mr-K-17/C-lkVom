# memory.md — Seric AI (read FIRST every session, keep under 1 page)

## Project
Seric AI: silkworm disease detection + farm management. Django + DRF + simplejwt, SQLite, PyTorch ResNet-18 (diseased/healthy), plain HTML/CSS/JS frontend, trilingual EN/KN/HI.
Repo root: SilkWorm-main. Windows, Python 3.11, venv `.\venv`, use `python -m pip`. Frontend: `python -m http.server 5500` in frontend/.

## Existing facts (verified from code)
- Apps/prefixes: accounts `api/accounts`, disease_detection `api/disease` (detect/, history/), farm_management `api/farm` (dashboard/, schedules/, schedules/<id>/update-stage/), market_prices `api/market` (today/, history/, markets/, alerts/, seed-data/, harvest-advisory/), treatment `api/treatment`.
- `disease_detection/views.py`: model loads lazily; `predict_disease()` returns diseased/healthy. class_labels.json = {"0":"diseased","1":"healthy"}. Model file `ml_model/silkworm_model.pth` (never modify).
- Symptom checklist + 6-disease scoring + translations live INSIDE `frontend/detect.html` (JS: SYMPTOMS, TRANSLATIONS via dl(key)). Not in backend.
- Models: DiseaseReport(farmer,image,predicted_disease,confidence_score,...), RearingSchedule(batch_name,current_stage,cocoon_type,start_date,expected_harvest_date), Market(lat/lng), CocoonPrice(market,cocoon_type,price_per_kg,date,...), FarmerLocation(village,lat,lng,cost_per_km,typical_load_kg), PriceAlert, TreatmentGuide.
- Stages enum: egg, instar1..5, spinning, harvested. Cocoon types: bivoltine, crossbreed, multivoltine.
- i18n: frontend/js/translations.js (740 lines), harvest_translations.js, t(key).
- Known: model is binary, trained on 392 imgs, overfit (~60-65% field confidence). 95% target NOT achieved; no accuracy claimed.
- Windows Smart App Control can block PyTorch DLLs -> model load failure must return HTTP 503, never a fake result.

## Status log (update ONE line per phase, nothing else)
| Phase | Status | Branch/commit |
|---|---|---|
| 0 baseline | DONE: git init, branch phase/detect-v2, db.sqlite3.backup, 6 new settings keys added, check blocked by SAC (torch DLL) pre-existing | phase/detect-v2 |
| 1 pipeline+detect-v2+503 | DONE: quality.py, pipeline.py, v2_views.py, tests_v2.py created; urls.py patched; TRANSLATION_REVIEW.md created; syntax OK; check/tests blocked by SAC (pre-existing, not new) | phase/detect-v2 |
| 2 auto disease + precautions | DONE: fusion.py, precautions.json, fusion_config.json, refine endpoint, detect.html card + collapsible checklist; syntax OK; check/tests blocked by Windows SAC torch DLL | phase/detect-v2 |
| 3 retake + not_silkworm | DONE: pipeline.py low confidence retake, gate model check, detect.html retake & not_silkworm cards + dl() keys, tests added | phase/detect-v2 |
| 4 training tooling | DONE: train_resnet.py, evaluate.py, train_gate.py, TRAINING_GUIDE.md created; safe against model overwrite; syntax OK | phase/detect-v2 |
| 5 offline chatbot | DONE: chatbot app, kb.json (50 Q&A), matcher.py (pure Python/numpy), chat_widget.js on 5 pages; syntax OK | phase/detect-v2 |
| 6 rearing guide | DONE: rearing_guide.json (8 stages), guide_views.py (timeline/today tasks), rearing.html with unverified tag; syntax OK | phase/detect-v2 |
| 7-12 | not started | - |

## Decisions
- Option C hybrid disease ID: diseased score + optional checklist + priors; checklist optional; labelled "possible diagnosis".
- Pipeline (sequential stages), not ensemble, unless guide says otherwise.
- Content (precautions, rearing, chatbot) in JSON with `source` + `verified:false`.

## Open questions
- Guide: pipeline vs ensemble? Silkworm gate model not trained. Expert verification pending.
