#!/usr/bin/env python3
"""Read scenes.json and generate one VoxCPM audio file per scene.

Output layout: <public-dir>/voiceover/<composition-id>/<scene-id>.mp3

VoxCPM is called via the public HuggingFace Space `openbmb/VoxCPM-Demo`.
HTTPS_PROXY is typically required on CN networks because *.hf.space is unstable
without proxy routing.

Failures are fail-fast: the first failing scene halts the run with a non-zero
exit so partial output doesn't get silently used by a downstream Remotion render.
"""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time
from typing import List, Optional, Tuple


def run_voxcpm(script: pathlib.Path, text: str, out: pathlib.Path,
               reference: Optional[str], proxy: str) -> None:
    cmd = ["npx", "-y", "tsx", str(script),
           "--text", text,
           "--out", str(out)]
    if reference:
        cmd += ["--reference", reference]
    env = {**os.environ, "HTTPS_PROXY": proxy, "HTTP_PROXY": proxy}
    subprocess.run(cmd, env=env, check=True)


def main() -> int:
    p = argparse.ArgumentParser(description="scenes.json → VoxCPM audio files")
    p.add_argument("scenes", help="Path to scenes.json")
    p.add_argument("--composition-id", required=True,
                   help="Remotion composition id (used in output dir)")
    p.add_argument("--public-dir", default="public",
                   help="Remotion public dir (default: ./public)")
    p.add_argument("--proxy", default="http://127.0.0.1:7890",
                   help="HTTPS_PROXY for *.hf.space calls (default Clash port)")
    p.add_argument("--skip-existing", action="store_true",
                   help="Skip scenes whose output .mp3 already exists")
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
    voxcpm_script = here / "tts_voxcpm.mts"

    started = time.time()
    summary: List[Tuple[str, str, int]] = []

    for scene in scenes:
        sid = scene["id"]
        text = scene["text"]
        out = out_dir / f"{sid}.mp3"
        reference = scene.get("reference_audio")

        if args.skip_existing and out.exists() and out.stat().st_size > 0:
            print(f"↷ {sid} (skip; exists at {out})")
            summary.append((sid, str(out), out.stat().st_size))
            continue

        ref_marker = f" ref={pathlib.Path(reference).name}" if reference else " (no ref, will use English fallback)"
        print(f"→ {sid} ({len(text)} chars{ref_marker}) ...")
        scene_started = time.time()
        run_voxcpm(voxcpm_script, text, out, reference=reference, proxy=args.proxy)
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
