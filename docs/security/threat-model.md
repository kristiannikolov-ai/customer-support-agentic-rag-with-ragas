# Threat model and launch blockers

The main trust boundaries are the public client to private gateway, gateway to API, API to model provider, and release job to the read-only index mount. The index contains source material and should follow the same access and retention policy as that material.

| Threat | Control and remaining evidence |
| --- | --- |
| Prompt injection or unsafe model output | Input and output scanners and typed workflow outcomes exist. Verify scanner semantics and fail-closed paths on representative synthetic cases before launch. |
| Poisoned, replaced, or corrupted index | Restrict artifact writers, verify origin independently, validate hashes, and mount the selected version read-only. Complete the safe builder-to-loader contract and verify artifact loading in staging. |
| Data and secret disclosure | Keep secrets out of the build context and inject them only where needed. Limit provider egress and restrict telemetry access. Audit application errors, request ID handling, provider traces, and logs with synthetic data before using customer records. |
| Denial of service | Set gateway limits for request size, rate and concurrency. Measure provider timeout/recovery and API capacity in staging. Configuration flags in this application do not enforce gateway policy. |
| Unauthorized API use | Compose binds to loopback. Keep the API and Ollama private and require approved gateway authentication before any public exposure. CORS controls browser access, and callers still require authentication. |
| Dependency or image compromise | Build from locked Python dependencies, audit the runtime set, and verify CI on the release commit. Record the demonstrated image digest and approve the base image and its scan results before staging promotion. |

The owner must approve allowed callers, supported support domains and languages, allowed data classes and provider routes, retention rules, security and quality thresholds, and the index release owner. Keep public launch blocked until the required evidence and approvals are recorded in the [operations runbook](../operations/runbook.md).
