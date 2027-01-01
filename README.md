# Ad Maker

Make short video ads and pictures with AI, fully on your own PC. Write one message about your product and get a vertical video with pictures, voice, music and captions. No cloud and no paid API.

## What it does

- **Video ads** of about 15, 20 or 30 seconds (1080 x 1920)
- **Single pictures** from a text description
- **Chat editing:** ask for a change, and only that part is made again
- **Shot editor, undo and gallery**
- **20 languages**, including English, Urdu, Hindi and Arabic
- Uses your **real product photo** or your **website** for the facts

## How it works

Your message goes to a job queue. One worker runs one AI model at a time, so it fits on an 8 GB GPU.

`brand -> ideas -> script -> pictures -> voice -> music -> captions -> video`

| Job | Model |
|---|---|
| Writing | Qwen 3.5 9B or 4B (llama.cpp) |
| Pictures | Z-Image Turbo |
| AI video (optional) | Wan 2.2 5B |
| Music and sounds | Stable Audio Open |
| Voice | Libra TTS, Audio8, NeuTTS Mini, TinyVoca |
| Caption timing | Whisper large v3 turbo |
| Editing | FFmpeg |

## You need

- Windows 11
- NVIDIA GPU with 8 GB memory (tested on RTX 5060)
- 16 GB RAM, with a page file of 16 to 64 GB
- About 120 GB free disk space
- Python 3.11
- Node.js 22.13 or newer

## Install

Run these in PowerShell, inside the project folder.

**1. Python packages**

```powershell
winget install -e --id Microsoft.VCRedist.2015+.x64
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install torch==2.15.0 torchvision==0.29.2 torchaudio==2.11.1 --index-url https://download.pytorch.org/whl/cu132
pip install -r ai-setup\requirements-lock.txt -c ai-setup\constraints.txt
pip install --no-deps neutts==2.1.0 "libra-tts @ https://github.com/ekambrar100/Libra-TTS/archive/b5db690a9158d5e83e5f61b359682842f382c0d5.zip"
```

**2. llama.cpp**

Download the file ending in `bin-win-vulkan-x64.zip` from [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases) and unzip it into a folder named `llama`.

**3. Models (about 50 GB)**

Two models need a free [Hugging Face](https://huggingface.co) account. Open each page and accept the license:

- [neuphonic/neutts-mini-1](https://huggingface.co/neuphonic/neutts-mini-1)
- [stabilityai/stable-audio-open-1.0](https://huggingface.co/stabilityai/stable-audio-open-1.0)

Then run:

```powershell
$env:AI_MODELS = "$PWD\models"
$env:HF_HOME   = "$PWD\hf"
hf auth login
python ai-setup\download_all.py
```

**4. The main writer model**

The download script does not get Qwen 3.5 9B. Download `Qwen3.5-9B-IQ4_XS.gguf` from Hugging Face and put it here:

```
models\Qwen3.5-9B-GGUF\Qwen3.5-9B-IQ4_XS.gguf
```

If you skip this, choose **Qwen 3.5 4B** in the app.

## Run

Double-click `start.bat`. The app opens at http://127.0.0.1:3000. Keep the window open while you use it.

## Project folders

| Folder | Content |
|---|---|
| `web/` | Website (Next.js, React, Tailwind) |
| `worker/` | Job queue, AI steps and video editing (Python) |
| `worker/runners/` | One script for each AI model |
| `ai-setup/` | Setup and model download scripts |
| `models/`, `llama/`, `hf/` | Downloaded files, not in Git |
| `ads/`, `data/` | Your ads and jobs, not in Git |

## Tests

The tests use small fake models, so no GPU is needed.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s worker/tests -t worker/tests
```

## Safety

The app is made for one person on one PC. It has no login, so do not put it on the internet.

## License

The code is under the [MIT License](LICENSE).

## Model licenses

Each model has its own license. Check it before commercial use.

| Model | License |
|---|---|
| Wan 2.2, Z-Image, Audio8, Libra, Qwen 3.5 | Apache 2.0 |
| TinyVoca | CC BY 4.0 (give credit) |
| Whisper | MIT |
| NeuTTS Mini | NeuTTS Open License 1.1 |
| Stable Audio Open | Stability AI Community License |
