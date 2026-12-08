from pathlib import Path

import pytest

from src.retrieval.index_manifest import (
    IndexManifest,
    ManifestValidationError,
    validate_manifest,
)


@pytest.mark.unit
def test_valid_manifest_verifies_hashed_artifacts(tmp_path: Path):
    artifact = tmp_path / "index.faiss"
    artifact.write_bytes(b"synthetic index")
    manifest = IndexManifest.create(
        source_fingerprint="source", embedding_model="test-model", artifacts=[artifact]
    )
    manifest.write(tmp_path / "manifest.json")

    assert validate_manifest(tmp_path, "test-model").document_count == 0


@pytest.mark.unit
def test_manifest_rejects_checksum_and_model_mismatches(tmp_path: Path):
    artifact = tmp_path / "index.faiss"
    artifact.write_bytes(b"synthetic index")
    manifest = IndexManifest.create("source", "test-model", [artifact])
    manifest.write(tmp_path / "manifest.json")
    with pytest.raises(ManifestValidationError, match="embedding model mismatch"):
        validate_manifest(tmp_path, "other-model")

    artifact.write_bytes(b"tampered")
    with pytest.raises(ManifestValidationError, match="invalid artifact"):
        validate_manifest(tmp_path, "test-model")
