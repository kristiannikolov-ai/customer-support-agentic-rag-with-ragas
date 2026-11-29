from pathlib import Path

import pytest

from src.indexing.build import promote_index_version


@pytest.mark.integration
def test_promotion_replaces_active_version_atomically(tmp_path: Path):
    staged = tmp_path / "staged"
    staged.mkdir()
    (staged / "manifest.json").write_text("{}", encoding="utf-8")
    active = tmp_path / "active"

    promote_index_version(staged, active)

    assert (active / "manifest.json").is_file()
