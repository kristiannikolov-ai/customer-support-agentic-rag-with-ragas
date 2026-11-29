"""Index artifact staging and promotion helpers."""

import os
from pathlib import Path


def promote_index_version(staged_dir: Path, active_dir: Path) -> None:
    """Atomically promote a fully validated staged directory when no active version exists."""
    if not (staged_dir / "manifest.json").is_file():
        raise ValueError("staged index requires a manifest")
    active_dir.parent.mkdir(parents=True, exist_ok=True)
    if active_dir.exists():
        raise FileExistsError(
            "active index replacement requires an explicit retention policy"
        )
    os.replace(staged_dir, active_dir)
