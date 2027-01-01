"""Applies small changes to the ad. The same code is used by the edit form and by the chat."""
import random
import re

from brain import LIBRA_STYLES, MOTIONS, VOICES, choose_voice
from store import IMAGES, VIDEOS

YES = {"yes", "true", "on", "1"}


class BadChange(Exception):
    """The request itself is wrong. Trying again does not help."""


def number(value, low, high):
    m = re.search(r"-?\d+(\.\d+)?", str(value))
    if not m:
        raise BadChange(f"'{value}' is not a number.")
    return max(low, min(high, float(m.group())))


def apply(ad, changes):
    for c in changes:
        change(ad, c["op"], int(c.get("shot") or 0), str(c.get("value") if c.get("value") is not None else "").strip())
    ad.save()


def change(ad, op, shot_no, value):
    if op == "undo":
        try:
            return ad.undo()
        except ValueError as e:
            raise BadChange(str(e)) from None
    if op == "other_idea":
        ad.data["idea"] = (ad["idea"] + 1) % len(ad["ideas"])
        ad.data["project"] = None
        return None
    p = ad.get("project")
    if not p:
        raise BadChange("This ad has no script yet.")
    shots, end = p["shots"], p["end"]
    whole = {"price": (end, "price"), "button": (end, "button"), "end_line": (end, "line"), "name": (end, "name")}
    if op in whole:
        target, key = whole[op]
        target[key] = value[:80]
    elif op == "music":
        if value:
            p["music"].update(prompt=value[:300], on=True)
        p["music"]["seed"] = random.randrange(10**6)
    elif op == "music_volume":
        p["music"]["volume"] = round(number(value, -30, -6))
    elif op == "music_on":
        p["music"]["on"] = ad.data["musicOn"] = value.lower() in YES
    elif op == "captions":
        p["captions"] = ad.data["captionsOn"] = value.lower() in YES
    elif op == "ai_label":
        p["label"] = ad.data["aiLabel"] = value.lower() in YES
    elif op == "voice_model":                        # value = model, or model:speaker
        engine, _, name = value.partition(":")
        if engine not in VOICES or p["language"] not in VOICES[engine][0]:
            raise BadChange("This voice model cannot speak this language.")
        p["voice"] = {**choose_voice(p["language"], name, ad.get("mood") or p["voice"]["style"], engine), "on": ad.speaks()}
        ad.data.update(voiceEngine=engine, voiceName=p["voice"]["name"])
    elif op == "voice_on":
        p["voice"]["on"] = ad.data["voiceOn"] = value.lower() in YES
    elif op == "voice_style":
        if value in LIBRA_STYLES:
            ad.data["mood"] = value
            p["voice"] = {**choose_voice(p["language"], p["voice"]["name"], value, p["voice"]["engine"]), "on": ad.speaks()}
    elif op == "ai_video" and shot_no == 0:
        for s in shots:
            s.update(aiVideo=value != "off" and s["kind"] == "scene", quality=value if value in ("fast", "final") else s["quality"])
    else:
        if not 1 <= shot_no <= len(shots):
            raise BadChange(f"Shot {shot_no} does not exist.")
        s = shots[shot_no - 1]
        if op == "text":
            s["text"] = value[:80]
        elif op == "voice":
            s["voice"] = value[:300]
        elif op == "picture":
            if s["kind"] == "end":
                raise BadChange("The end card has no AI picture.")
            s.update(kind="scene", scene=value[:1500], file=None, people=bool(re.search(r"\b(man|woman|person|people|girl|boy|child|face)\b", value, re.I)))
        elif op == "new_picture":
            s.update(seed=random.randrange(10**6), file=None)
        elif op == "file":
            if not re.fullmatch(r"[a-f0-9]{16}\.\w+", value) or not (ad.dir / "uploads" / value).is_file() \
                    or "." + value.split(".")[-1] not in IMAGES | VIDEOS:
                raise BadChange("The uploaded file was not found.")
            s.update(file=value, people=False)
        elif op == "seconds":
            s["seconds"] = round(number(value, 0, 10), 1)
        elif op == "motion":
            if value in MOTIONS:
                s["motion"] = value
        elif op == "ai_video":
            s.update(aiVideo=value != "off" and s["kind"] == "scene", quality=value if value in ("fast", "final") else s["quality"])
        elif op == "move":
            if s["kind"] != "end":
                shots.insert(int(number(value, 1, len(shots) - 1)) - 1, shots.pop(shot_no - 1))
        elif op == "remove":
            if s["kind"] == "end" or len(shots) <= 2:
                raise BadChange("This shot cannot be removed.")
            shots.pop(shot_no - 1)
        else:
            raise BadChange(f"Unknown change: {op}")
    return None
