"""Downloads every model and extra file the pipeline needs. Safe to run again:
finished files are skipped and broken downloads continue.

  & $py download_all.py            # the chosen set (about 47 GB)
  & $py download_all.py sdxl       # add one of the skipped models later
  & $py download_all.py --list     # names and sizes
  & $py download_all.py --check    # offline check: what is there, what is missing
"""
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

AI = Path(r"C:\ai")
MODELS = Path(os.environ.get("AI_MODELS", r"C:\ai\models"))  # set in SETUP.md step 2
WHEELS = AI / "wheels"
DOWNLOADS = MODELS.parent / "downloads"  # files downloaded in the browser go here (any names)

# Big files you can also download by hand (browser / download manager). Matched by exact size.
# (repo, path inside repo, size in bytes)
MANUAL = [
    ("Tongyi-MAI/Z-Image-Turbo", "text_encoder/model-00001-of-00003.safetensors", 3957900840),
    ("Tongyi-MAI/Z-Image-Turbo", "text_encoder/model-00002-of-00003.safetensors", 3987450520),
    ("Tongyi-MAI/Z-Image-Turbo", "text_encoder/model-00003-of-00003.safetensors", 99630640),
    ("Tongyi-MAI/Z-Image-Turbo", "vae/diffusion_pytorch_model.safetensors", 167666902),
    ("jayn7/Z-Image-Turbo-GGUF", "z_image_turbo-Q4_K_M.gguf", 4981532736),
    ("Wan-AI/Wan2.2-TI2V-5B-Diffusers", "text_encoder/model-00001-of-00003.safetensors", 4935812536),
    ("Wan-AI/Wan2.2-TI2V-5B-Diffusers", "text_encoder/model-00002-of-00003.safetensors", 4983103192),
    ("Wan-AI/Wan2.2-TI2V-5B-Diffusers", "text_encoder/model-00003-of-00003.safetensors", 1442935480),
    ("Wan-AI/Wan2.2-TI2V-5B-Diffusers", "vae/diffusion_pytorch_model.safetensors", 2818777808),
    ("QuantStack/Wan2.2-TI2V-5B-GGUF", "Wan2.2-TI2V-5B-Q8_0.gguf", 5400179040),
    ("stabilityai/stable-audio-open-1.0", "transformer/diffusion_pytorch_model.safetensors", 4227806200),
    ("stabilityai/stable-audio-open-1.0", "vae/diffusion_pytorch_model.safetensors", 624490240),
    ("stabilityai/stable-audio-open-1.0", "text_encoder/model.safetensors", 438525864),
    ("openai/whisper-large-v3-turbo", "model.safetensors", 1617824864),
    ("Edge0/Audio8-TTS-Realistic-Air", "model.safetensors", 1202342528),
    ("Edge0/Audio8-TTS-Realistic-Air", "codec.pth", 1349857559),
    ("unsloth/Qwen3.5-4B-GGUF", "Qwen3.5-4B-Q4_K_M.gguf", 2740937888),
]


def local_dir(repo):
    """Every model is a plain folder: C:\\ai\\models\\<repo name>."""
    return MODELS / repo.split("/")[1]

CARAMEL_SHA = "f44268ee688ffb1d857c65905e0e35a5e5dd30f8"
NEUTTS_REV = "0d00c58515ae2063ef41a9781a64005a0bab6ed0"  # the commit neutts 2.1.0 loads
DIFFUSERS_PARTS = ["model_index.json", "scheduler/*", "text_encoder/*", "tokenizer/*",
                   "transformer/config.json", "vae/*"]

# name: (size GB, what, [hub downloads]) ; each hub download = dict(repo=, allow=, ignore=, revision=, local_dir=, gated=)
ITEMS = {
    "sdxl": (6.9, "SDXL image", [dict(repo="stabilityai/stable-diffusion-xl-base-1.0", allow=[
        "model_index.json", "scheduler/*", "tokenizer/*", "tokenizer_2/*",
        "text_encoder/config.json", "text_encoder/model.fp16.safetensors",
        "text_encoder_2/config.json", "text_encoder_2/model.fp16.safetensors",
        "unet/config.json", "unet/diffusion_pytorch_model.fp16.safetensors",
        "vae/config.json", "vae/diffusion_pytorch_model.fp16.safetensors"])]),
    "zimage": (13.2, "Z-Image Turbo image (GGUF Q4_K_M)", [
        dict(repo="Tongyi-MAI/Z-Image-Turbo", allow=DIFFUSERS_PARTS),
        dict(repo="jayn7/Z-Image-Turbo-GGUF", allow=["z_image_turbo-Q4_K_M.gguf"])]),
    "wan": (19.6, "Wan 2.2 TI2V 5B video (GGUF Q8_0)", [
        dict(repo="Wan-AI/Wan2.2-TI2V-5B-Diffusers", allow=DIFFUSERS_PARTS),
        dict(repo="QuantStack/Wan2.2-TI2V-5B-GGUF", allow=["Wan2.2-TI2V-5B-Q8_0.gguf"])]),
    "cogvideox": (13.8, "CogVideoX 2B video (its text encoder is shared with LTX)", [
        dict(repo="zai-org/CogVideoX-2b", allow=["model_index.json", "scheduler/*", "text_encoder/*",
                                                  "tokenizer/*", "transformer/*", "vae/*"])]),
    "ltx": (6.3, "LTX-Video 2B 0.9.5 video", [
        dict(repo="Lightricks/LTX-Video-0.9.5", allow=["model_index.json", "scheduler/*", "tokenizer/*",
                                                        "transformer/*", "vae/*", "text_encoder/config.json"])]),
    "stableaudio": (5.3, "Stable Audio Open 1.0 music + sound effects (login + accept license)", [
        dict(repo="stabilityai/stable-audio-open-1.0", gated=True, allow=[
            "model_index.json", "scheduler/*", "text_encoder/*", "tokenizer/*",
            "transformer/*", "vae/*", "projection_model/*"])]),
    "whisper": (1.6, "Whisper large-v3 turbo subtitles", [
        dict(repo="openai/whisper-large-v3-turbo", allow=["*.json", "*.txt", "model.safetensors"])]),
    "audio8": (2.6, "Audio8 TTS (voice cloning)", [dict(repo="Edge0/Audio8-TTS-Realistic-Air",
                                                      ignore=["llama-cpp/*", "assets/*", "*.jpeg"])]),
    "libra": (0.9, "Libra TTS (Urdu, Hindi, Punjabi...)", [
        dict(repo="Ekam/Libra-TTS", allow=["config.json", "tokenizer.json", "frontend/*",
                                           "model.safetensors", "codec.safetensors"])]),
    "neutts": (0.13, "NeuTTS Mini (login + accept license)", [
        dict(repo="neuphonic/neutts-mini-1", gated=True, revision=NEUTTS_REV, cache=True,
             ignore=["*.mlmodelc/*", "japanese/*", "*.md"])]),
    "tinyvoca": (0.3, "tiny-voca Indic TTS (code + model)", [
        dict(repo="RL10x/tiny-voca-indic-30m", ignore=["cpp/*", "web/*", "samples/*", "scripts/*", "*.gguf"])]),
    "caramel": (2.4, "caramel-2 TTS (code + model)", [
        dict(repo="naklecha/caramel-2", local_dir=MODELS / "caramel-2" / "weights", allow=[
            "config.json", "tokenizer.json", "model.safetensors", "vocoder.safetensors", "voices.safetensors"])]),
    "qwen": (2.7, "Qwen3.5 4B Q4_K_M script writer (runs in llama.cpp)", [
        dict(repo="unsloth/Qwen3.5-4B-GGUF", allow=["Qwen3.5-4B-Q4_K_M.gguf"])]),
    "mlxgpu": (1.5, "MLX GPU files for caramel-2 (saved, installed later only if you want)", []),
}


# The chosen set. The others stay available by name.
DEFAULT = ["zimage", "wan", "stableaudio", "qwen", "audio8", "whisper", "libra", "tinyvoca", "neutts"]


def hub_download(d, check_only):
    from huggingface_hub import snapshot_download
    from huggingface_hub.errors import GatedRepoError, LocalEntryNotFoundError, RepositoryNotFoundError
    kw = dict(repo_id=d["repo"], allow_patterns=d.get("allow"), ignore_patterns=d.get("ignore"),
              revision=d.get("revision"))
    if not d.get("cache"):
        kw["local_dir"] = str(d.get("local_dir") or local_dir(d["repo"]))
    if check_only and not d.get("cache"):
        folder = Path(kw["local_dir"])
        bad = [f"{p} ({n / 2**30:.1f} GB)" for r, p, n in MANUAL
               if r == d["repo"] and not ((folder / p).is_file() and (folder / p).stat().st_size == n)]
        if bad:
            return "MISSING " + ", ".join(bad)
    try:
        path = Path(snapshot_download(local_files_only=check_only, **kw))
    except (LocalEntryNotFoundError, FileNotFoundError):
        return "MISSING"
    except (GatedRepoError, RepositoryNotFoundError):
        return (f"LOCKED - open https://huggingface.co/{d['repo']} , accept the license, "
                f"then run: & $hf auth login")
    weights = [p for p in path.rglob("*") if p.suffix in (".safetensors", ".gguf", ".pt", ".pth")]
    if not weights:
        return "MISSING (no weight files)"
    return f"OK  {sum(p.stat().st_size for p in weights) / 2**30:.1f} GB"


def caramel_code(check_only):
    dest = MODELS / "caramel-2"
    if (dest / "caramel.py").exists():
        return "OK  code"
    if check_only:
        return "MISSING code"
    MODELS.mkdir(parents=True, exist_ok=True)
    zpath = AI / "caramel-2.zip"
    urllib.request.urlretrieve(f"https://codeload.github.com/naklecha/caramel-2/zip/{CARAMEL_SHA}", zpath)
    with zipfile.ZipFile(zpath) as z:
        z.extractall(MODELS)
    src = MODELS / f"caramel-2-{CARAMEL_SHA}"
    dest.mkdir(parents=True, exist_ok=True)
    for p in src.iterdir():
        shutil.move(str(p), str(dest / p.name))
    src.rmdir()
    zpath.unlink()
    return "OK  code"


def mlx_gpu(check_only):
    folder = WHEELS / "mlx-cuda"
    have = list(folder.glob("mlx_cuda_13-*.whl")) if folder.exists() else []
    if have and len(list(folder.glob("*.whl"))) >= 9:
        return "OK  wheels saved"
    if check_only:
        return "MISSING"
    r = subprocess.run([sys.executable, "-m", "pip", "download", "mlx-cuda-13==0.32.5",
                        "--only-binary=:all:", "-d", str(folder)])
    return "OK  wheels saved" if r.returncode == 0 else "FAILED"


def import_downloads():
    """Moves big files downloaded by hand from C:\\ai\\downloads into their model folders."""
    if not DOWNLOADS.exists():
        return
    for f in DOWNLOADS.iterdir():
        if f.is_file() and "%2B" in f.name and f.suffix == ".whl":
            f.rename(f.with_name(f.name.replace("%2B", "+")))
    by_size = {n: (r, p) for r, p, n in MANUAL}
    for f in sorted(DOWNLOADS.iterdir()):
        if not f.is_file() or f.suffix == ".whl":
            continue
        hit = by_size.get(f.stat().st_size)
        if not hit or Path(hit[1]).suffix != f.suffix:
            continue
        dest = local_dir(hit[0]) / hit[1]
        if dest.exists() and dest.stat().st_size == f.stat().st_size:
            print(f"already in place, you can delete: {f.name}")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(dest))
        print(f"moved {f.name} -> {dest}")


def write_links(path):
    lines = [f"# Big model files (about 42 GB). Save them all into {DOWNLOADS} (names do not matter).",
             "# Stable Audio links need you to be logged in to huggingface.co and to have accepted its license.", ""]
    for r, p, n in MANUAL:
        lines.append(f"https://huggingface.co/{r}/resolve/main/{p}?download=true")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def run(name, check_only):
    size, what, hub = ITEMS[name]
    results = []
    if name == "caramel":
        results.append(caramel_code(check_only))
    if name == "mlxgpu":
        results.append(mlx_gpu(check_only))
    for d in hub:
        if not check_only:
            print(f"--- {name}: {d['repo']}", flush=True)
        try:
            results.append(hub_download(d, check_only))
        except Exception as e:  # network drop etc.: report and go on to the next model
            results.append(f"FAILED ({type(e).__name__}: {str(e)[:150]}) - run again to resume")
    bad = [r for r in results if not r.startswith("OK")]
    status = bad[0] if bad else "OK"
    print(f"{'OK  ' if not bad else 'NO  '}{name:12s} {size:5.1f} GB  {what}  ->  {status}", flush=True)
    return not bad


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check_only = "--check" in sys.argv
    if "--links" in sys.argv:
        write_links("download_links.txt")
        print("written download_links.txt")
        return
    if "--list" in sys.argv:
        for n, (s, w, _) in ITEMS.items():
            print(f"{'[x]' if n in DEFAULT else '[ ]'} {n:12s} {s:5.1f} GB  {w}")
        print(f"[x] = downloaded by default: {sum(ITEMS[n][0] for n in DEFAULT):.1f} GB")
        return
    unknown = [a for a in args if a not in ITEMS]
    if unknown:
        raise SystemExit(f"unknown: {unknown}. Choose from: {', '.join(ITEMS)}")
    home = os.environ.get("HF_HOME")
    if not home:
        raise SystemExit("HF_HOME is not set. Do SETUP.md step 2, then open a NEW PowerShell window.")
    names = args or DEFAULT
    if not check_only:
        import_downloads()
        need = sum(ITEMS[n][0] for n in names)
        MODELS.mkdir(parents=True, exist_ok=True)
        free = shutil.disk_usage(MODELS).free / 2**30
        print(f"Models folder: {MODELS}  free {free:.0f} GB, this run needs up to {need:.0f} GB")
        if free < need + 5:
            print("WARNING: maybe not enough free space (files already downloaded don't count). Continuing.")
    else:
        os.environ["HF_HUB_OFFLINE"] = "1"
    ok = [run(n, check_only) for n in names]
    print()
    if all(ok):
        print("ALL DOWNLOADED" if not check_only else "ALL PRESENT")
    else:
        print(f"{ok.count(False)} not done - fix the line(s) marked NO, then run the same command again")


if __name__ == "__main__":
    main()
