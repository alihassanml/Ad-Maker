# Full setup: Windows 11 + RTX 5060 (8 GB) + 16 GB RAM + Python 3.11

Do the steps in order. Use **PowerShell**. Copy one block at a time.
After this setup, nothing else needs to be downloaded.

| What | Download |
|---|---|
| Microsoft runtime + llama.cpp | small |
| Python packages (PyTorch + 75 others) | about 3.5 GB |
| Models (the chosen 9) | about 46 GB |
| **Total** | **about 50 GB** |

Disk: about **120 GB free** (models + page file + space for videos).
If the internet drops at any step, run the same command again: it continues.

---

## Step 0. Page file (needed with 16 GB RAM)

1. Press **Win + R**, type `sysdm.cpl`, press Enter
2. **Advanced** -> Performance **Settings** -> **Advanced** -> Virtual memory **Change**
3. Untick **Automatically manage**
4. Pick your SSD -> **Custom size**: Initial `16384`, Maximum `65536` -> **Set** -> OK
5. **Restart the PC**

## Step 1. Check Python

```powershell
py -3.11 --version
```
It must say `Python 3.11.x`.

## Step 2. Folders (change D: to your biggest drive)

```powershell
setx AI_MODELS "D:\ai\models"
setx HF_HOME "D:\ai\hf"
setx HF_HUB_DISABLE_SYMLINKS_WARNING 1
```
**Close PowerShell and open a new one.**

## Step 3. Tools

Needed (about 25 MB):
```powershell
winget install -e --id Microsoft.VCRedist.2015+.x64
```
FFmpeg already comes with the Python packages. Git is optional.

**llama.cpp** (runs Qwen, the script writer): see the end of `download_links.txt`.
Unzip it to `D:\ai\llama`. Test later with:
```powershell
D:\ai\llama\llama-server.exe -m D:\ai\models\Qwen3.5-4B-GGUF\Qwen3.5-4B-Q4_K_M.gguf -ngl 99 -c 8192 --port 8080
```
**Close PowerShell and open a new one.**

## Step 4. Create the one Python environment

```powershell
py -3.11 -m venv C:\ai\env
$py = "C:\ai\env\Scripts\python.exe"
$hf = "C:\ai\env\Scripts\hf.exe"
& $py -m pip install --upgrade pip
```
In every NEW PowerShell window, set `$py` and `$hf` again (the two middle lines).

## Step 5. PyTorch with GPU (about 3 GB)

**Way A (pip downloads it):**
```powershell
& $py -m pip install torch==2.15.0 torchvision==0.29.2 torchaudio==2.11.1 --index-url https://download.pytorch.org/whl/cu132
```
**Way B (you downloaded the 3 PyTorch files from `download_links.txt` into `D:\ai\downloads`):**
```powershell
cd D:\ai\downloads
Get-ChildItem *.whl | Rename-Item -NewName { $_.Name -replace '%2B','+' }
& $py -m pip install torch-2.15.0+cu132-cp311-cp311-win_amd64.whl torchvision-0.29.2+cu132-py3-none-win_amd64.whl torchaudio-2.11.1+cu132-py3-none-win_amd64.whl
```
(pip still fetches a few small helper packages, about 20 MB.)

## Step 6. All other packages

Unzip this zip to `C:\ai\ai-setup` first.
```powershell
cd C:\ai\ai-setup
& $py -m pip install -r requirements-lock.txt -c constraints.txt
& $py -m pip install --no-deps neutts==2.1.0 "libra-tts @ https://github.com/ekambrar100/Libra-TTS/archive/b5db690a9158d5e83e5f61b359682842f382c0d5.zip"
```
If pip ever says it wants to change torch: STOP and send me the message.

## Step 7. Check the setup

```powershell
& $py check_env.py
```
It must end with **ALL GOOD**. If not, send me the full output.

## Step 8. Hugging Face login (for 2 locked models)

1. Make a free account at https://huggingface.co
2. Open each page and click **Agree / Access repository**:
   - https://huggingface.co/neuphonic/neutts-mini-1
   - https://huggingface.co/stabilityai/stable-audio-open-1.0
3. Make a token: https://huggingface.co/settings/tokens -> **Create new token** -> type **Read**
4. Log in (paste the token when it asks; never send the token to anyone):
```powershell
& $hf auth login
```

## Step 9. Download all models (about 46 GB)

**Optional - download the big files yourself first** (browser or download manager, about 42 GB):
open `download_links.txt`, download every link into `D:\ai\downloads`. File names don't matter.
The script below finds each file by its exact size, moves it to the right model folder,
checks it is not broken, and downloads only what is still missing.

```powershell
cd C:\ai\ai-setup
& $py download_all.py --list
& $py download_all.py
```
It downloads one item after another and prints `OK` or `NO` for each.
If something says `NO`, fix it (the line says how) and run `& $py download_all.py` again.
Finished files are skipped, so running it again is always safe.

Want to go in parts? Name the items, for example:
```powershell
& $py download_all.py libra whisper
```
Skipped models (sdxl, cogvideox, ltx, caramel, mlxgpu) can be added any time by name,
for example `& $py download_all.py sdxl`.

## Step 10. Final check (works offline)

```powershell
& $py download_all.py --check
& $py check_env.py
```
Both must say **ALL PRESENT** / **ALL GOOD**. Then the setup is complete and we start coding.

---

## What gets downloaded (the chosen 9)

| Name | Size | Job |
|---|---|---|
| wan | 19.6 GB | text/image -> video |
| zimage | 13.2 GB | text -> image (and first frames for videos) |
| stableaudio | 5.3 GB | music + sound effects |
| qwen | 2.7 GB | writes scripts and prompts (runs in llama.cpp) |
| audio8 | 2.6 GB | voice, 23 languages, voice cloning |
| whisper | 1.6 GB | speech -> subtitles |
| libra | 0.9 GB | voice: Urdu, Hindi, Punjabi + 13 more |
| tinyvoca | 0.3 GB | voice: 14 Indian languages |
| neutts | 0.1 GB | voice, 9 languages, cloning (CPU) |

Skipped (add later by name if needed): sdxl 6.9 GB, cogvideox 13.8 GB, ltx 6.3 GB, caramel 2.4 GB, mlxgpu 1.5 GB.

Models live in `AI_MODELS` (step 2) as plain folders, except NeuTTS (`HF_HOME`).

## Licenses to know (for client work)

- Wan 2.2, Z-Image, Audio8, Libra, Qwen3.5: Apache 2.0 (commercial OK)
- tiny-voca: CC BY 4.0 (commercial OK, give credit)
- NeuTTS Mini: NeuTTS Open License 1.1 (read before commercial use)
- Stable Audio Open: Stability AI Community License (read before commercial use)
- Whisper: MIT
