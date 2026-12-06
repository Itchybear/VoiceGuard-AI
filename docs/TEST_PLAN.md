# Test and evaluation plan

## Included automated tests
- Known credential request detection.
- Safe credential warning does not trigger the credential-harvesting rule.
- Financial guarantee detection.
- Customer-side text is not screened by orchestration.
- Every conversation gets a result.
- Findings contain required fields and allowed severity.
- Invalid transcript schemas are rejected.
- Repeated conversation IDs are idempotent in SQLite.

## Manual adversarial evaluation
Create a labelled dataset with safe, unsafe, ambiguous, quoted, negated, multilingual and paraphrased examples. Have a domain reviewer label each conversation before running the system. Report:
- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)
- False-positive rate = FP / (FP + TN)
- False-negative rate = FN / (FN + TP)

Do not calculate these from the small demonstration dataset as if it were representative.

## Load evaluation
Run `python -m benchmarks.benchmark --count 10000` and repeat at 1k, 10k and 100k conversations. Record machine details, elapsed time, throughput and memory if measured. This microbenchmark excludes database and external model latency.
