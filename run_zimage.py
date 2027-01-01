"""Z-Image Turbo: text -> image, made for 8 GB VRAM + 16 GB RAM.

Stage 1: the text encoder (8 GB) turns all prompts into numbers, streamed through the GPU
         layer by layer, then it is removed from memory.
Stage 2: the image model (GGUF Q4, 5 GB) + VAE make the images.

Examples (venv active, from the ai-setup folder):
  python run_zimage.py "a cup of chai on a wooden table, morning light, photo"
  python run_zimage.py "a red sports shoe on white sand, studio photo" --width 1280 --height 720 --count 2
  python run_zimage.py --file prompts.txt          (one prompt per line)
"""
import argparse
import gc
import os
import time
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # only use the downloaded files

import torch  # noqa: E402
from diffusers import GGUFQuantizationConfig, ZImagePipeline, ZImageTransformer2DModel  # noqa: E402
from diffusers.hooks import apply_group_offloading  # noqa: E402

MODELS = Path(os.environ.get("AI_MODELS") or Path(__file__).resolve().parent / "models")  # models\ next to this script
BASE = MODELS / "Z-Image-Turbo"
GGUF = MODELS / "Z-Image-Turbo-GGUF" / "z_image_turbo-Q4_K_M.gguf"
GPU = torch.device("cuda")
DTYPE = torch.bfloat16


def free():
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def encode(prompts, base, device):
    """Stage 1: prompts -> embeddings. Returns a list of CPU tensors."""
    t = time.time()
    pipe = ZImagePipeline.from_pretrained(base, transformer=None, vae=None, torch_dtype=DTYPE)
    if device.type == "cuda":  # stream the 8 GB encoder through the GPU, never all of it at once
        apply_group_offloading(pipe.text_encoder, onload_device=device, offload_type="leaf_level")
    with torch.no_grad():
        embeds, _ = pipe.encode_prompt(prompt=list(prompts), device=device, do_classifier_free_guidance=False)
    embeds = [e.detach().to("cpu") for e in embeds]
    del pipe
    free()
    print(f"[1/2] encoded {len(prompts)} prompt(s) in {time.time() - t:.0f}s")
    return embeds


def load_image_pipe(base, gguf, device, transformer_dir=None):
    """Stage 2: GGUF image model + VAE, without the text encoder."""
    t = time.time()
    if transformer_dir:  # used only for tests
        transformer = ZImageTransformer2DModel.from_pretrained(transformer_dir, torch_dtype=DTYPE)
    else:
        transformer = ZImageTransformer2DModel.from_single_file(
            str(gguf), quantization_config=GGUFQuantizationConfig(compute_dtype=DTYPE),
            config=str(base), subfolder="transformer", torch_dtype=DTYPE)
    pipe = ZImagePipeline.from_pretrained(base, transformer=transformer, text_encoder=None, tokenizer=None,
                                          torch_dtype=DTYPE)
    if device.type == "cuda":
        pipe.enable_model_cpu_offload()  # only the part in use sits on the GPU
    print(f"[2/2] image model loaded in {time.time() - t:.0f}s")
    return pipe


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("--file", help="text file, one prompt per line")
    ap.add_argument("--width", type=int, default=1024)
    ap.add_argument("--height", type=int, default=1024)
    ap.add_argument("--steps", type=int, default=9, help="Turbo is made for 9 steps")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--count", type=int, default=1, help="images per prompt")
    ap.add_argument("--out", default="outputs")
    ap.add_argument("--base", default=str(BASE), help=argparse.SUPPRESS)
    ap.add_argument("--gguf", default=str(GGUF), help=argparse.SUPPRESS)
    ap.add_argument("--transformer-dir", help=argparse.SUPPRESS)
    ap.add_argument("--cpu", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()

    prompts = []
    if a.file:
        prompts = [l.strip() for l in Path(a.file).read_text(encoding="utf-8").splitlines() if l.strip()]
    elif a.prompt:
        prompts = [a.prompt]
    if not prompts:
        raise SystemExit('Give a prompt in quotes, or --file prompts.txt')
    if a.width % 16 or a.height % 16:
        raise SystemExit("width and height must be multiples of 16 (e.g. 1024x1024, 1280x720, 720x1280)")
    device = torch.device("cpu") if a.cpu else GPU
    if device.type == "cuda" and not torch.cuda.is_available():
        raise SystemExit("GPU not found - run check_env.py")
    if not a.transformer_dir:
        for p in (Path(a.base) / "model_index.json", Path(a.gguf)):
            if not p.exists():
                raise SystemExit(f"Missing: {p}\nRun: python download_all.py --check zimage")

    embeds = encode(prompts, a.base, device)
    pipe = load_image_pipe(a.base, a.gguf, device, a.transformer_dir)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for i, (prompt, emb) in enumerate(zip(prompts, embeds), 1):
        for k in range(a.count):
            seed = a.seed + k
            t = time.time()
            if device.type == "cuda":
                torch.cuda.reset_peak_memory_stats()
            with torch.no_grad():
                image = pipe(prompt_embeds=[emb.to(device)], width=a.width, height=a.height,
                             num_inference_steps=a.steps, guidance_scale=0.0,
                             generator=torch.Generator("cpu").manual_seed(seed)).images[0]
            path = out / f"zimage_{time.strftime('%Y%m%d_%H%M%S')}_p{i}_s{seed}.png"
            image.save(path)
            vram = f", peak VRAM {torch.cuda.max_memory_allocated() / 2**30:.1f} GB" if device.type == "cuda" else ""
            print(f"{path}  ({time.time() - t:.0f}s{vram})  <- {prompt[:60]}")


if __name__ == "__main__":
    main()