"""
guide_views.py – API view for Rearing Stage Roadmap & Timeline Guide (Phase 6).
Additive to farm_management.
"""
import json
from datetime import date
from pathlib import Path
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from .models import RearingSchedule

GUIDE_FILE = Path(__file__).resolve().parent / "data" / "rearing_guide.json"

_GUIDE_DATA = None


def _get_guide_data():
    global _GUIDE_DATA
    if _GUIDE_DATA is None:
        with open(GUIDE_FILE, "r", encoding="utf-8") as f:
            _GUIDE_DATA = json.load(f)
    return _GUIDE_DATA


class GuideView(APIView):
    """
    GET api/farm/guide/?schedule_id=&stage=&lang=
    Returns remaining stages, roadmap, timeline with Today marker, and today's tasks.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        guide_data = _get_guide_data()
        lang = request.query_params.get("lang", "en")
        lang = lang if lang in ("en", "kn", "hi") else "en"

        schedule_id = request.query_params.get("schedule_id")
        requested_stage = request.query_params.get("stage", "egg")

        schedule = None
        current_stage_id = requested_stage
        start_date = None
        days_running = 0
        batch_info = None

        if schedule_id:
            try:
                schedule = RearingSchedule.objects.get(pk=schedule_id)
                current_stage_id = schedule.current_stage
                start_date = schedule.start_date
                if start_date:
                    days_running = (date.today() - start_date).days
                batch_info = {
                    "id": schedule.pk,
                    "batch_name": schedule.batch_name,
                    "cocoon_type": schedule.cocoon_type,
                    "start_date": str(schedule.start_date),
                    "expected_harvest_date": str(schedule.expected_harvest_date) if schedule.expected_harvest_date else None,
                    "current_stage": schedule.current_stage,
                    "days_running": max(0, days_running)
                }
            except (RearingSchedule.DoesNotExist, ValueError):
                pass

        all_stages = guide_data.get("stages", [])
        stage_ids = [s["id"] for s in all_stages]

        # Determine start index in roadmap
        start_idx = 0
        if current_stage_id in stage_ids:
            start_idx = stage_ids.index(current_stage_id)

        remaining_stages = []
        today_tasks = None

        for idx, stage in enumerate(all_stages):
            is_current = (stage["id"] == current_stage_id)
            is_completed = (idx < start_idx)

            stage_repr = {
                "id": stage["id"],
                "name": stage["name"].get(lang, stage["name"]["en"]),
                "duration_days": stage["duration_days"],
                "temp_target": stage["temp_target"],
                "humidity_target": stage["humidity_target"],
                "feeding_guidance": stage["feeding_guidance"].get(lang, stage["feeding_guidance"]["en"]),
                "moulting_care": stage["moulting_care"].get(lang, stage["moulting_care"]["en"]),
                "spraying_disinfection": stage["spraying_disinfection"].get(lang, stage["spraying_disinfection"]["en"]),
                "bed_cleaning": stage["bed_cleaning"].get(lang, stage["bed_cleaning"]["en"]),
                "dos": stage["dos"].get(lang, stage["dos"]["en"]),
                "donts": stage["donts"].get(lang, stage["donts"]["en"]),
                "risks_and_disease_checks": stage["risks_and_disease_checks"].get(lang, stage["risks_and_disease_checks"]["en"]),
                "is_current": is_current,
                "is_completed": is_completed,
            }

            if is_current:
                today_tasks = {
                    "stage_id": stage["id"],
                    "stage_name": stage_repr["name"],
                    "temp": stage["temp_target"],
                    "humidity": stage["humidity_target"],
                    "feeding": stage_repr["feeding_guidance"],
                    "moulting": stage_repr["moulting_care"],
                    "dos": stage_repr["dos"],
                    "donts": stage_repr["donts"],
                    "disinfection": stage_repr["spraying_disinfection"],
                    "disease_checks": stage_repr["risks_and_disease_checks"]
                }

            if idx >= start_idx:
                remaining_stages.append(stage_repr)

        if not today_tasks and all_stages:
            first = all_stages[0]
            today_tasks = {
                "stage_id": first["id"],
                "stage_name": first["name"].get(lang, first["name"]["en"]),
                "temp": first["temp_target"],
                "humidity": first["humidity_target"],
                "feeding": first["feeding_guidance"].get(lang, first["feeding_guidance"]["en"]),
                "moulting": first["moulting_care"].get(lang, first["moulting_care"]["en"]),
                "dos": first["dos"].get(lang, first["dos"]["en"]),
                "donts": first["donts"].get(lang, first["donts"]["en"]),
                "disinfection": first["spraying_disinfection"].get(lang, first["spraying_disinfection"]["en"]),
                "disease_checks": first["risks_and_disease_checks"].get(lang, first["risks_and_disease_checks"]["en"])
            }

        return Response({
            "batch": batch_info,
            "current_stage": current_stage_id,
            "days_running": days_running,
            "today_tasks": today_tasks,
            "remaining_stages": remaining_stages,
            "all_stages": [
                {
                    "id": s["id"],
                    "name": s["name"].get(lang, s["name"]["en"]),
                    "duration_days": s["duration_days"],
                    "is_current": (s["id"] == current_stage_id)
                } for s in all_stages
            ],
            "source": guide_data.get("source", "Central Silk Board"),
            "verified": False,
            "disclaimer": {
                "en": "Rearing practices are unverified field guidelines. Always consult your local sericulture extension officer.",
                "kn": "ಸಾಕಾಣಿಕೆ ಪದ್ಧತಿಗಳು ತಜ್ಞರಿಂದ ಪರಿಶೀಲಿಸಲ್ಪಡದ ಮಾರ್ಗಸೂಚಿಗಳು. ಯಾವಾಗಲೂ ನಿಮ್ಮ ಸ್ಥಳೀಯ ರೇಷ್ಮೆ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
                "hi": "पालन अभ्यास अपुष्ट दिशानिर्देश हैं। हमेशा अपने स्थानीय रेशम विस्तार अधिकारी से परामर्श करें।"
            }[lang]
        }, status=status.HTTP_200_OK)
