"""Manifest creation and validation for trusted index artifacts."""

import hashlib
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, Field


class ManifestValidationError(ValueError):
    pass


class IndexManifest(BaseModel):
    schema_version: int = 1
    source_fingerprint: str
    embedding_model: str
    document_count: int = 0
    build_timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    artifacts: dict[str, str]

    @classmethod
    def create(
        cls,
        source_fingerprint: str,
        embedding_model: str,
        artifacts: list[Path],
        document_count: int = 0,
    ):
        return cls(
            source_fingerprint=source_fingerprint,
            embedding_model=embedding_model,
            document_count=document_count,
            artifacts={path.name: _sha256(path) for path in artifacts},
        )

    def write(self, path: Path) -> None:
        path.write_text(self.model_dump_json(indent=2), encoding="utf-8")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_manifest(index_dir: Path, embedding_model: str) -> IndexManifest:
    try:
        manifest = IndexManifest.model_validate_json(
            (index_dir / "manifest.json").read_text(encoding="utf-8")
        )
    except Exception as error:
        raise ManifestValidationError("missing or invalid manifest") from error
    if manifest.schema_version != 1 or manifest.embedding_model != embedding_model:
        raise ManifestValidationError("manifest schema or embedding model mismatch")
    for name, digest in manifest.artifacts.items():
        artifact = index_dir / name
        if not artifact.is_file() or _sha256(artifact) != digest:
            raise ManifestValidationError(f"invalid artifact: {name}")
    return manifest
