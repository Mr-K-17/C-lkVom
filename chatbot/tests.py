from django.test import TestCase
from rest_framework.test import APIClient
from chatbot import matcher


class ChatbotMatcherTestCase(TestCase):
    def test_known_question_matches_en(self):
        res = matcher.find_answer("What causes grasserie and swollen worms?", lang="en")
        self.assertTrue(res["matched"])
        self.assertFalse(res["fallback"])
        self.assertIn("grasserie", res["answer"].lower())
        self.assertGreater(res["confidence"], 0.2)

    def test_known_question_matches_kn(self):
        res = matcher.find_answer("ಗ್ರಾಸೆರಿ ರೋಗದ ಲಕ್ಷಣಗಳು ಯಾವುವು?", lang="kn")
        self.assertTrue(res["matched"])
        self.assertFalse(res["fallback"])
        self.assertTrue(len(res["answer"]) > 10)

    def test_known_question_matches_hi(self):
        res = matcher.find_answer("ग्रासेरी रोग के लक्षण क्या हैं?", lang="hi")
        self.assertTrue(res["matched"])
        self.assertFalse(res["fallback"])
        self.assertTrue(len(res["answer"]) > 10)

    def test_gibberish_falls_back(self):
        res = matcher.find_answer("xyzzy123 randomnonsense 987654", lang="en")
        self.assertFalse(res["matched"])
        self.assertTrue(res["fallback"])
        self.assertIn("sericulture officer", res["answer"].lower())
        self.assertTrue(len(res["suggestions"]) > 0)

    def test_all_three_languages_return_answer(self):
        for lang in ("en", "kn", "hi"):
            res = matcher.find_answer("temperature for silkworm eggs", lang=lang)
            self.assertTrue(len(res["answer"]) > 0)
            self.assertIn("answer", res)


class ChatbotAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_chat_api_post(self):
        resp = self.client.post("/api/chat/", {"q": "how to store mulberry leaves?", "lang": "en"}, format="json")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("answer", data)
        self.assertIn("confidence", data)

    def test_suggestions_api_get(self):
        resp = self.client.get("/api/chat/suggestions/?lang=kn")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("suggestions", data)
        self.assertTrue(len(data["suggestions"]) > 0)
