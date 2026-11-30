import unittest

from example import CONFIGS, LABELS, SCENARIOS, classify, evaluate


def get_scenario(scenario_id):
    return next(s for s in SCENARIOS if s["id"] == scenario_id)


class TestClassifier(unittest.TestCase):
    # ----- Single-label mapping from the task -----
    def test_unauthorized_reading_is_confidentiality(self):
        text = "Someone reads the file without permission"
        self.assertEqual(classify(text, CONFIGS["standard"]), {"confidentiality"})

    def test_altered_records_is_integrity(self):
        text = "A script changes the stored values"
        self.assertEqual(classify(text, CONFIGS["standard"]), {"integrity"})

    def test_unavailable_service_is_availability(self):
        text = "The service is unavailable"
        self.assertEqual(classify(text, CONFIGS["standard"]), {"availability"})

    # ----- Multi-impact scenarios keep ALL labels -----
    def test_multi_impact_keeps_all_labels(self):
        s = get_scenario("S4")
        self.assertEqual(
            classify(s["text"], CONFIGS["standard"]),
            {"confidentiality", "availability"},
        )

    def test_every_scenario_is_correct_with_standard_config(self):
        for s in SCENARIOS:
            with self.subTest(scenario=s["id"]):
                self.assertEqual(classify(s["text"], CONFIGS["standard"]), s["labels"])

    # ----- Boundary cases -----
    def test_no_keywords_gives_empty_set(self):
        self.assertEqual(classify("Staff attend training", CONFIGS["standard"]), set())

    def test_matching_ignores_capital_letters(self):
        self.assertEqual(
            classify("THE SERVICE IS UNAVAILABLE", CONFIGS["standard"]),
            {"availability"},
        )

    def test_empty_text_gives_empty_set(self):
        self.assertEqual(classify("", CONFIGS["standard"]), set())

    # ----- Failure case: invalid input -----
    def test_non_string_input_raises_error(self):
        for bad in (None, 42, ["text"]):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    classify(bad, CONFIGS["standard"])

    # ----- Labels are only the three CIA properties -----
    def test_labels_are_only_cia(self):
        for config in CONFIGS.values():
            self.assertEqual(set(config), set(LABELS))


class TestExperiment(unittest.TestCase):
    def test_three_configurations_of_growing_size(self):
        sizes = [
            sum(len(words) for words in CONFIGS[name].values())
            for name in ("minimal", "standard", "broad")
        ]
        self.assertEqual(len(CONFIGS), 3)
        self.assertLess(sizes[0], sizes[1])
        self.assertLess(sizes[1], sizes[2])

    def test_minimal_results(self):
        r = evaluate(CONFIGS["minimal"], SCENARIOS)
        self.assertEqual((r["tp"], r["fp"], r["fn"], r["exact"]), (3, 0, 6, 5))
        self.assertAlmostEqual(r["precision"], 1.0)
        self.assertAlmostEqual(r["recall"], 3 / 9)

    def test_standard_results(self):
        r = evaluate(CONFIGS["standard"], SCENARIOS)
        self.assertEqual((r["tp"], r["fp"], r["fn"], r["exact"]), (9, 0, 0, 8))
        self.assertAlmostEqual(r["f1"], 1.0)

    def test_broad_results(self):
        r = evaluate(CONFIGS["broad"], SCENARIOS)
        self.assertEqual((r["tp"], r["fp"], r["fn"], r["exact"]), (9, 2, 0, 6))
        self.assertAlmostEqual(r["precision"], 9 / 11)
        self.assertAlmostEqual(r["recall"], 1.0)

    # ----- The observed trade-off -----
    def test_trade_off(self):
        minimal = evaluate(CONFIGS["minimal"], SCENARIOS)
        standard = evaluate(CONFIGS["standard"], SCENARIOS)
        broad = evaluate(CONFIGS["broad"], SCENARIOS)
        self.assertLess(minimal["recall"], standard["recall"])    # more keywords find more
        self.assertLess(broad["precision"], standard["precision"])  # but broad words cause false alarms

    # ----- Boundary case: nothing to score -----
    def test_empty_scenario_list_gives_zeros(self):
        r = evaluate(CONFIGS["standard"], [])
        self.assertEqual((r["tp"], r["fp"], r["fn"], r["exact"], r["total"]), (0, 0, 0, 0, 0))
        self.assertEqual((r["precision"], r["recall"], r["f1"]), (0.0, 0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
