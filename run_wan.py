"""Wan 2.2 TI2V 5B: text -> video, or image -> video. Made for 8 GB VRAM + 16 GB RAM.

Stage 1: the 11 GB text encoder is split between GPU and RAM, encodes the prompt, then is removed.
Stage 2: the GGUF Q8 video model + VAE make the clip.

Examples (venv active):
  python run_wan.py "a cup of chai on a wooden table, steam rising, slow push in, morning light"
  python run_wan.py "the steam slowly rises, the camera pushes in" --image outputs\\chai.png
  python run_wan.py "..." --preset final          (1280x704, slower, better)
  python run_wan.py "..." --vertical              (9:16 for ads)
  python run_wan.py "..." --seconds 3            (shorter = faster)
"""
import argparse
import gc
import os
import tempfile
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")

import torch  # noqa: E402
from diffusers import (AutoencoderKLWan, GGUFQuantizationConfig, WanImageToVideoPipeline,  # noqa: E402
                       WanPipeline, WanTransformer3DModel)
from diffusers.utils import export_to_video, load_image  # noqa: E402

MODELS = Path(os.environ.get("AI_MODELS") or Path(__file__).resolve().parent / "models")  # models\ next to this script
BASE = MODELS / "Wan2.2-TI2V-5B-Diffusers"
GGUF = MODELS / "Wan2.2-TI2V-5B-GGUF" / "Wan2.2-TI2V-5B-Q8_0.gguf"
DTYPE = torch.bfloat16
FPS = 24
PRESETS = {  # width, height, steps
    "fast": (832, 480, 20),
    "final": (1280, 704, 30),
}
NEGATIVE = ("blurry, low quality, distorted, deformed hands, extra fingers, bad anatomy, flicker, jitter, "
            "watermark, text, subtitles, static, frozen, overexposed, ugly, messy background")


def free():
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def encode(prompt, negative, base, device):
    """Stage 1. Returns (prompt_embeds, negative_embeds) on CPU."""
    from transformers import UMT5EncoderModel
    t = time.time()
    if device.type == "cuda":
        # about 6.5 GB on the GPU, the rest in RAM: keeps RAM use low on a 16 GB PC
        te = UMT5EncoderModel.from_pretrained(
            Path(base) / "text_encoder", torch_dtype=DTYPE, device_map="auto",
            max_memory={0: "6500MiB", "cpu": "9GiB"}, offload_folder=tempfile.mkdtemp(prefix="wan_te_"))
    else:
        te = UMT5EncoderModel.from_pretrained(Path(base) / "text_encoder", torch_dtype=DTYPE)
    pipe = WanPipeline.from_pretrained(base, text_encoder=te, transformer=None, vae=None, torch_dtype=DTYPE)
    with torch.no_grad():
        pe, ne = pipe.encode_prompt(prompt=prompt, negative_prompt=negative, do_classifier_free_guidance=True,
                                    device=device)
    pe, ne = pe.to("cpu"), ne.to("cpu")
    del pipe, te
    free()
    print(f"[1/2] prompt encoded in {time.time() - t:.0f}s")
    return pe, ne


def load_video_pipe(base, gguf, device, low_vram, i2v, transformer_dir=None):
    t = time.time()
    if transformer_dir:  # tests only
        transformer = WanTransformer3DModel.from_pretrained(transformer_dir, torch_dtype=DTYPE)
    else:
        transformer = WanTransformer3DModel.from_single_file(
            str(gguf), quantization_config=GGUFQuantizationConfig(compute_dtype=DTYPE),
            config=str(base), subfolder="transformer", torch_dtype=DTYPE)
    vae = AutoencoderKLWan.from_pretrained(base, subfolder="vae", torch_dtype=torch.float32)
    pipe = WanPipeline.from_pretrained(base, transformer=transformer, vae=vae, text_encoder=None, tokenizer=None,
                                       torch_dtype=DTYPE)
    if i2v:  # same parts, image -> video mode (Wan 2.2 TI2V)
        pipe = WanImageToVideoPipeline(tokenizer=None, text_encoder=None, vae=pipe.vae, scheduler=pipe.scheduler,
                                       transformer=pipe.transformer, expand_timesteps=True)
    pipe.vae.enable_tiling()
    if device.type == "cuda":
        if low_vram:  # video model streamed through the GPU in pieces; VAE stays on the GPU (fast decode)
            pipe.enable_group_offload(onload_device=device, offload_type="block_level", num_blocks_per_group=2,
                                      exclude_modules=["vae"])
        else:
            pipe.enable_model_cpu_offload()
    print(f"[2/2] video model loaded in {time.time() - t:.0f}s")
    return pipe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--image", help="first frame (image -> video)")
    ap.add_argument("--preset", choices=PRESETS, default="fast")
    ap.add_argument("--vertical", action="store_true", help="9:16 instead of 16:9")
    ap.add_argument("--seconds", type=float, default=5.0, help="clip length, up to 5")
    ap.add_argument("--steps", type=int)
    ap.add_argument("--guidance", type=float, default=5.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--negative", default=NEGATIVE)
    ap.add_argument("--full-vram", action="store_true",
                    help="whole video model on the GPU (only for GPUs with more than 8 GB)")
    ap.add_argument("--low-vram", action="store_true", help=argparse.SUPPRESS)  # old name, now the default
    ap.add_argument("--out", default="outputs")
    ap.add_argument("--base", default=str(BASE), help=argparse.SUPPRESS)
    ap.add_argument("--gguf", default=str(GGUF), help=argparse.SUPPRESS)
    ap.add_argument("--transformer-dir", help=argparse.SUPPRESS)
    ap.add_argument("--size", help=argparse.SUPPRESS)  # WxH, tests
    ap.add_argument("--cpu", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()

    w, h, steps = PRESETS[a.preset]
    if a.vertical:
        w, h = h, w
    if a.size:
        w, h = (int(x) for x in a.size.lower().split("x"))
    steps = a.steps or steps
    frames = max(5, min(121, int(round(a.seconds * FPS / 4)) * 4 + 1))  # Wan needs 4k+1 frames
    device = torch.device("cpu") if a.cpu else torch.device("cuda")
    if device.type == "cuda" and not torch.cuda.is_available():
        raise SystemExit("GPU not found - run check_env.py")
    if not a.transformer_dir:
        for p in (Path(a.base) / "model_index.json", Path(a.gguf)):
            if not p.exists():
                raise SystemExit(f"Missing: {p}\nRun: python download_all.py --check wan")
    if a.image and not Path(a.image).exists():
        raise SystemExit(f"Image not found: {a.image}")

    print(f"{'image' if a.image else 'text'} -> video, {w}x{h}, {frames} frames ({frames / FPS:.1f}s), {steps} steps")
    pe, ne = encode(a.prompt, a.negative, a.base, device)
    pipe = load_video_pipe(a.base, a.gguf, device, not a.full_vram, bool(a.image), a.transformer_dir)

    args = dict(prompt_embeds=pe.to(device), negative_prompt_embeds=ne.to(device), width=w, height=h,
                num_frames=frames, num_inference_steps=steps, guidance_scale=a.guidance,
                generator=torch.Generator("cpu").manual_seed(a.seed))
    if a.image:
        args["image"] = load_image(a.image).convert("RGB").resize((w, h))

    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()
    t = time.time()
    with torch.no_grad():
        video = pipe(**args).frames[0]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"wan_{time.strftime('%Y%m%d_%H%M%S')}_s{a.seed}.mp4"
    export_to_video(video, str(path), fps=FPS)
    vram = f", peak VRAM {torch.cuda.max_memory_allocated() / 2**30:.1f} GB" if device.type == "cuda" else ""
    print(f"{path}  ({time.time() - t:.0f}s{vram})")


if __name__ == "__main__":
    main()