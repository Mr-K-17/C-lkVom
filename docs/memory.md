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
| 0 baseline | repo uploaded | - |
| 1-12 | not started in this repo | - |

## Decisions
- Option C hybrid disease ID: diseased score + optional checklist + priors; checklist optional; labelled "possible diagnosis".
- Pipeline (sequential stages), not ensemble, unless guide says otherwise.
- Content (precautions, rearing, chatbot) in JSON with `source` + `verified:false`.

## Open questions
- Guide: pipeline vs ensemble? Silkworm gate model not trained. Expert verification pending.
