You are working on the existing Django project Seric AI (SilkWorm-main). Token budget is very limited, so be terse.

1. Read ONLY memory.md and rules.md (in the project root). Do not scan the repo or open model, database or image files.
2. Do Phase 0 from phases.md: create a git branch (or copy the folder if no git), copy db.sqlite3 to db.sqlite3.backup, add the new settings keys listed in architecture.md (Config) without changing existing settings, run `python manage.py check`.
3. Then give me a plan for Phase 1 in at most 10 lines listing the exact files you will create/edit, and STOP for my OK.

Follow rules.md strictly. Never modify api/disease/detect/, silkworm_model.pth or class_labels.json. After every phase: <=15-line summary, update the one-line status in memory.md, stop.
For later sessions I will say: "Read memory.md and rules.md, then do Phase N from phases.md."
