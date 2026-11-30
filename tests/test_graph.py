
import unittest

from graph import build_graph


class TestHealthOrchestratorGraph(unittest.TestCase):

    def setUp(self):
        self.initial_state = {
            "user_request": "Hastane sarf malzeme sipariş planı oluştur.",
            "hospital_id": "HOSPITAL_001",
            "budget_kurus": 10_000_000,
            "planning_period": {
                "start_date": "2026-12-01",
                "end_date": "2026-12-31"
            },
            "retry_count": 0,
            "max_retries": 3
        }

    # İlk test: Plan onaylanırsa süreç bitmeli.
    def test_approved_plan(self):
        app = build_graph()

        result = app.invoke(self.initial_state)

        self.assertTrue(
            result["evaluation_result"]["approved"]
        )

        self.assertEqual(
            result["retry_count"],
            0
        )

        self.assertIn(
            "onaylandı",
            result["final_report"]
        )

    # İkinci test: Plan sürekli reddedilirse
    # sistem 3 yeniden denemeden sonra durmalı.
    def test_maximum_retry_limit(self):

        def always_reject(state):
            return {
                "evaluation_result": {
                    "approved": False,
                    "feedback": "Test amacıyla plan reddedildi.",
                    "issues": ["Bütçe veya ihtiyaç kontrolü başarısız."]
                },
                "errors": ["Plan yeniden düzenlenmeli."]
            }

        app = build_graph(evaluator=always_reject)

        result = app.invoke(self.initial_state)

        self.assertFalse(
            result["evaluation_result"]["approved"]
        )

        self.assertEqual(
            result["retry_count"],
            3
        )

        self.assertIn(
            "onaylanamadı",
            result["final_report"]
        )


if __name__ == "__main__":
    unittest.main()
