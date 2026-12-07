# Curated evaluation benchmark

`golden_cases.jsonl` is a versioned, synthetic benchmark for the customer-support workflow. It intentionally contains common support requests, a no-evidence request, an off-topic request, and unsafe input. It contains no customer records or licensed source text.

Each line has a stable `case_id`, a `category`, a `question`, and an optional expected `reference`. The mocked runner in CI checks contract shape and outcomes. Credentialed RAGAS scoring is a manual or scheduled job and must record the benchmark revision, code revision, provider/model, and active index version.

Thresholds are not enforced in CI until product ownership approves them. Until then, reports are diagnostic release evidence.
