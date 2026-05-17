#!/usr/bin/env python3
"""Read scenes.json and generate one ChatTTS audio file per scene.

Output layout: <public-dir>/voiceover/<composition-id>/<scene-id>.wav

Failures are fail-fast: the first failing scene halts the run with a non-zero
exit so partial output doesn't get silently used by a downstream Remotion render.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import time
from typing import List, Tuple


def run_chattts(script: pathlib.Path, text: str, out: pathlib.Path, seed: int) -> None:
    subprocess.run(
        [sys.executable, str(script),
         "--text", text,
         "--out", str(out),
         "--seed", str(seed)],
        check=True,
    )


def main() -> int:
    p = argparse.ArgumentParser(description="scenes.json → ChatTTS audio files")
    p.add_argument("scenes", help="Path to scenes.json")
    p.add_argument("--composition-id", required=True,
                   help="Remotion composition id (used in output dir)")
    p.add_argument("--public-dir", default="public",
                   help="Remotion public dir (default: ./public)")
    p.add_argument("--default-seed", type=int, default=42,
                   help="Seed used when a scene omits 'seed' (default 42)")
    p.add_argument("--skip-existing", action="store_true",
                   help="Skip scenes whose output .wav already exists")
    args = p.parse_args()

    scenes_path = pathlib.Path(args.scenes)
    if not scenes_path.exists():
        print(f"error: {scenes_path} not found", file=sys.stderr)
        return 1
    scenes = json.loads(scenes_path.read_text(encoding="utf-8"))
    if not isinstance(scenes, list):
        print(f"error: {scenes_path} must contain a JSON array", file=sys.stderr)
        return 1

    out_dir = pathlib.Path(args.public_dir) / "voiceover" / args.composition_id
    out_dir.mkdir(parents=True, exist_ok=True)

    here = pathlib.Path(__file__).parent
    chattts_script = here / "tts_chattts.py"

    started = time.time()
    summary: List[Tuple[str, str, int]] = []

    for scene in scenes:
        sid = scene["id"]
        text = scene["text"]
        seed = scene.get("seed", args.default_seed)
        out = out_dir / f"{sid}.wav"

        if args.skip_existing and out.exists() and out.stat().st_size > 0:
            print(f"↷ {sid} (skip; exists at {out})")
            summary.append((sid, str(out), out.stat().st_size))
            continue

        print(f"→ {sid} ({len(text)} chars, seed={seed}) ...")
        scene_started = time.time()
        run_chattts(chattts_script, text, out, seed=seed)
        elapsed = time.time() - scene_started
        size = out.stat().st_size
        print(f"✓ {sid} → {out} ({size:,} bytes, {elapsed:.1f}s)")
        summary.append((sid, str(out), size))

    total = time.time() - started
    print()
    print(f"=== summary: {len(summary)} scenes in {total:.1f}s ===")
    for sid, path, size in summary:
        print(f"  {sid:30s} {size:>10,} bytes  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
