#!/usr/bin/env python3
"""Read scenes.json and generate one IndexTTS-2 audio file per scene.

Output layout: <public-dir>/voiceover/<composition-id>/<scene-id>.wav

Every scene MUST specify reference_audio — IndexTTS-2 is zero-shot.
INDEXTTS_REPO env var must point to a cloned + uv-synced index-tts repo.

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


def run_indextts(script: pathlib.Path, text: str, out: pathlib.Path,
                 reference: str, emo_text: Optional[str],
                 emo_audio: Optional[str], emo_alpha: Optional[float]) -> None:
    repo = os.environ.get("INDEXTTS_REPO")
    if not repo:
        print("error: INDEXTTS_REPO env var not set — point it to your index-tts clone.",
              file=sys.stderr)
        print("       See references/indextts-setup.md for one-time setup.",
              file=sys.stderr)
        sys.exit(1)

    cmd = ["uv", "run",
           "--default-index", "https://mirrors.aliyun.com/pypi/simple",
           "--project", repo, "python", str(script),
           "--text", text,
           "--out", str(out),
           "--reference", reference]
    if emo_audio:
        cmd += ["--emo-audio", emo_audio,
                "--emo-alpha", str(emo_alpha if emo_alpha is not None else 1.0)]
    elif emo_text:
        cmd += ["--emo-text", emo_text,
                "--emo-alpha", str(emo_alpha if emo_alpha is not None else 0.6)]
    # IndexTTS pulls some sub-models (facebook/w2v-bert-2.0, nvidia/bigvgan_v2,
    # amphion/MaskGCT, funasr/campplus) at first inference. hf-mirror.com is
    # INCOMPLETE for these — must route real huggingface.co via HTTPS_PROXY.
    # We pass env through; user is expected to set HTTPS_PROXY upstream.
    subprocess.run(cmd, check=True)


def main() -> int:
    p = argparse.ArgumentParser(description="scenes.json → IndexTTS-2 audio files")
    p.add_argument("scenes", help="Path to scenes.json")
    p.add_argument("--composition-id", required=True,
                   help="Remotion composition id (used in output dir)")
    p.add_argument("--public-dir", default="public",
                   help="Remotion public dir (default: ./public)")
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

    # Pre-validate: all scenes need reference_audio
    for scene in scenes:
        if not scene.get("reference_audio"):
            print(f"error: scene {scene.get('id')!r} missing reference_audio "
                  f"(IndexTTS-2 is zero-shot — every scene needs one)",
                  file=sys.stderr)
            return 1
        if scene.get("emo_text") and scene.get("emo_audio"):
            print(f"error: scene {scene.get('id')!r} has both emo_text and emo_audio "
                  f"(mutually exclusive)", file=sys.stderr)
            return 1

    out_dir = pathlib.Path(args.public_dir) / "voiceover" / args.composition_id
    out_dir.mkdir(parents=True, exist_ok=True)

    here = pathlib.Path(__file__).parent
    indextts_script = here / "tts_indextts.py"

    started = time.time()
    summary: List[Tuple[str, str, int]] = []

    for scene in scenes:
        sid = scene["id"]
        text = scene["text"]
        out = out_dir / f"{sid}.wav"

        if args.skip_existing and out.exists() and out.stat().st_size > 0:
            print(f"↷ {sid} (skip; exists at {out})")
            summary.append((sid, str(out), out.stat().st_size))
            continue

        emo_marker = ""
        if scene.get("emo_audio"):
            emo_marker = f" emo_audio={pathlib.Path(scene['emo_audio']).name}"
        elif scene.get("emo_text"):
            emo_marker = f" emo_text={scene['emo_text'][:20]!r}"

        print(f"→ {sid} ({len(text)} chars{emo_marker}) ...")
        scene_started = time.time()
        run_indextts(indextts_script, text, out,
                     reference=scene["reference_audio"],
                     emo_text=scene.get("emo_text"),
                     emo_audio=scene.get("emo_audio"),
                     emo_alpha=scene.get("emo_alpha"))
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
