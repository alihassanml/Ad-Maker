"""All voice lines of one ad. Engines: libra, audio8, neutts, tinyvoca."""
from common import MODELS, finish, items, progress

import subprocess
import sys

import soundfile as sf


def libra():
    from libra_tts import LibraTTS
    tts = LibraTTS(model=str(MODELS / "Libra-TTS"), backend="cuda", compile=False)

    def speak(i, path):
        extra = {"style": i["style"]} if i["style"] else {}
        sf.write(str(path), tts.synthesize(i["text"], voice=i["name"] or "nina", lang=i["lang"], **extra),
                 tts.sample_rate, subtype="PCM_16")
    return speak


def audio8():
    import torch
    from transformers import AutoModel, AutoProcessor
    folder = MODELS / "Audio8-TTS-Realistic-Air"
    proc = AutoProcessor.from_pretrained(folder, trust_remote_code=True)
    model = AutoModel.from_pretrained(folder, trust_remote_code=True, dtype=torch.bfloat16).eval().to("cuda")

    def speak(i, path):
        torch.manual_seed(0)                    # without this, every line could get a different speaker
        inputs = {k: (v.to("cuda") if torch.is_tensor(v) else v) for k, v in proc(text=[i["text"]], return_tensors="pt").items()}
        with torch.inference_mode():
            out = model.generate(**inputs, max_new_tokens=1024, temperature=0.8, top_p=0.95, top_k=50, do_sample=True,
                                 return_dict_in_generate=True)
            wav, lens = model.decode_audio(out.codes)
        sf.write(str(path), wav[0, :int(lens[0])].float().cpu().numpy(), model.config.codec_sample_rate, subtype="PCM_16")
    return speak


def neutts():
    from neutts import NeuTTSMini
    m = NeuTTSMini(telemetry=False)
    return lambda i, path: sf.write(str(path), m.infer(i["text"], speaker=i["name"] or "nora"), m.sample_rate, subtype="PCM_16")


def tinyvoca():
    def speak(i, path):
        subprocess.run([sys.executable, "speak.py", i["text"], "--voice", i["lang"], "--style", i["style"] or "conv",
                        "--out", str(path)], cwd=MODELS / "tiny-voca-indic-30m", check=True)
    return speak


todo = items()
if todo:
    speak = {"libra": libra, "audio8": audio8, "neutts": neutts, "tinyvoca": tinyvoca}[todo[0]["engine"]]()
    for n, item in enumerate(todo):
        progress(n + 1, len(todo))
        finish(item, lambda p: speak(item, p))
