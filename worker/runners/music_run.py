"""Stable Audio Open: the music and the sound effects of one ad."""
from common import MODELS, finish, items, progress

import soundfile as sf
import torch
from diffusers import StableAudioPipeline

todo = items()
if todo:
    pipe = StableAudioPipeline.from_pretrained(MODELS / "stable-audio-open-1.0", torch_dtype=torch.float16)
    pipe.enable_model_cpu_offload()
    for n, item in enumerate(todo):
        progress(n + 1, len(todo))
        with torch.no_grad():
            audio = pipe(item["prompt"], negative_prompt="low quality, distorted, vocals, speech",
                         num_inference_steps=item["steps"], audio_end_in_s=float(item["seconds"]),
                         generator=torch.Generator("cpu").manual_seed(item["seed"])).audios[0]
        finish(item, lambda p: sf.write(str(p), audio.T.float().cpu().numpy(), pipe.vae.sampling_rate, subtype="PCM_16"))
