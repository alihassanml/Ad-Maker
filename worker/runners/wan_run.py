"""Wan 2.2: all AI clips of one ad. First every prompt is encoded, then the video model is loaded once."""
from common import finish, items, progress

import tempfile

import torch
from diffusers import WanPipeline
from diffusers.utils import export_to_video, load_image
from PIL import ImageOps
from run_wan import BASE, DTYPE, FPS, GGUF, NEGATIVE, PRESETS, free, load_video_pipe
from transformers import UMT5EncoderModel

GPU = torch.device("cuda")


def encode_all(prompts):
    te = UMT5EncoderModel.from_pretrained(BASE / "text_encoder", torch_dtype=DTYPE, device_map="auto",
                                          max_memory={0: "6500MiB", "cpu": "9GiB"},
                                          offload_folder=tempfile.mkdtemp(prefix="wan_te_"))
    pipe = WanPipeline.from_pretrained(BASE, text_encoder=te, transformer=None, vae=None, torch_dtype=DTYPE)
    done = []
    with torch.no_grad():
        for p in prompts:
            pe, ne = pipe.encode_prompt(prompt=p, negative_prompt=NEGATIVE, do_classifier_free_guidance=True, device=GPU)
            done.append((pe.to("cpu"), ne.to("cpu")))
    return done


todo = items()
if todo:
    embeds = encode_all([i["prompt"] for i in todo])
    free()
    pipe = load_video_pipe(BASE, GGUF, GPU, True, True)
    for n, (item, (pe, ne)) in enumerate(zip(todo, embeds)):
        progress(n + 1, len(todo))
        h, w, steps = PRESETS[item["preset"]]                       # the presets are wide; ads are tall
        frames = max(5, min(121, round(item["seconds"] * FPS / 4) * 4 + 1))
        image = ImageOps.fit(load_image(item["imagePath"]).convert("RGB"), (w, h))      # crop, never stretch
        with torch.no_grad():
            video = pipe(image=image, prompt_embeds=pe.to(GPU), negative_prompt_embeds=ne.to(GPU), width=w, height=h,
                         num_frames=frames, num_inference_steps=steps, guidance_scale=5.0,
                         generator=torch.Generator("cpu").manual_seed(item["seed"])).frames[0]
        finish(item, lambda p: export_to_video(video, str(p), fps=FPS))
