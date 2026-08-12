#!/usr/bin/env python3
"""Generate a synthetic sample archive for demos and onboarding."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def create_placeholder_png(path: Path) -> None:
    """Create a minimal 1x1 pixel PNG placeholder."""
    from PIL import Image
    img = Image.new("RGB", (100, 100), color=(0, 0, 255))
    img.save(path)


def generate_sample_archive(output_dir: str, count: int) -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    handle = "demo_user"
    year = "2026"
    month = "2026-08"
    base_dir = out / "accounts" / handle / "tweets" / year / month
    base_dir.mkdir(parents=True, exist_ok=True)

    texts = [
        "Exploring local-first archiving for research. #dataprivacy #research",
        "Testing the agent bundle export pipeline. Synthetic data is perfect for demos!",
        "Quick note on provenance: every exported bundle should trace back to its source.",
        "Archiving workflows should be transparent and auditable by design.",
        "Agent-ready bundles make it easy to feed context to LLMs securely."
    ]

    for i in range(count):
        day = i + 1
        ts = f"2026080{day}_100000"
        tweet_id = f"900000000{i}"
        item_dir = base_dir / f"{ts}_{tweet_id}"
        item_dir.mkdir(parents=True, exist_ok=True)

        tweet_json = {
            "tweet_id": tweet_id,
            "tweet_url": f"https://x.com/{handle}/status/{tweet_id}",
            "author_handle": handle,
            "datetime_utc": f"2026-08-0{day}T10:00:00Z",
            "datetime_local": f"2026-08-0{day}T18:00:00+08:00",
            "text": texts[i % len(texts)],
            "media": [],
            "exports": [],
            "components": ["text"],
            "replies": []
        }

        if i == 0:
            media_dir = item_dir / "media" / "images"
            media_dir.mkdir(parents=True, exist_ok=True)
            png_path = media_dir / "01.png"
            create_placeholder_png(png_path)
            tweet_json["media"] = [{"file": "01.png", "type": "image", "alt_text": "placeholder blue square"}]
            tweet_json["components"] = ["text", "images"]

        tweet_json_path = item_dir / "tweet.json"
        with open(tweet_json_path, "w", encoding="utf-8") as f:
            json.dump(tweet_json, f, indent=2, ensure_ascii=False)

    scripts_dir = Path(__file__).resolve().parent
    validate_script = scripts_dir / "tweet_validate.py"
    validate_target = out / "accounts"
    print(f"Validating generated archive at {validate_target}...")
    result = subprocess.run(
        [sys.executable, str(validate_script), str(validate_target)],
        capture_output=True, text=True
    )
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)
    if result.returncode != 0:
        print("Validation failed.", file=sys.stderr)
        sys.exit(1)
    print("Sample archive generated and validated successfully.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a synthetic sample archive for demos.")
    parser.add_argument("--output", default="./sample-archive", help="Output directory (default: ./sample-archive)")
    parser.add_argument("--count", type=int, default=3, help="Number of synthetic items to generate (default: 3)")
    args = parser.parse_args()
    generate_sample_archive(args.output, args.count)


if __name__ == "__main__":
    main()
