
import unittest

from pydantic import ValidationError

from schemas import (
    PlannerOutput,
    ExecutorOutput,
    EvaluatorOutput
)


class TestAgentSchemas(unittest.TestCase):

    def test_planner_output(self):

        data = {
            "plan": [
                {
                    "task_id": "TASK_1",
                    "description": "Stokları incele",
                    "required_data": ["inventory.csv"]
                }
            ]
        }

        result = PlannerOutput.model_validate(data)

        self.assertEqual(len(result.plan), 1)

    def test_executor_output(self):

        data = {
            "purchase_order": [
                {
                    "item_id": "ITEM_001",
                    "item_name": "Steril eldiven",
                    "quantity": 100,
                    "unit_price_kurus": 2500,
                    "total_price_kurus": 250000,
                    "supplier_id": "SUP_001",
                    "supplier_name": "Örnek Tedarikçi",
                    "unit": "kutu"
                }
            ],
            "total_cost_kurus": 250000,
            "remaining_budget_kurus": 9750000,
            "unmet_needs": []
        }

        result = ExecutorOutput.model_validate(data)

        self.assertEqual(
            result.total_cost_kurus,
            250000
        )

    def test_negative_quantity(self):

        data = {
            "purchase_order": [
                {
                    "item_id": "ITEM_001",
                    "item_name": "Steril eldiven",
                    "quantity": -10,
                    "unit_price_kurus": 2500,
                    "total_price_kurus": -25000
                }
            ],
            "total_cost_kurus": 0,
            "remaining_budget_kurus": 10000000,
            "unmet_needs": []
        }

        with self.assertRaises(ValidationError):
            ExecutorOutput.model_validate(data)

    def test_evaluator_output(self):

        data = {
            "approved": False,
            "feedback": "Bütçe aşıldı.",
            "issues": ["Toplam maliyet bütçeyi aşıyor."]
        }

        result = EvaluatorOutput.model_validate(data)

        self.assertFalse(result.approved)


if __name__ == "__main__":
    unittest.main()
