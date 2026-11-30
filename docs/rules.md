# rules.md — Non-negotiable rules for the coding agent

## Token discipline (most important)
1. Read `memory.md` first. Read only files named in the current phase's "Touch" list. Never scan the repo, never open .pth/.sqlite3/images/__pycache__/dataset/.
2. Use `grep`/line ranges, not whole-file reads, for files over 150 lines (detect.html 591 lines, translations.js 740, market views 322).
3. One phase per session. Plan in <=10 lines, then code. No long explanations, no restating code.
4. Write new code in NEW files; edit existing files with small patches only.
5. Run `python manage.py check` and only the tests of the touched app. Full test run only in Phase 12.
6. End each phase with <=15 lines: files changed, tests result, next step. Then update the one-line status in memory.md. STOP.
7. Do not re-explain or re-verify finished phases.

## Safety / correctness
8. Additive only: new files, endpoints, nullable fields. Never change `api/disease/detect/` behaviour, predict_disease body, DiseaseDetectionView body, or existing endpoints.
9. Backup `db.sqlite3` -> `db.sqlite3.backup` before any migration.
10. Never modify `ml_model/silkworm_model.pth` or `class_labels.json`. New models get new names.
11. Never fake results. Model/data missing -> HTTP 503 or a clear "not trained / not enough data" message. No invented accuracy, forecasts, doses, chemical names.
12. Dependencies: only installed packages + numpy + Pillow. No opencv/scipy/statsmodels/pytorch-grad-cam. Never delete/uninstall or change Windows settings.
13. Secrets (GEMINI_API_KEY) only from env vars, never in files.
14. Expert content only in JSON data files with `source` and `verified:false`; if unsure write "consult your sericulture officer".
15. Every user-facing string in English, Kannada, Hindi; list KN/HI strings in TRANSLATION_REVIEW.md (append, one line each).
16. No hard-coded personal paths. Use BASE_DIR / relative paths.
17. Privacy: outbreak data shows no farmer names or exact coordinates; hide groups below min count.
18. Never install packages or debug the environment. If check/tests can't run (e.g. Smart App Control blocks torch), say so in one line, finish the code, and stop.
19. After every phase, update docs/memory.md (status + new facts), docs/phases.md (status column), docs/prd.md (requirement status), docs/architecture.md (new files/endpoints), docs/design.md (new UI), TRANSLATION_REVIEW.md. Patch only the changed lines, keep each file short.


