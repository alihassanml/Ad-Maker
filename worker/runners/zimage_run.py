"""Z-Image: all pictures of one ad. The model is loaded once."""
from common import finish, items, progress

import torch
from run_zimage import BASE, GGUF, GPU, encode, load_image_pipe

todo = items()
if todo:
    embeds = encode([i["prompt"] for i in todo], BASE, GPU)
    pipe = load_image_pipe(BASE, GGUF, GPU)
    if any(i["width"] * i["height"] > 1_300_000 for i in todo):
        pipe.vae.enable_tiling()                          # a big picture is unpacked in parts, so 8 GB is enough
    for n, (item, emb) in enumerate(zip(todo, embeds)):
        progress(n + 1, len(todo))
        with torch.no_grad():
            image = pipe(prompt_embeds=[emb.to(GPU)], width=item["width"], height=item["height"], num_inference_steps=item.get("steps", 9),
                         guidance_scale=0.0, generator=torch.Generator("cpu").manual_seed(item["seed"])).images[0]
        finish(item, image.save)
