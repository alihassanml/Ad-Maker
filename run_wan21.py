"""Wan 2.1 T2V 1.3B: fast text -> video drafts (480p, 16 fps). Needs run_wan.py in the same folder
(it reuses Wan 2.2's text encoder, which is the same umT5 model).

  python run_wan21.py "ocean waves rolling onto a sandy beach at sunset, slow pan, cinematic"
  python run_wan21.py "..." --vertical --seconds 3
"""
import argparse
import os
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import torch  # noqa: E402
from diffusers import AutoencoderKLWan, UniPCMultistepScheduler, WanPipeline, WanTransformer3DModel  # noqa: E402
from diffusers.utils import export_to_video  # noqa: E402

from run_wan import BASE as WAN22_BASE  # noqa: E402  (text encoder + tokenizer live there)
from run_wan import MODELS, NEGATIVE, encode, free  # noqa: E402

DIR = MODELS / "Wan2.1-T2V-1.3B"
TRANSFORMER = DIR / "split_files" / "diffusion_models" / "wan2.1_t2v_1.3B_bf16.safetensors"
VAE = DIR / "split_files" / "vae" / "wan_2.1_vae.safetensors"
FPS = 16
DTYPE = torch.bfloat16


def load_pipe(device, transformer_dir=None):
    t = time.time()
    if transformer_dir:  # tests only
        transformer = WanTransformer3DModel.from_pretrained(transformer_dir, torch_dtype=DTYPE)
    else:
        transformer = WanTransformer3DModel.from_single_file(str(TRANSFORMER), config=str(DIR),
                                                             subfolder="transformer", torch_dtype=DTYPE)
    vae = AutoencoderKLWan.from_single_file(str(VAE), config=str(DIR), subfolder="vae", torch_dtype=torch.float32)
    scheduler = UniPCMultistepScheduler.from_pretrained(DIR, subfolder="scheduler")
    pipe = WanPipeline(tokenizer=None, text_encoder=None, vae=vae, transformer=transformer, scheduler=scheduler)
    pipe.vae.enable_tiling()
    if device.type == "cuda":
        pipe.enable_model_cpu_offload()  # 1.3B fits on an 8 GB card
    print(f"[2/2] Wan 2.1 1.3B loaded in {time.time() - t:.0f}s")
    return pipe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--vertical", action="store_true", help="480x832 (9:16) instead of 832x480")
    ap.add_argument("--seconds", type=float, default=5.0, help="up to 5")
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--guidance", type=float, default=5.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--negative", default=NEGATIVE)
    ap.add_argument("--out", default="outputs")
    ap.add_argument("--transformer-dir", help=argparse.SUPPRESS)
    ap.add_argument("--te-base", default=str(WAN22_BASE), help=argparse.SUPPRESS)
    ap.add_argument("--size", help=argparse.SUPPRESS)
    ap.add_argument("--cpu", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()

    w, h = (480, 832) if a.vertical else (832, 480)
    if a.size:
        w, h = (int(x) for x in a.size.lower().split("x"))
    frames = max(5, min(81, int(round(a.seconds * FPS / 4)) * 4 + 1))
    device = torch.device("cpu") if a.cpu else torch.device("cuda")
    if device.type == "cuda" and not torch.cuda.is_available():
        raise SystemExit("GPU not found - run check_env.py")
    need = [Path(a.te_base) / "text_encoder", DIR / "transformer" / "config.json", DIR / "vae" / "config.json", VAE]
    if not a.transformer_dir:
        need.append(TRANSFORMER)
    missing = [str(p) for p in need if not p.exists()]
    if missing:
        raise SystemExit("Missing:\n  " + "\n  ".join(missing) + "\nSee the download commands for Wan 2.1 1.3B.")

    print(f"Wan 2.1 1.3B text -> video, {w}x{h}, {frames} frames ({frames / FPS:.1f}s), {a.steps} steps")
    pe, ne = encode(a.prompt, a.negative, a.te_base, device)
    pipe = load_pipe(device, a.transformer_dir)
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()
    t = time.time()
    with torch.no_grad():
        video = pipe(prompt_embeds=pe.to(device), negative_prompt_embeds=ne.to(device), width=w, height=h,
                     num_frames=frames, num_inference_steps=a.steps, guidance_scale=a.guidance,
                     generator=torch.Generator("cpu").manual_seed(a.seed)).frames[0]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"wan21_{time.strftime('%Y%m%d_%H%M%S')}_s{a.seed}.mp4"
    export_to_video(video, str(path), fps=FPS)
    vram = f", peak VRAM {torch.cuda.max_memory_allocated() / 2**30:.1f} GB" if device.type == "cuda" else ""
    print(f"{path}  ({time.time() - t:.0f}s{vram})")
    del pipe
    free()


if __name__ == "__main__":
    main()
