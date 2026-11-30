# R34-T049: CIA scenario classification (evaluation experiment)

Related lesson: [1.1 The CIA triad and other key concepts](../../1.1%20The%20CIA%20triad%20and%20other%20key%20concepts.md)

## What this shows
A small keyword classifier labels a short security scenario with the CIA triad
properties it affects:

- Unauthorized reading -> confidentiality
- Altered records -> integrity
- Unavailable service -> availability

One scenario can affect more than one property, so the classifier returns a
**set** of labels and keeps every applicable one (multi-label classification).

## The experiment
Three controlled configurations are compared. They differ only in the size of
their keyword lists: minimal, standard and broad. Each is scored on 8 made-up
scenarios (6 with labels, 2 with none).

The metric is micro-averaged precision, recall and F1 over every
(scenario, label) pair, plus the number of scenarios whose whole label set was
exactly right.

- Precision: of the labels predicted, how many were correct.
- Recall: of the correct labels, how many were found.

## Results on this fixture
| Configuration | Precision | Recall | F1   | Exact |
|---------------|-----------|--------|------|-------|
| minimal       | 1.00      | 0.33   | 0.50 | 5/8   |
| standard      | 1.00      | 1.00   | 1.00 | 8/8   |
| broad         | 0.82      | 1.00   | 0.90 | 6/8   |

Observed trade-off: going from minimal to standard raises recall from 0.33 to
1.00, because the minimal list misses all three multi-label scenarios. Going
from standard to broad lowers precision from 1.00 to 0.82, because generic
words such as "reads" and "records" cause 2 false alarms (an extra integrity
label on S1, and a confidentiality label on the harmless S8).

## Files
- example.py: the classifier, the three configurations, the 8 scenarios and
  the scoring function.
- test_example.py: tests for the three label rules, multi-label output,
  boundary cases, invalid input, each configuration's scores and the trade-off.

## How to run
Only the Python 3 standard library is needed.

    python3 applied-labs/r34-t049/example.py
    python3 -m unittest discover -s ./applied-labs/r34-t049 -p "test_*.py"

## Expected output of example.py
    Standard configuration, labels per scenario:
    S1: ['confidentiality']
    S2: ['integrity']
    S3: ['availability']
    S4: ['availability', 'confidentiality']
    S5: ['confidentiality', 'integrity']
    S6: ['availability', 'integrity']
    S7: []
    S8: []

    Comparison of three keyword configurations (micro-averaged over all scenario-label pairs):
    minimal  precision=1.00 recall=0.33 f1=0.50 exact=5/8 (tp=3 fp=0 fn=6)
    standard precision=1.00 recall=1.00 f1=1.00 exact=8/8 (tp=9 fp=0 fn=0)
    broad    precision=0.82 recall=1.00 f1=0.90 exact=6/8 (tp=9 fp=2 fn=0)

    Observed trade-off: recall 0.33 -> 1.00 (minimal to standard); precision 1.00 -> 0.82 (standard to broad).
    Note: tiny made-up fixture; this says nothing about real-world accuracy.

## Limitations (this is a SIMULATION)
- The 8 scenarios are fictional and very small; the numbers describe this
  fixture only and say nothing about real-world accuracy.
- The standard keywords were chosen while looking at these same scenarios, so
  its perfect score would not carry over to new text.
- Keyword matching cannot understand meaning, negation or context.
- No trained model, real system, cloud service or hardware is involved.
