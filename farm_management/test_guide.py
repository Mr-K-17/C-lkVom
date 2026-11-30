from datetime import date
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from farm_management.models import RearingSchedule

User = get_user_model()


class RearingGuideTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="guidefarmer", password="password123")
        self.client.force_authenticate(user=self.user)
        self.schedule = RearingSchedule.objects.create(
            farmer=self.user,
            batch_name="Monsoon Batch 1",
            current_stage="instar3",
            cocoon_type="bivoltine",
            start_date=date.today()
        )

    def test_guide_returns_remaining_stages(self):
        resp = self.client.get(f"/api/farm/guide/?schedule_id={self.schedule.pk}&lang=en")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("remaining_stages", data)
        self.assertIn("today_tasks", data)
        self.assertIn("batch", data)
        self.assertEqual(data["batch"]["current_stage"], "instar3")

        # remaining stages must start from instar3
        remaining_ids = [s["id"] for s in data["remaining_stages"]]
        self.assertEqual(remaining_ids[0], "instar3")
        self.assertIn("instar4", remaining_ids)
        self.assertIn("instar5", remaining_ids)
        self.assertIn("spinning", remaining_ids)
        self.assertIn("harvested", remaining_ids)
        # instar1 and instar2 must not be in remaining
        self.assertNotIn("instar1", remaining_ids)
        self.assertNotIn("instar2", remaining_ids)

    def test_all_languages_present(self):
        for lang in ("en", "kn", "hi"):
            resp = self.client.get(f"/api/farm/guide/?stage=instar1&lang={lang}")
            self.assertEqual(resp.status_code, 200)
            data = resp.json()
            self.assertIn("today_tasks", data)
            self.assertTrue(len(data["today_tasks"]["feeding"]) > 0)
            self.assertTrue(len(data["today_tasks"]["dos"]) > 0)
            self.assertIn("disclaimer", data)
            self.assertFalse(data["verified"])
