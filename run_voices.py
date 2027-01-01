"""Tests all voice models with one short line each. Saves WAV files in outputs\\voices.

  python run_voices.py                 (all 4 models)
  python run_voices.py libra audio8    (only some)
  python run_voices.py --en "Your English line" --ur "آپ کی اردو لائن"
"""
import argparse
import gc
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("HF_HOME", str(HERE / "hf"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("NEUTTS_TELEMETRY", "0")
MODELS = Path(os.environ.get("AI_MODELS") or HERE / "models")
OUT = HERE / "outputs" / "voices"

EN = "Welcome to our store. Fresh chai, made slowly, every single morning."
UR = "ہمارے اسٹور میں خوش آمدید۔ تازہ چائے، ہر صبح آہستہ سے بنائی جاتی ہے۔"
HI = "हमारी दुकान में आपका स्वागत है। ताज़ी चाय, हर सुबह धीरे से बनाई जाती है।"


def free():
    gc.collect()
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except ImportError:
        pass


def report(name, path, seconds_audio, took):
    print(f"   OK  {path.name}: {seconds_audio:.1f}s of speech in {took:.1f}s")


def save(path, audio, sr):
    import soundfile as sf
    sf.write(str(path), audio, sr, subtype="PCM_16")
    return len(audio) / sr


def test_libra(lines):
    from libra_tts import LibraTTS
    t = time.time()
    tts = LibraTTS(model=str(MODELS / "Libra-TTS"), backend="cuda", compile=False)
    print(f"   loaded in {time.time() - t:.0f}s. Voices: {', '.join(tts.voices)}")
    for lang, text in lines:
        t = time.time()
        audio = tts.synthesize(text, lang=lang)
        path = OUT / f"libra_{lang}.wav"
        report("libra", path, save(path, audio, tts.sample_rate), time.time() - t)
    del tts


def test_audio8(lines):
    import torch
    from transformers import AutoModel, AutoProcessor
    path_m = MODELS / "Audio8-TTS-Realistic-Air"
    t = time.time()
    proc = AutoProcessor.from_pretrained(path_m, trust_remote_code=True)
    model = AutoModel.from_pretrained(path_m, trust_remote_code=True, dtype=torch.bfloat16).eval().to("cuda")
    sr = model.config.codec_sample_rate
    print(f"   loaded in {time.time() - t:.0f}s")
    for lang, text in lines:
        t = time.time()
        inputs = proc(text=[text], return_tensors="pt")
        inputs = {k: (v.to("cuda") if torch.is_tensor(v) else v) for k, v in inputs.items()}
        with torch.inference_mode():
            out = model.generate(**inputs, max_new_tokens=1024, temperature=0.8, top_p=0.95, top_k=50,
                                 do_sample=True, return_dict_in_generate=True)
            wav, lens = model.decode_audio(out.codes)
        audio = wav[0, : int(lens[0])].float().cpu().numpy()
        path = OUT / f"audio8_{lang}.wav"
        report("audio8", path, save(path, audio, sr), time.time() - t)
    del model, proc


def test_neutts(lines):
    from neutts import NeuTTSMini
    t = time.time()
    m = NeuTTSMini(telemetry=False)
    print(f"   loaded in {time.time() - t:.0f}s. English voices: arthur, nora")
    for lang, text in lines:
        for speaker in ("nora", "arthur"):
            t = time.time()
            audio = m.infer(text, speaker=speaker)
            path = OUT / f"neutts_{lang}_{speaker}.wav"
            report("neutts", path, save(path, audio, m.sample_rate), time.time() - t)
    del m


def test_tinyvoca(lines):
    folder = MODELS / "tiny-voca-indic-30m"
    for lang, text in lines:
        path = OUT / f"tinyvoca_{lang}.wav"
        t = time.time()
        r = subprocess.run([sys.executable, "speak.py", text, "--voice", lang, "--out", str(path)],
                           cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0 or not path.exists():
            raise RuntimeError((r.stderr or r.stdout).strip()[-800:])
        import soundfile as sf
        info = sf.info(str(path))
        report("tinyvoca", path, info.frames / info.samplerate, time.time() - t)


TESTS = {
    "libra": (test_libra, lambda a: [("en", a.en), ("ur", a.ur)]),
    "audio8": (test_audio8, lambda a: [("en", a.en), ("hi", a.hi)]),
    "neutts": (test_neutts, lambda a: [("en", a.en)]),
    "tinyvoca": (test_tinyvoca, lambda a: [("ur", a.ur)]),
}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="*", help=f"any of: {', '.join(TESTS)} (default: all)")
    ap.add_argument("--en", default=EN)
    ap.add_argument("--ur", default=UR)
    ap.add_argument("--hi", default=HI)
    a = ap.parse_args()
    names = a.models or list(TESTS)
    bad = [n for n in names if n not in TESTS]
    if bad:
        raise SystemExit(f"unknown: {bad}. Choose from: {', '.join(TESTS)}")
    OUT.mkdir(parents=True, exist_ok=True)
    results = {}
    for n in names:
        fn, lines = TESTS[n]
        print(f"\n== {n}")
        try:
            fn(lines(a))
            results[n] = "OK"
        except Exception as e:  # one broken model must not stop the others
            traceback.print_exc()
            results[n] = f"FAILED: {type(e).__name__}: {str(e)[:200]}"
        free()
    print("\nSUMMARY")
    for n, r in results.items():
        print(f"  {n:9s} {r}")
    print(f"\nListen to the files in: {OUT}")


if __name__ == "__main__":
    main()