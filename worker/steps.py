"""The pipeline. Each step does one thing, then `advance` looks at what is still missing and adds only those steps.

  start -> brand -> ideas -> script -> pictures -> voice -> music -> captions -> (AI video) -> edit
  one picture only:  chat -> prompt -> image
"""
import json
from dataclasses import dataclass
from typing import Any

import brain
import changes
import edit
import timeline
from website import fetch, read_brand


class BadInput(Exception):
    """The job itself is wrong. Trying again does not help."""


@dataclass
class Ctx:
    gpu: Any
    model: Any
    jobs: Any
    job: Any
    data: dict
    ad: Any
    log: Any
    cancelled: Any
    specs: Any

    def say(self, text):
        self.jobs.progress(self.job["id"], text)

    def add(self, step, model, sort, data=None, optional=False):
        self.jobs.add(self.job["ad_id"], self.job["run"], step, model, sort, data, optional)


def missing(pairs):
    """Items whose file does not exist yet, each only once."""
    return list({str(out): {**item, "out": str(out)} for item, out in pairs if not out.exists()}.values())


def needs(ad):
    shots, p = ad.project["shots"], ad.project
    spoken = [s for s in shots if s["voice"] and ad.speaks()]
    return {
        "pictures": missing(ad.picture(s) for s in shots if s["kind"] == "scene" and not s.get("file")),
        "voice": missing(ad.voice(s) for s in spoken),
        "music": missing([ad.music()] if p["music"]["on"] else []),
        "sounds": missing(ad.sound(s) for s in shots if s.get("sound")),
        "captions": missing(ad.words(s) for s in spoken if s["kind"] != "end") if p["captions"] else [],
    }


def advance(ctx):
    ad = ctx.ad
    if "brand" not in ad.data:
        return ctx.add("brand", "code", 5)
    if not ad.get("ideas"):
        return ctx.add("ideas", brain.writer(ad), 10)
    if not ad.get("project"):
        return ctx.add("script", brain.writer(ad), 15)
    n = needs(ad)
    if n["pictures"]:
        ctx.add("pictures", "zimage", 20)
    if n["voice"]:
        ctx.add("voice", "voice", 30)
    if n["music"] or n["sounds"]:
        ctx.add("music", "music", 35, optional=True)
    if n["captions"]:
        ctx.add("captions", "whisper", 40, optional=True)
    if any(ad.wants_clip(s) for s in ad.project["shots"]):
        ctx.add("clips_plan", "code", 45)
    return ctx.add("edit", "code", 90)


# ---------------------------------------------------------------- steps
def prefer(ctx):
    """The user's model choice comes with the job. It is kept on the ad for the next steps."""
    if chosen := {k: ctx.data[k] for k in ("writer", "reasoning", "make", "imageSize", "imageQuality") if k in ctx.data}:
        ctx.ad.data.update(chosen)
        ctx.ad.save()


def start(ctx):
    prefer(ctx)
    advance(ctx)


def change(ctx):
    prefer(ctx)
    try:
        changes.apply(ctx.ad, ctx.data["changes"])
    except changes.BadChange as e:
        raise BadInput(str(e)) from None
    if not (len(ctx.data["changes"]) == 1 and ctx.data["changes"][0]["op"] == "undo"):     # Undo already has its video
        advance(ctx)


def draw(ctx, said):
    """One still picture for this message. The high sort number keeps it after any video work of the same run."""
    ctx.add("prompt", brain.writer(ctx.ad), 95, {"say": said})


def talk(ctx):
    """Before there is a video: answer the user, make a picture, or start the ad once they said what to advertise."""
    ad, said = ctx.ad, ctx.data["say"].strip()
    earlier = ad.get("said", [])
    want, pictures = ad.get("make", "auto"), ad.get("kind") == "image"
    if ad.get("photo") and want != "image":              # a product photo means they want the ad
        answer = {"intent": "video", "reply": "I am making your ad."}
    elif brain.GREETING.match(said):                     # no model is needed for this
        answer = {"intent": "talk", "reply": "Hi! Describe the picture you want." if want == "image" or pictures else
                  "Hi! Tell me what you want to advertise: the brand or website, what you sell, the price and who it is for."}
    else:
        answer = brain.decide(ctx, earlier, said, want, pictures)
    ad.data["said"] = [*earlier, said]
    if answer["intent"] == "talk":
        ad.save()
        return {"reply": answer["reply"]}
    if answer["intent"] == "image":
        if not pictures:
            ad.data.update(started=True, kind="image", title=said[:60], input=said[:300])
        ad.save()
        draw(ctx, said)
        return {"reply": answer["reply"]}
    ad.data.pop("kind", None)
    # Greetings are not facts about the product
    brand_line, details = brain.brand_and_details([m for m in ad["said"] if not brain.GREETING.match(m)] or [said])
    ad.data.update(started=True, input=brand_line, title=brand_line, details=details)
    ad.save()
    advance(ctx)
    return {"reply": answer["reply"]}


def chat(ctx):
    prefer(ctx)
    if not ctx.ad.get("project"):
        if ctx.ad.get("started", True) and ctx.ad.get("kind") != "image":
            raise BadInput("This ad has no script yet.")
        return talk(ctx)
    if brain.GREETING.match(ctx.data["say"]):            # saying hi never changes the ad
        ctx.ad.data["reply"] = "Hi! Tell me what to change in this ad, or press New ad to make another one."
        ctx.ad.save()
        return {"reply": ctx.ad["reply"]}
    if ctx.ad.get("make") == "image":                    # the user chose Image: a picture, and the video stays
        answer = brain.decide(ctx, [], ctx.data["say"], "image", True)
        if answer["intent"] == "image":
            draw(ctx, ctx.data["say"])
        return {"reply": answer["reply"]}
    ops = brain.chat(ctx)
    if wanted := [c for c in ops if c["op"] == "image"]:
        draw(ctx, wanted[0]["value"] or ctx.data["say"])
    if ops := [c for c in ops if c["op"] != "image"]:
        ctx.add("change", "code", 12, {"changes": ops})
    return {"reply": ctx.ad.get("reply")}           # kept with the job, so the chat can show it later


def brand(ctx):
    """Reads the website, if there is one. Without a website, only the owner's own words are used."""
    ad = ctx.ad
    found, text = {}, ad["input"].strip()
    if " " not in text and "." in text:
        try:
            found = read_brand(text)
        except (OSError, ValueError) as e:
            ad.data["note"] = f"The website could not be read ({e}). The ad uses only what you typed."
        if found.get("image") and not ad.get("photo"):
            try:
                _, kind, data = fetch(found["image"], 15_000_000, "image/*")
                ext = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}.get(kind.split(";")[0].strip())
                if ext:
                    (ad.dir / f"photo.{ext}").write_bytes(data)
                    edit.load(ad.dir / f"photo.{ext}")
                    ad.data["photo"] = f"photo.{ext}"
            except (OSError, ValueError):
                pass                             # no photo is fine
    if ad.get("photo"):
        try:
            edit.load(ad.dir / ad["photo"])
        except (OSError, ValueError):
            raise BadInput("The photo could not be opened. Try a different photo.") from None
    ad.data["brand"] = found
    ad.save()
    advance(ctx)


def ideas(ctx):
    brain.ideas(ctx)
    advance(ctx)


def script(ctx):
    brain.script(ctx)
    advance(ctx)


def prompt(ctx):
    ctx.ad.data["art"] = brain.picture(ctx, ctx.data["say"])
    ctx.ad.save()
    ctx.add("image", "zimage", 96)


def image(ctx):
    ad = ctx.ad
    recipe, out = ad.art()
    make(ctx, [] if out.exists() else [{**recipe, "out": str(out)}])
    ad.data["images"] = [*(n for n in ad.get("images", []) if n != out.name), out.name]
    if ad.get("kind") == "image":
        ad.data["cover"] = out.name
    ad.save()
    return {"image": out.name}                           # kept with the job: the chat shows it under the message


def make(ctx, items):
    """Runs one model for a list of items, then checks that every file is really there."""
    if not items:
        return
    spec = ctx.specs / f"job_{ctx.job['id']}.json"
    spec.write_text(json.dumps({"items": items}, ensure_ascii=False), encoding="utf-8")
    ctx.gpu.run(ctx.model, [str(spec)], ctx.log)
    if left := [i for i in items if not (ctx.ad.dir / "assets" / i["out"].replace("\\", "/").split("/")[-1]).exists()]:
        raise RuntimeError(f"{ctx.model.name} did not make {len(left)} of {len(items)} files.")


def pictures(ctx):
    make(ctx, needs(ctx.ad)["pictures"])


def voice(ctx):
    make(ctx, needs(ctx.ad)["voice"])


def music(ctx):
    n = needs(ctx.ad)
    make(ctx, n["music"] + n["sounds"])


def captions(ctx):
    make(ctx, needs(ctx.ad)["captions"])


def clip_items(ad):
    shots = [(s, *ad.clip(s, timeline.clip_seconds(ad, s))) for s in ad.project["shots"] if ad.wants_clip(s)]
    return missing(({**recipe, "imagePath": str(ad.still(s))}, out) for s, recipe, out in shots)


def clips_plan(ctx):
    """The voice is ready now, so we know how long each clip must be."""
    if clip_items(ctx.ad):
        ctx.add("clips", "wan", 50)


def clips(ctx):
    make(ctx, clip_items(ctx.ad))


STEPS = {"start": start, "change": change, "chat": chat, "brand": brand, "ideas": ideas, "script": script, "pictures": pictures,
         "voice": voice, "music": music, "captions": captions, "clips_plan": clips_plan, "clips": clips, "edit": edit.render, "prompt": prompt, "image": image}
