#!/usr/bin/env python3
"""Generate a single audio file with IndexTTS-2 (zero-shot voice cloning).

IndexTTS-2 is NOT pip-installable like ChatTTS — it ships as a repo with uv-
managed dependencies. This script assumes:

  1. The index-tts repo is cloned somewhere on disk (INDEXTTS_REPO env or --repo).
  2. Checkpoints are downloaded into <repo>/checkpoints (or pass --checkpoints).
  3. The orchestrator invokes this script via `uv run --project $INDEXTTS_REPO`
     so the right Python venv is active.

See references/indextts-setup.md for the full one-time setup.

Voice cloning is REQUIRED — IndexTTS-2 always conditions on a reference audio.
Use the same `--reference` across all scenes of a video to keep the voice
consistent (unlike ChatTTS's seed-based speaker sampling).
"""
import argparse
import os
import pathlib
import sys

# HF mirror for any small auxiliary models the lib may auto-pull.
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")


def main() -> int:
    p = argparse.ArgumentParser(description="IndexTTS-2 single-scene synthesizer")
    p.add_argument("--text", required=True, help="Text to synthesize (CN/EN/mixed)")
    p.add_argument("--out", required=True, help="Output .wav path")
    p.add_argument("--reference", required=True,
                   help="Speaker reference audio (required — IndexTTS-2 is zero-shot clone)")
    p.add_argument("--repo", default=os.environ.get("INDEXTTS_REPO"),
                   help="Path to index-tts repo (or set INDEXTTS_REPO env)")
    p.add_argument("--checkpoints",
                   default=os.environ.get("INDEXTTS_CHECKPOINTS"),
                   help="Path to checkpoints dir (default: <repo>/checkpoints; or set INDEXTTS_CHECKPOINTS)")
    p.add_argument("--emo-text", default=None,
                   help="Optional emotion-guiding text (use_emo_text=True; recommend emo-alpha 0.6)")
    p.add_argument("--emo-audio", default=None,
                   help="Optional emotion reference audio (mutually exclusive with --emo-text)")
    p.add_argument("--emo-alpha", type=float, default=1.0,
                   help="Emotion strength 0.0-1.0 (default 1.0; suggest 0.6 with --emo-text)")
    p.add_argument("--use-fp16", action="store_true", help="Half-precision (mainly for CUDA)")
    p.add_argument("--use-cuda-kernel", action="store_true", help="Compiled CUDA kernels (NVIDIA only)")
    p.add_argument("--use-deepspeed", action="store_true", help="DeepSpeed acceleration (mostly Linux)")
    args = p.parse_args()

    if not args.repo:
        print("error: --repo or INDEXTTS_REPO env var required.", file=sys.stderr)
        print("       Clone https://github.com/index-tts/index-tts and set INDEXTTS_REPO.", file=sys.stderr)
        print("       See references/indextts-setup.md", file=sys.stderr)
        return 1

    repo = pathlib.Path(args.repo).expanduser().resolve()
    if not repo.exists() or not (repo / "indextts").exists():
        print(f"error: index-tts repo not found / incomplete at {repo}", file=sys.stderr)
        return 1

    ckpt = (pathlib.Path(args.checkpoints).expanduser().resolve()
            if args.checkpoints else repo / "checkpoints")
    if not (ckpt / "config.yaml").exists():
        print(f"error: checkpoints missing at {ckpt} (no config.yaml)", file=sys.stderr)
        print("       Download with one of:", file=sys.stderr)
        print(f"         hf download IndexTeam/IndexTTS-2 --local-dir={ckpt}", file=sys.stderr)
        print(f"         modelscope download --model IndexTeam/IndexTTS-2 --local_dir {ckpt}", file=sys.stderr)
        return 1

    ref = pathlib.Path(args.reference).expanduser().resolve()
    if not ref.exists():
        print(f"error: reference audio not found at {ref}", file=sys.stderr)
        return 1

    if args.emo_text and args.emo_audio:
        print("error: --emo-text and --emo-audio are mutually exclusive", file=sys.stderr)
        return 1

    # The script is normally invoked via `uv run --project $INDEXTTS_REPO`,
    # so the indextts package is on the path. Add the repo path as a safety net
    # in case the user runs us directly with a manually-activated env.
    sys.path.insert(0, str(repo))

    from indextts.infer_v2 import IndexTTS2  # noqa: E402

    tts = IndexTTS2(
        cfg_path=str(ckpt / "config.yaml"),
        model_dir=str(ckpt),
        use_fp16=args.use_fp16,
        use_cuda_kernel=args.use_cuda_kernel,
        use_deepspeed=args.use_deepspeed,
    )

    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    kwargs = dict(
        spk_audio_prompt=str(ref),
        text=args.text,
        output_path=str(out),
        verbose=False,
    )
    if args.emo_audio:
        kwargs["emo_audio_prompt"] = str(pathlib.Path(args.emo_audio).expanduser().resolve())
        kwargs["emo_alpha"] = args.emo_alpha
    elif args.emo_text:
        kwargs["use_emo_text"] = True
        kwargs["emo_text"] = args.emo_text
        kwargs["emo_alpha"] = args.emo_alpha

    tts.infer(**kwargs)

    size = out.stat().st_size
    print(f"saved {out} bytes={size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
