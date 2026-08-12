"""Tests for sample_archive.py."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "tools" / "scripts"


def test_sample_archive_generation(tmp_path: Path) -> None:
    """Generate a sample archive and verify structure and validation."""
    output_dir = tmp_path / "sample-out"
    count = 4

    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "sample_archive.py"), "--output", str(output_dir), "--count", str(count)],
        capture_output=True, text=True
    )
    assert result.returncode == 0, f"Script failed: {result.stderr}"
    assert "validated successfully" in result.stdout.lower()

    base_dir = output_dir / "accounts" / "demo_user" / "tweets" / "2026" / "2026-08"
    assert base_dir.is_dir()

    item_dirs = sorted(base_dir.iterdir())
    assert len(item_dirs) == count

    first_item = item_dirs[0]
    assert (first_item / "tweet.json").is_file()
    assert (first_item / "media" / "images" / "01.png").is_file()

    with open(first_item / "tweet.json", encoding="utf-8") as f:
        data = json.load(f)
    assert data["author_handle"] == "demo_user"
    assert len(data["media"]) == 1
    assert data["media"][0]["file"] == "01.png"

    for item_dir in item_dirs[1:]:
        with open(item_dir / "tweet.json", encoding="utf-8") as f:
            d = json.load(f)
        assert len(d["media"]) == 0


def test_sample_archive_default_args(tmp_path: Path) -> None:
    """Test default arguments (output dir and count)."""
    env = {"HOME": str(tmp_path), "USERPROFILE": str(tmp_path)}
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "sample_archive.py")],
        capture_output=True, text=True,
        cwd=str(tmp_path),
        env=env
    )
    assert result.returncode == 0
    out_dir = tmp_path / "sample-archive"
    assert out_dir.is_dir()
