"""Small stand-ins for all AI models. They make real files (pictures, sound, clips) in a moment, without the GPU.

  fake_ai.py run <spec.json>      like every runner
  fake_ai.py qwen <port>          like llama-server
"""
import http.server
import json
import os
import sys
import time
from pathlib import Path


def runner():
    import numpy as np
    import soundfile as sf
    from PIL import Image, ImageDraw
    items = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))["items"]
    for n, i in enumerate(items):
        print(f"\nPROGRESS {n + 1} of {len(items)}", flush=True)
        time.sleep(float(os.environ.get("FAKE_DELAY", 0)))
        out = Path(i["out"])
        if i["model"] == "zimage":
            img = Image.linear_gradient("L").resize((i["width"], i["height"])).convert("RGB")
            img = Image.blend(img, Image.new("RGB", img.size, ((i["seed"] * 7) % 200 + 40, (i["seed"] * 13) % 200 + 40, 120)), 0.7)
            ImageDraw.Draw(img).ellipse((200, 480, 500, 780), fill=(230, 200, 120))
            img.save(out)
        elif i["model"] == "voice":
            sr, sec = 24000, 0.4 + 0.33 * len(i["text"].split())
            t = np.arange(int(sr * sec)) / sr
            sf.write(str(out), (0.3 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 3 * t) > -0.3)).astype("float32"), sr)
        elif i["model"] == "music":
            sr = 44100
            t = np.arange(sr * i["seconds"]) / sr
            beat = t % 0.6                         # 100 beats per minute, first beat at 0
            kick = 0.6 * np.sin(2 * np.pi * 60 * beat) * np.exp(-beat * 18)
            sf.write(str(out), np.stack([kick + 0.05 * np.sin(2 * np.pi * 440 * t)] * 2, 1).astype("float32"), sr)
        elif i["model"] == "whisper":
            out.write_text(json.dumps([[w, k * 0.33, k * 0.33 + 0.3] for k, w in enumerate(i["text"].split())], ensure_ascii=False), encoding="utf-8")
        elif i["model"] == "wan":
            import av
            with av.open(str(out), "w") as f:
                s = f.add_stream("libx264", rate=24)
                s.width, s.height, s.pix_fmt = 480, 832, "yuv420p"
                base = Image.open(i["imagePath"]).convert("RGB").resize((480, 832))
                for k in range(int(i["seconds"] * 24)):
                    img = base.copy()
                    ImageDraw.Draw(img).rectangle((k * 3, 700, k * 3 + 60, 760), fill=(255, 0, 0))
                    f.mux(s.encode(av.VideoFrame.from_image(img)))
                f.mux(s.encode(None))


def answer(body):
    props = body["response_format"]["json_schema"]["schema"]["properties"]
    said = body["messages"][-1]["content"]
    if "intent" in props:
        new, kinds = said.split("Newest message:")[-1], props["intent"]["enum"]
        picture = "image" in kinds and ("video" not in kinds or "picture of" in new or "make it" in new)
        return {"intent": "talk" if "what can you do" in new else "image" if picture else "video", "reply": "I make video ads."}
    if "picture" in props:
        new = said.split("The user says:")[-1].strip()
        return {"change_of_previous": "make it" in new, "shape": "square" if "square" in new else "tall", "picture": f"A detailed picture. {new.split(chr(10))[0]}"}
    if "audience" in props:
        return {"name": "Slow Drop", "product": "Cold brew coffee", "audience": "Busy office workers", "feeling": "calm", "price": "$4.50"}
    if "ideas" in props:
        return {"ideas": [{"truth": "People rush, but they want calm", "idea": f"A quiet drop falls. {k}", "hook": "Everything is fast."} for k in range(3)]}
    if "checks" in props:
        n = props["checks"]["minItems"]
        return {"checks": [{"n": k + 1, "only_us": True, "silent": True, "easy": k % 2 == 0} for k in range(n)]}
    if "changes" in props:
        if "picture of" in said:
            return {"changes": [{"op": "image", "shot": 0, "value": "a red cup"}], "reply": "Here is a picture."}
        return {"changes": [{"op": "button", "shot": 0, "value": "Try it"}, {"op": "price", "shot": 0, "value": "$99"}], "reply": "I changed the button."}
    n = props["shots"]["minItems"]
    photo = "photo" in props["shots"]["items"]["properties"]["kind"]["enum"]
    lines = ["Everything is fast.", "This is not.", "", "Made slowly for 18 hours.", "One quiet drop at a time.", "For busy mornings.", "Take a breath.", "Stay calm."]
    if "in Urdu" in said:
        lines = ["سب کچھ تیز ہے۔", "یہ نہیں۔", "", "آہستہ بنایا گیا۔", "ایک وقت میں ایک قطرہ۔", "مصروف صبح کے لیے۔", "سانس لیں۔", "پرسکون رہیں۔"]
    return {"world": "Small dark wood bar, early morning, light from the left, 50mm lens.", "end_line": "Slow is good", "end_voice": "Slow Drop.",
            "button": "Order now", "music": "calm piano, 100 BPM", "character": "A woman in her thirties, green coat.", "shots": [
                {"kind": "photo" if photo and k == 3 else "scene", "framing": "Close-up", "subject": f"drop number {k}" + (" held by a woman" if k == 1 else ""), "setting": "dark wood bar", "light": "soft from the left", "people": k == 1, "movement": "steam rises",
                 "motion": ["push_in", "pan_left", "pull_out", "pan_right"][k % 4], "voice": lines[k], "text": "50% off" if k == 1 else "18 hours" if k == 3 else "",
                 "sound": "water drop" if k < 4 else ""} for k in range(n)]}


class Qwen(http.server.BaseHTTPRequestHandler):
    def _send(self, body):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        self._send({"status": "ok"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self._send({"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(answer(body))}}]})

    def log_message(self, *a):
        pass


def fake_models(port):
    """The same names as the real models, for tests."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from models import Model
    me = [sys.executable, str(Path(__file__).resolve())]
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port9 = s.getsockname()[1]
    return {"code": Model("code", "code", 0, 300), "qwen": Model("qwen", "server", 1, 60, [*me, "qwen", str(port)], port=port),
            "qwen9": Model("qwen9", "server", 1, 60, [*me, "qwen", str(port9)], port=port9),
            **{n: Model(n, "command", 1, 120, [*me, "run"]) for n in ("zimage", "voice", "music", "whisper", "wan")}}


if __name__ == "__main__":
    if sys.argv[1] == "run":
        runner()
    elif sys.argv[1] == "qwen":
        http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), Qwen).serve_forever()
    elif sys.argv[1] == "worker":          # the whole worker with fake models, for testing the website
        models = fake_models(int(sys.argv[2]))
        from gpu import Gpu, die_together
        from worker import Worker
        keep = die_together()
        Worker(os.environ["DATA_DIR"], os.environ["ADS_DIR"], models, Gpu(free=lambda: 8000)).loop()
