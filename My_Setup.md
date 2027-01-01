# My AI Setup (reference)

## PC
Windows 11 · RTX 5060 8 GB · 16 GB RAM · C: drive only · Python 3.11.9 · NVIDIA driver 610.88
No CUDA Toolkit needed (PyTorch has its own CUDA).

## Project folder
The folder where you cloned this repo.
```
.venv\      Python environment (everything installed here)
ai-setup\   setup files: check_env.py, download_all.py, requirements-lock.txt, constraints.txt
models\     all models (one folder each)
hf\         Hugging Face login token + NeuTTS
llama\      llama.cpp b13837 (Vulkan)
outputs\    generated images/videos
run_zimage.py, run_wan.py
```
`downloads\` and `torch\` (PyTorch wheel files) can be deleted.

## Every new PowerShell window
```powershell
cd "path\to\project"
.\.venv\Scripts\Activate.ps1
$env:AI_MODELS = "$PWD\models"
$env:HF_HOME   = "$PWD\hf"
```

## Models (in `models\`)
| Folder | Job | Size |
|---|---|---|
| Z-Image-Turbo + Z-Image-Turbo-GGUF | text -> image | 13.2 GB |
| Wan2.2-TI2V-5B-Diffusers + Wan2.2-TI2V-5B-GGUF | text/image -> video | 19.6 GB |
| stable-audio-open-1.0 | music, sound effects | 5.3 GB |
| Qwen3.5-4B-GGUF | script writer (llama.cpp) | 2.7 GB |
| Audio8-TTS-Realistic-Air | voice, 23 languages, cloning | 2.6 GB |
| whisper-large-v3-turbo | subtitles | 1.6 GB |
| Libra-TTS | voice: Urdu, Hindi, Punjabi | 0.9 GB |
| tiny-voca-indic-30m | voice: Indian languages | 0.3 GB |
| NeuTTS Mini (in `hf\`) | voice, cloning | 0.1 GB |

Skipped (add later: `python ai-setup\download_all.py sdxl`): sdxl, cogvideox, ltx, caramel, mlxgpu.

## Commands
```powershell
python run_zimage.py "prompt" --width 1280 --height 720 --count 2     # image (~27 s, 5.2 GB VRAM)
python run_wan.py "prompt"                                            # video, 5 s
python run_wan.py "prompt" --image outputs\pic.png --vertical         # image -> video, 9:16
.\llama\llama-server.exe -m ".\models\Qwen3.5-4B-GGUF\Qwen3.5-4B-Q4_K_M.gguf" -ngl 99 -c 8192 --port 8080 --jinja   # Qwen, ~107 tok/s, http://127.0.0.1:8080
python ai-setup\check_env.py                # check setup -> ALL GOOD
python ai-setup\download_all.py --check     # check models -> ALL PRESENT
```

## Versions (do NOT upgrade)
torch 2.15.0+cu132 · torchvision 0.29.2 · torchaudio 2.11.1 · diffusers 0.39.0 · transformers 4.57.6 · huggingface_hub 0.36.2
- torch 2.16 breaks Audio8. If pip wants to change torch: STOP.
- neutts 2.1.0 and libra-tts were installed with `--no-deps`.
- Reinstall: `pip install -r requirements-lock.txt -c constraints.txt` (in `ai-setup`).

## Problems
| Problem | Fix |
|---|---|
| Script closes with no error | Out of RAM: set page file (16384-65536 MB), close Chrome, run again |
| `KeyboardInterrupt` | Ctrl+C was pressed; run again |
| `AI_MODELS is not set` | Run the "new window" lines above |
| Wan "out of memory" | add `--low-vram` or `--seconds 3` |

## Status (31 Dec 2026)
Tested OK: setup, all models present, Z-Image, Qwen. Not tested yet: Wan, voices, music, Whisper.