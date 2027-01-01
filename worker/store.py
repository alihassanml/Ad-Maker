"""One ad = one folder in ads\\. ad.json holds the whole ad; the video is only an export of it.

  ads\\<id>\\ad.json            the ad: brand, ideas, shots, texts
  ads\\<id>\\assets\\            pictures, voice, music, clips. The name is a fingerprint of the request,
                              so the same request is never made twice
  ads\\<id>\\uploads\\           the user's own pictures and videos
  ads\\<id>\\versions\\          every finished version, for Undo
"""
import hashlib
import json
import os
import re
import time
from pathlib import Path

IMAGES = {".png", ".jpg", ".jpeg", ".webp"}
VIDEOS = {".mp4", ".mov", ".webm"}
# Width and height of a single picture for each quality and shape, and the drawing steps. web/lib/types.ts shows the same.
SIZES = {"fast": {"tall": (544, 960), "portrait": (640, 800), "square": (720, 720), "wide": (960, 544)},
         "standard": {"tall": (704, 1280), "portrait": (896, 1120), "square": (1024, 1024), "wide": (1280, 704)},
         "high": {"tall": (1088, 1920), "portrait": (1280, 1600), "square": (1440, 1440), "wide": (1920, 1088)}}
STEPS = {"fast": 6, "standard": 9, "high": 9}


def write_json(path, data):
    temp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    for i in range(20):                       # Windows refuses this for a moment while the website reads the file
        try:
            os.replace(temp, path)
            return
        except PermissionError:
            if i == 19:
                raise
            time.sleep(0.05)


class Ad:
    def __init__(self, ads_dir, ad_id):
        if not re.fullmatch(r"[\w-]+", ad_id):
            raise ValueError("Bad ad id.")
        self.dir = Path(ads_dir) / ad_id
        self.data = json.loads((self.dir / "ad.json").read_text(encoding="utf-8"))
        for name in ("assets", "uploads", "versions", "work"):
            (self.dir / name).mkdir(exist_ok=True)

    def save(self):
        write_json(self.dir / "ad.json", self.data)

    def __getitem__(self, key):
        return self.data[key]

    def get(self, key, default=None):
        return self.data.get(key, default)

    @property
    def project(self):
        return self.data["project"]

    def asset(self, recipe, ext, folder="assets"):
        text = json.dumps(recipe, ensure_ascii=False, sort_keys=True)
        return self.dir / folder / f"{hashlib.sha256(text.encode()).hexdigest()[:16]}.{ext}"

    def speaks(self):
        """False = music only, no narrator."""
        return self.project["voice"].get("on", True)

    # ---- what each part of the ad needs. Change a word and the fingerprint changes, so only that part is made again
    def picture(self, shot):
        p = self.project
        prompt = f"Professional advertising photo. {p['world']} {shot['scene']} Natural light, real materials, no text, no logos."
        r = {"model": "zimage", "prompt": prompt, "seed": shot["seed"], "width": 704, "height": 1280}
        return r, self.asset(r, "png")

    def art(self):
        """A single picture the user asked for, without a video."""
        a = self.data["art"]
        quality = a.get("quality") if a.get("quality") in SIZES else "standard"
        width, height = SIZES[quality][a["shape"]]
        r = {"model": "zimage", "prompt": a["prompt"], "seed": a["seed"], "width": width, "height": height, "steps": STEPS[quality]}
        return r, self.asset(r, "png")

    def voice(self, shot):
        v = self.project["voice"]
        r = {"model": "voice", "engine": v["engine"], "name": v["name"], "style": v["style"],
             "lang": self.project["language"], "text": shot["voice"].strip()}
        return r, self.asset(r, "wav")

    def words(self, shot):
        recipe, wav = self.voice(shot)
        r = {"model": "whisper", "voice": recipe}
        return {**r, "wav": str(wav), "lang": recipe["lang"], "text": recipe["text"]}, self.asset(r, "json")

    def music(self):
        m = self.project["music"]
        r = {"model": "music", "prompt": m["prompt"], "seed": m["seed"], "seconds": 45, "steps": 100}
        return r, self.asset(r, "wav")

    def sound(self, shot):
        r = {"model": "music", "prompt": shot["sound"], "seed": 0, "seconds": 5, "steps": 60}
        return r, self.asset(r, "wav")

    def still(self, shot):
        """The picture behind a shot, or None (an end card without a photo)."""
        if shot.get("file"):
            return self.dir / "uploads" / shot["file"]
        if shot["kind"] == "scene":
            return self.picture(shot)[1]
        return self.dir / self["photo"] if self.get("photo") else None

    def clip(self, shot, seconds):
        r = {"model": "wan", "prompt": shot["movement"], "image": self.still(shot).name, "seed": shot["seed"],
             "seconds": seconds, "preset": shot.get("quality", "fast")}
        return r, self.asset(r, "mp4")

    def wants_clip(self, shot):
        s = self.still(shot)
        return bool(shot.get("aiVideo") and shot["kind"] == "scene" and s and s.suffix.lower() in IMAGES)

    # ---- versions
    def commit(self):
        n = self.get("version", 0) + 1
        self.data["version"] = n
        write_json(self.dir / "versions" / f"{n}.json", {k: self.data.get(k) for k in ("title", "project", "video", "cover", "idea")})
        self.save()

    def undo(self):
        n = self.get("version", 0)
        if not n:
            raise ValueError("There is nothing to undo.")
        now = json.loads((self.dir / "versions" / f"{n}.json").read_text(encoding="utf-8"))
        if now["project"] == self.data.get("project"):     # nothing half-changed, so go one version back
            if n == 1:
                raise ValueError("This is the first version. There is nothing to undo.")
            n -= 1
            now = json.loads((self.dir / "versions" / f"{n}.json").read_text(encoding="utf-8"))
        self.data.update(now, version=n)
        self.save()
