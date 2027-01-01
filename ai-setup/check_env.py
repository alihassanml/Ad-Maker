"""Checks the AI environment. Run:  C:\\ai\\env\\Scripts\\python.exe check_env.py
Downloads nothing. Prints PASS / FAIL for each part."""
import os
import shutil
import sys
import warnings

warnings.filterwarnings("ignore")
results = []


def check(name, fn):
    try:
        info = fn()
        results.append(True)
        print(f"PASS  {name}" + (f"  ->  {info}" if info else ""))
    except Exception as e:
        results.append(False)
        print(f"FAIL  {name}  ->  {type(e).__name__}: {e}")


def python_version():
    v = sys.version_info
    if (v.major, v.minor) != (3, 11):
        raise RuntimeError(f"Python {v.major}.{v.minor}; this setup needs 3.11")
    return sys.executable


def gpu():
    import torch
    if torch.__version__.split("+")[0] != "2.15.0":
        raise RuntimeError(f"torch {torch.__version__}; need 2.15.0 (2.16 breaks Audio8)")
    if not torch.cuda.is_available():
        raise RuntimeError(f"torch {torch.__version__} cannot see the GPU (CPU-only build?)")
    cap = torch.cuda.get_device_capability(0)
    arch = f"sm_{cap[0]}{cap[1]}"
    if arch not in torch.cuda.get_arch_list():
        raise RuntimeError(f"{arch} not in {torch.cuda.get_arch_list()}")
    free, total = torch.cuda.mem_get_info()
    a = torch.randn(2048, 2048, device="cuda", dtype=torch.bfloat16)
    s = float((a @ a).float().abs().mean())
    if s != s:
        raise RuntimeError("GPU math returned NaN")
    return (f"torch {torch.__version__}, CUDA {torch.version.cuda}, {torch.cuda.get_device_name(0)} "
            f"{arch}, VRAM {total / 2**30:.1f} GB")


def jit_script():
    import torch

    @torch.jit.script
    def snake(x):
        return x + torch.sin(x) ** 2
    import torch as t
    snake(t.ones(2))
    return "torch.jit.script works (Audio8 needs it)"


def torchaudio_ok():
    import torch
    from torchaudio.functional import resample
    y = resample(torch.zeros(1, 48000), 48000, 24000)
    return f"resample ok {tuple(y.shape)}"


def diffusers_ok():
    import diffusers
    from diffusers import (CogVideoXPipeline, GGUFQuantizationConfig, LTXPipeline,  # noqa: F401
                           StableAudioPipeline, StableDiffusionXLPipeline, WanPipeline,
                           ZImagePipeline)
    import transformers
    return f"diffusers {diffusers.__version__}, transformers {transformers.__version__}"


def gguf_ok():
    import gguf  # noqa: F401
    from diffusers.quantizers.gguf.utils import GGUFParameter  # noqa: F401
    return "GGUF loading available"


def video_io():
    import av
    import imageio_ffmpeg
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    return f"PyAV {av.__version__}, ffmpeg {os.path.basename(exe)}"


def tts_packages():
    import libra_tts  # noqa: F401
    from neutts import NeuTTSMini  # noqa: F401
    import soundfile  # noqa: F401
    return "libra_tts, neutts, soundfile"


def espeak():
    import espeakng_loader
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    EspeakWrapper.set_library(espeakng_loader.get_library_path())
    EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
    from phonemizer import phonemize
    return "hi: " + phonemize("नमस्ते", language="hi", backend="espeak").strip()


def extras():
    import mlx.core as mx
    import torchsde  # noqa: F401  (Stable Audio)
    import fastapi  # noqa: F401
    import uvicorn  # noqa: F401
    import pyloudnorm  # noqa: F401
    return f"mlx {mx.__version__} ({mx.default_device()}), torchsde, fastapi, uvicorn"


def tools():
    import imageio_ffmpeg
    imageio_ffmpeg.get_ffmpeg_exe()  # FFmpeg comes with the Python packages
    llama = [p for p in (r"D:\ai\llama\llama-server.exe", r"C:\ai\llama\llama-server.exe") if os.path.exists(p)]
    return "ffmpeg ok, " + (f"llama.cpp {llama[0]}" if llama else "llama.cpp not unzipped yet (see download_links.txt)")


def hf_home():
    for var in ("AI_MODELS", "HF_HOME"):
        if not os.environ.get(var):
            raise RuntimeError(f"{var} is not set (SETUP.md step 2, then open a new window)")
    home = os.environ["AI_MODELS"]
    os.makedirs(home, exist_ok=True)
    free = shutil.disk_usage(home).free / 2**30
    msg = f"{home}  ({free:.0f} GB free)"
    if free < 60:
        msg += "  WARNING: the chosen models need about 47 GB"
    return msg


def ram():
    import psutil
    gb = psutil.virtual_memory().total / 2**30
    msg = f"{gb:.0f} GB system RAM"
    if gb < 30:
        msg += "  (Wan/Z-Image will need the low-RAM mode)"
    return msg


check("Python 3.11", python_version)
check("GPU + CUDA (RTX 5060)", gpu)
check("torch.jit.script", jit_script)
check("torchaudio", torchaudio_ok)
check("diffusers pipelines", diffusers_ok)
check("GGUF support", gguf_ok)
check("video writing", video_io)
check("TTS packages", tts_packages)
check("eSpeak NG (Indic TTS)", espeak)
check("MLX + audio + web packages", extras)
check("Tools", tools)
check("Model folders (AI_MODELS)", hf_home)
check("System RAM", ram)
print()
print("ALL GOOD" if all(results) else f"{results.count(False)} problem(s) - send me this output")
