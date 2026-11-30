# phases.md — Token-smart build order

Rule: one phase = one Antigravity session. Start every session: "Read memory.md and rules.md, then do Phase N from phases.md." Stop after summary.
Order is by value per token; features needing missing data come last.

| # | Phase | Touch (only these) | Done when | Status | Token cost |
|---|---|---|---|---|---|
| 0 | Setup: git branch, db backup, TEST config, memory check | settings.py (new keys), repo | `manage.py check` ok | DONE | S |
| 1 | Pipeline + detect-v2 + 503 safety | new pipeline.py, quality.py, v2_views.py, urls.py, tests_v2.py | healthy sample works, model-fail -> 503, old endpoint identical | DONE | M |
| 2 | **Auto disease + precautions (B5)**: fusion.py, JSON configs, refine endpoint, Possible-disease card, optional checklist | fusion.py, precautions.json, detect.html (patch only), translations | Diseased shows card without checklist; checklist refines; Healthy unchanged | DONE | M-L |
| 3 | Retake + not_silkworm states | pipeline.py, detect.html | poor photo -> retake card | DONE | S |
| 4 | Training/eval tooling + guide (no accuracy claims) | training/ only | scripts run `--help` | DONE | M |
| 5 | Chatbot 50 Q&A (offline) | chatbot app, kb.json, chat_widget.js | answers + fallback in 3 langs | pending | M |
| 6 | Rearing guide JSON + page | guide JSON/view, rearing.html | stage roadmap + timeline | pending | M |
| 7 | Disease-aware harvest/market advice | new view + rules JSON, farm/market section | advice endpoint | pending | S-M |
| 8 | Price forecast (numpy) | forecast.py, market.html chart | MAE shown or "not enough history" | pending | M |
| 9 | Outbreak map | nullable fields + migration, outbreak.html | anonymised map | pending | M |
| 10 | Grad-CAM | gradcam.py, detect.html | overlay + caption (PyTorch only) | pending | M |
| 11 | Trilingual audit | grep for missing keys script | no missing en/kn/hi | pending | S |
| 12 | Regression + CHANGES.md | tests, docs | all tests pass | pending | S |

## Priority if time/tokens run out
Must: 0,1,2,3,12. Then 5,6,4. Cut first: 10, 9, 8.
Phase 4 training itself runs on Colab, not Antigravity.

## Per-phase mini-template (agent follows)
1. Plan <=10 lines. 2. Code (new files first). 3. check + app tests. 4. Summary <=15 lines + memory.md status line. 5. STOP.
