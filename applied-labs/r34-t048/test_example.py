import unittest

from example import (
    FAIL,
    PASS,
    QUESTIONS,
    REVIEW,
    ScenarioError,
    check_scenario,
    grade,
)


def get_question(question_id):
    return next(q for q in QUESTIONS if q["id"] == question_id)


class TestQuizQuestions(unittest.TestCase):
    # ----- Structure of the quiz -----
    def test_three_questions_with_required_kinds(self):
        kinds = [q["kind"] for q in QUESTIONS]
        self.assertEqual(
            kinds,
            ["predict an output", "diagnose a failure", "choose a boundary policy"],
        )

    def test_each_question_has_rationale_and_check(self):
        for q in QUESTIONS:
            with self.subTest(question=q["id"]):
                self.assertTrue(q["rationale"].strip())
                self.assertTrue(callable(q["check"]))

    # ----- Each answer is verified by running the real checker -----
    def test_q1_predict_output(self):
        q = get_question("Q1")
        self.assertEqual(q["check"](), "PASS")
        self.assertEqual(q["check"](), q["answer"])

    def test_q2_diagnose_failure(self):
        q = get_question("Q2")
        self.assertEqual(q["check"](), "FAIL: missing or empty field(s): asset")
        self.assertEqual(q["check"](), q["answer"])

    def test_q3_boundary_policy(self):
        q = get_question("Q3")
        self.assertEqual(q["check"](), "REVIEW")
        self.assertEqual(q["check"](), q["answer"])

    # ----- Grading a student's answer -----
    def test_grade_accepts_right_answer(self):
        q = get_question("Q1")
        self.assertTrue(grade(q, " pass "))  # case and end spaces are ignored

    def test_grade_rejects_wrong_answer(self):
        q = get_question("Q1")
        self.assertFalse(grade(q, "FAIL"))
        self.assertFalse(grade(q, "REVIEW"))

    # ----- The checker rubric itself -----
    def test_complete_scenario_passes(self):
        scenario = {
            "asset": "customer database",
            "threat": "SQL injection",
            "control": "parameterized queries",
            "residual_risk": "misconfigured permissions could still expose records",
        }
        self.assertEqual(check_scenario(scenario)[0], PASS)

    def test_missing_asset_fails(self):
        scenario = {
            "asset": "",
            "threat": "SQL injection",
            "control": "parameterized queries",
            "residual_risk": "some risk remains",
        }
        status, reason = check_scenario(scenario)
        self.assertEqual(status, FAIL)
        self.assertIn("asset", reason)

    def test_unrelated_control_flagged_for_review(self):
        scenario = {
            "asset": "login page",
            "threat": "credential stuffing",
            "control": "output encoding",
            "residual_risk": "some risk remains",
        }
        self.assertEqual(check_scenario(scenario)[0], REVIEW)

    def test_invalid_input_raises_error(self):
        for bad in (None, "just text", 42):
            with self.subTest(bad=bad):
                with self.assertRaises(ScenarioError):
                    check_scenario(bad)


if __name__ == "__main__":
    unittest.main()
