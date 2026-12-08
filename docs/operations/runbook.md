# Operations runbook

## Configuration and secrets

| Setting | Use |
| --- | --- |
| `INDEX_ARTIFACT_DIR` | Host path to an approved immutable version. Compose mounts it read-only at `/app/index`. Give UID 10001 read and directory traversal access. |
| `FAISS_INDEX_PATH` | API filesystem path. Compose sets it to `/app/index`. For a host-run API, set it to the approved version directory. |
| `EMBEDDINGS_MODEL_NAME` | Must match the index manifest. Provision an approved model in staging and record its revision. |
| `OLLAMA_HOST`, `OLLAMA_MODEL_NAME` | Address and model for the separately provisioned Ollama service. Compose defaults to the host gateway. A host Ollama bound only to loopback may require a different container-reachable address. Keep Ollama private. |
| `CORS_ORIGINS` | Comma-separated approved browser origins. Empty by default. |
| `OPENAI_API_KEY` | Inject through the environment from a secret manager for approved credentialed workflows such as manual RAGAS. The default Compose API does not receive it. |

Use environment-specific secret storage and restrict access to the release operator and service identity as needed. Keep `.env` local and private. Never pass secrets as build arguments or put them in the image, index, logs, or CI artifacts. Keep tracing of customer content off unless retention and access are approved.

## Staging procedure

1. Keep the environment private. Record the candidate commit, image digest, validated index version and hashes, provider/model, benchmark revision, and previous working image/index pair.
2. Verify the CI quality, dependency audit, and container smoke jobs on that commit. Have the repository owner configure those jobs as required checks on the release branch.
3. Configure the private gateway and approved auth/rate limits. Set `INDEX_ARTIFACT_DIR` to the immutable artifact path and provision the required model. See [index release and rollback](index-release.md).
4. Deploy the candidate image by digest. Probe `/live` for liveness and `/ready` before routing traffic. `/ready` currently reflects workflow initialization. Use a synthetic `POST /answer` check with an expected outcome to verify the provider and retrieval path through the gateway.
5. Capture the benchmark scores for faithfulness, context recall, factual correctness, outcomes, and latency. Record the model and index paired with that report. A mocked report is evidence for the evaluation contract only.

For an offline staging deployment, provision the approved embedding snapshot
as a versioned directory with verified hashes. Supply a Compose override
that mounts that directory read-only at `/models/support-embeddings` and sets
`EMBEDDINGS_MODEL_NAME=/models/support-embeddings` and `HF_HUB_OFFLINE=1` on
`bot-api`. Use the same model path in the builder and manifest. Record the
snapshot digest separately because the path identifies its mount point.

Install optional evaluation dependencies with `uv sync --locked --group evaluation`
on the evaluation worker. Keep benchmark credentials scoped to that worker.

## Observe and rehearse

| Check | Evidence to record |
| --- | --- |
| Monitoring and alerts | Export gateway request rate, error rate and latency, readiness failures, synthetic outcome, CPU, memory, and restarts. Confirm alerts reach the on-call owner. Use request IDs to correlate redacted records. Verify any missing service metrics before making them launch criteria. |
| SLO baseline | Record availability, p50/p95/p99 latency, and outcome distribution for the representative staging workload. Have the product and operations owners approve the measurement window, targets, and alert thresholds against this baseline. |
| Soak | Propose 24 hours at representative staging load. Record start/end, traffic profile, restarts, resource trends, dependency failures, and target breaches. Agree the window before the run. |
| Capacity | Step through expected and peak concurrency with synthetic requests. Include a short burst and a provider outage. Record throughput, latency, errors, resource limits, and recovery. |
| Rollback drill | Restore the previous image and index pair in staging. Recreate containers, gate on readiness and the synthetic answer, and record time to recovery and who approved the drill. |

## Incident response

1. Page the on-call owner. Capture UTC timestamps, request IDs, image/index versions, and metrics. Keep payloads, prompts, and secrets out of the incident record.
2. If liveness fails, check startup and resource events. If readiness fails, remove the replica from traffic and verify the mounted path, artifact provenance, permissions, manifest, and embedding model. If only the synthetic answer fails, check the provider separately.
3. Pause rollout or route traffic to the last verified image/index pair. For suspected data exposure, restrict access, preserve approved evidence, revoke affected credentials, and notify the security owner.
4. Confirm service health and the synthetic answer after recovery. Record the impact, mitigation, recovery time, and follow-up owner.

## Launch decision

Status is **pending**. Record an explicit decision from the product, security, and operations owners with links to the required CI jobs, credentialed evaluation, staging baseline, soak, capacity run, and rollback drill. Confirm approved authentication, data handling, support scope, quality and SLO thresholds, and index promotion ownership. See [threat model](../security/threat-model.md) for known blockers.
