"""CIA-triad scenario classifier and a small evaluation experiment (simulation).

A scenario can affect more than one property, so the classifier returns a SET
of labels. Three keyword configurations are compared on a tiny made-up fixture.
The results say nothing about real-world accuracy.
"""

LABELS = ("confidentiality", "integrity", "availability")

# ---------- Three controlled configurations (keyword lists of growing size) ----------
CONFIGS = {
    "minimal": {
        "confidentiality": ["without permission"],
        "integrity": ["changes"],
        "availability": ["unavailable"],
    },
    "standard": {
        "confidentiality": ["without permission", "steals", "copy", "exposes"],
        "integrity": ["changes", "modifies", "alters", "corrupts"],
        "availability": ["unavailable", "offline", "locks"],
    },
    "broad": {
        "confidentiality": [
            "without permission", "steals", "copy", "exposes",
            "reads", "customer",
        ],
        "integrity": [
            "changes", "modifies", "alters", "corrupts",
            "database", "records",
        ],
        "availability": [
            "unavailable", "offline", "locks",
            "files", "system",
        ],
    },
}

# ---------- Eight made-up scenarios with the correct labels ----------
SCENARIOS = [
    {
        "id": "S1",
        "text": "An attacker reads customer records without permission",
        "labels": {"confidentiality"},
    },
    {
        "id": "S2",
        "text": "A script silently changes invoice amounts in the database",
        "labels": {"integrity"},
    },
    {
        "id": "S3",
        "text": "A flood of requests makes the website unavailable",
        "labels": {"availability"},
    },
    {
        "id": "S4",
        "text": "Ransomware locks all files and the attackers also copy the data",
        "labels": {"confidentiality", "availability"},
    },
    {
        "id": "S5",
        "text": "An intruder steals the customer list and modifies some entries",
        "labels": {"confidentiality", "integrity"},
    },
    {
        "id": "S6",
        "text": "A power cut takes the payment system offline and corrupts half-written records",
        "labels": {"availability", "integrity"},
    },
    {
        "id": "S7",
        "text": "Staff attend a routine safety training session",
        "labels": set(),
    },
    {
        "id": "S8",
        "text": "An employee reads the public company brochure",
        "labels": set(),
    },
]


def classify(text, keywords):
    """Return the SET of CIA labels whose keywords appear in the text."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    lowered = text.lower()
    return {
        label
        for label, words in keywords.items()
        if any(word in lowered for word in words)
    }


def evaluate(keywords, scenarios):
    """Score one configuration with micro-averaged precision, recall and F1.

    Every (scenario, label) pair counts once:
    - tp: label predicted and correct
    - fp: label predicted but not correct (false alarm)
    - fn: correct label that was missed
    exact = number of scenarios whose whole label set was right.
    """
    tp = fp = fn = exact = 0
    for scenario in scenarios:
        predicted = classify(scenario["text"], keywords)
        truth = scenario["labels"]
        tp += len(predicted & truth)
        fp += len(predicted - truth)
        fn += len(truth - predicted)
        if predicted == truth:
            exact += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if (precision + recall)
        else 0.0
    )
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "exact": exact,
        "total": len(scenarios),
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


if __name__ == "__main__":
    print("Standard configuration, labels per scenario:")
    for s in SCENARIOS:
        print(f"{s['id']}: {sorted(classify(s['text'], CONFIGS['standard']))}")

    print()
    print("Comparison of three keyword configurations (micro-averaged over all scenario-label pairs):")
    results = {}
    for name, keywords in CONFIGS.items():
        r = evaluate(keywords, SCENARIOS)
        results[name] = r
        print(
            f"{name:<8} precision={r['precision']:.2f} recall={r['recall']:.2f} "
            f"f1={r['f1']:.2f} exact={r['exact']}/{r['total']} "
            f"(tp={r['tp']} fp={r['fp']} fn={r['fn']})"
        )

    print()
    print(
        f"Observed trade-off: recall {results['minimal']['recall']:.2f} -> "
        f"{results['standard']['recall']:.2f} (minimal to standard); "
        f"precision {results['standard']['precision']:.2f} -> "
        f"{results['broad']['precision']:.2f} (standard to broad)."
    )
    print("Note: tiny made-up fixture; this says nothing about real-world accuracy.")
