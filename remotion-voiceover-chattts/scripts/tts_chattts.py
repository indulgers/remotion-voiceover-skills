#!/usr/bin/env python3
"""Generate a single audio file with ChatTTS (local).

Output: 24kHz mono WAV (IEEE float32) via scipy — no torchaudio backend dependency.
Voice consistency: fixed seed → deterministic speaker embedding.
"""
import argparse
import os
import sys

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

import numpy as np
import torch
from scipy.io import wavfile

import ChatTTS


def main() -> int:
    p = argparse.ArgumentParser(description="ChatTTS single-scene synthesizer")
    p.add_argument("--text", required=True, help="Text to synthesize")
    p.add_argument("--out", required=True, help="Output .wav path")
    p.add_argument("--seed", type=int, default=42, help="Speaker seed for voice consistency")
    p.add_argument("--temperature", type=float, default=0.3)
    p.add_argument("--top-p", type=float, default=0.7)
    p.add_argument("--top-k", type=int, default=20)
    args = p.parse_args()

    chat = ChatTTS.Chat()
    chat.load(compile=False)

    torch.manual_seed(args.seed)
    spk = chat.sample_random_speaker()

    params = ChatTTS.Chat.InferCodeParams(
        spk_emb=spk,
        temperature=args.temperature,
        top_P=args.top_p,
        top_K=args.top_k,
    )

    wavs = chat.infer([args.text], params_infer_code=params)
    wav = wavs[0]
    if wav.ndim > 1:
        wav = wav.squeeze()
    wav = np.clip(wav, -1.0, 1.0).astype(np.float32)

    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    wavfile.write(args.out, 24000, wav)
    print(f"saved {args.out} samples={wav.shape[-1]} dur={wav.shape[-1]/24000:.2f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
