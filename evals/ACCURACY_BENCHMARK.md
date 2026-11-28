# Accuracy Benchmark Protocol

Do not advertise a fixed accuracy percentage without a reproducible evaluation.

For each benchmark version, record:
- benchmark ID and date
- number of cases and domain distribution
- exact model/provider and configuration
- success rubric and severity weighting
- pass count, failure count, and score
- false-positive/false-negative rates where relevant
- regressions compared with prior benchmark
- cases not covered and confidence limitations

Suggested score: weighted acceptance-criterion pass rate, with critical safety/security failures counted as benchmark failure regardless of aggregate percentage. A 99% score requires enough representative cases and repeated runs; it is not an absolute correctness guarantee.
