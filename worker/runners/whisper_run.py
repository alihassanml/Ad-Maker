"""Whisper: finds when each word is spoken. The words themselves come from our script, so they are always right."""
from common import MODELS, finish, items, progress

import json
from math import gcd

import soundfile as sf
import torch
from scipy.signal import resample_poly
from transformers import pipeline

NAMES = {"en": "english", "ur": "urdu", "hi": "hindi", "pa": "punjabi", "ar": "arabic", "bn": "bengali", "es": "spanish",
         "fr": "french", "de": "german", "it": "italian", "pt": "portuguese", "ru": "russian", "id": "indonesian",
         "zh": "chinese", "ja": "japanese", "ko": "korean", "ta": "tamil", "te": "telugu", "mr": "marathi", "gu": "gujarati"}

todo = items()
if todo:
    asr = pipeline("automatic-speech-recognition", model=str(MODELS / "whisper-large-v3-turbo"), dtype=torch.float16, device="cuda")
    for n, item in enumerate(todo):
        progress(n + 1, len(todo))
        audio, sr = sf.read(item["wav"], dtype="float32", always_2d=True)
        g = gcd(sr, 16000)
        mono = resample_poly(audio.mean(axis=1), 16000 // g, sr // g).astype("float32")
        kw = {"task": "transcribe"}
        if item["lang"] in NAMES:
            kw["language"] = NAMES[item["lang"]]
        r = asr({"raw": mono, "sampling_rate": 16000}, return_timestamps="word", generate_kwargs=kw)
        words = [[c["text"].strip(), *c["timestamp"]] for c in r.get("chunks", []) if c["timestamp"][0] is not None]
        finish(item, lambda p: p.write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8"))
