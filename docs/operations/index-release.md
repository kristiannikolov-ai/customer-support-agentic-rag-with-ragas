# Index release and rollback

Only the designated index release owner may promote an artifact. Build in an isolated job using an approved licensed source. Record its fingerprint, embedding model and revision, builder revision, document count, and hashes for every runtime file. Retain the report, provenance, and immutable candidate directory in a restricted artifact store.

## Validate and promote

1. Stage the candidate under a new version identifier. Verify its origin against an independently approved digest or signature. Checksums inside a manifest detect corruption and need a separate trust source.
2. Ensure the manifest lists the complete expected file set and matches the configured embedding model. Check the manifest and hashes without loading the vector store:

   ```bash
   uv run --locked python -c 'import sys; from pathlib import Path; from src.retrieval.index_manifest import validate_manifest; print(validate_manifest(Path(sys.argv[1]), sys.argv[2]).document_count)' /path/to/immutable-version sentence-transformers/all-MiniLM-L6-v2
   ```

3. Verify that the exact runtime image can load the staged artifact and answer a synthetic question with expected retrieved evidence. Record the benchmark and approval against that image and artifact pair.
4. Update the staging deployment's `INDEX_ARTIFACT_DIR` to the new version, recreate the API with the version directory mounted read-only, and route traffic only after readiness and a synthetic answer pass. Retain the previous verified image, index, and model configuration.

The current preprocessing command produces an unmanifested, pickle-backed artifact. The API requires manifest validation and blocks pickle deserialization. A successful manifest check alone cannot make the legacy artifact loadable. Keep promotion on hold until the builder and loader share a verified safe format. Avoid running preprocessing against any active mount.

## Rollback

Pause traffic to the failed deployment. Restore the recorded image digest, previous immutable volume source, and matching model settings. Recreate the API so the mount and in-memory retriever both switch. Confirm `/ready` and the synthetic request before restoring traffic. Record the recovered versions and elapsed time. Keep suspect artifacts isolated for investigation.
