import unittest
from rubric_checker import check_rubric


class TestRubricChecker(unittest.TestCase):
    def test_all_criteria_met(self):
        result = check_rubric([True, True, True])
        self.assertEqual(result, {"score": 3, "total": 3, "passed": True})

    def test_partial_criteria_met(self):
        result = check_rubric([True, False, True])
        self.assertEqual(result, {"score": 2, "total": 3, "passed": False})

    def test_empty_criteria(self):
        result = check_rubric([])
        self.assertEqual(result, {"score": 0, "total": 0, "passed": False})


if __name__ == "__main__":
    unittest.main()
