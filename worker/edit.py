"""Puts the ad together with FFmpeg: moving pictures, clips, film look, text, captions, voice and music."""
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from store import VIDEOS
from timeline import FPS, LEAD, captions, clip_seconds, lengths

W, H = 1080, 1920
INK = (13, 21, 20)
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
FONTS = {"hi": "Nirmala UI", "bn": "Nirmala UI", "pa": "Nirmala UI", "ta": "Nirmala UI", "te": "Nirmala UI", "mr": "Nirmala UI",
         "gu": "Nirmala UI", "zh": "Microsoft YaHei", "ja": "Yu Gothic", "ko": "Malgun Gothic"}


def ffmpeg_exe():
    import imageio_ffmpeg
    return os.environ.get("FFMPEG") or imageio_ffmpeg.get_ffmpeg_exe()


class Ffmpeg:
    """Runs FFmpeg and ends it if the user cancels."""

    def __init__(self, cancelled):
        self.exe, self.cancelled = ffmpeg_exe(), cancelled

    def __call__(self, args, cwd):
        p = subprocess.Popen([self.exe, "-y", "-hide_banner", "-nostats", "-loglevel", "info", *map(str, args)], cwd=cwd,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, creationflags=NO_WINDOW)
        while True:
            try:
                err = p.communicate(timeout=0.5)[1].decode("utf-8", "replace")
                break
            except subprocess.TimeoutExpired:
                if self.cancelled.is_set():
                    p.kill()
                    p.communicate()
                    raise RuntimeError("Cancelled") from None
        if p.returncode:
            raise RuntimeError("FFmpeg: " + " | ".join(err.strip().splitlines()[-4:]))
        return err


# ---------------------------------------------------------------- pictures
def rounded(img, radius):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius, fill=255)
    if img.mode == "RGBA":
        return img, img.getchannel("A")
    return img, mask


def compose(ad, shot, out):
    """One 1080 x 1920 picture. The real product photo is never changed, only placed."""
    src = ad.still(shot)
    if shot["kind"] == "end":
        page = Image.new("RGB", (W, H), INK)
        if src and src.suffix.lower() not in VIDEOS:
            photo = ImageOps.contain(load(src), (690, 600))
            img, mask = rounded(photo, 28)
            page.paste(img, ((W - img.width) // 2, 310 + (600 - img.height) // 2), mask)
    elif shot["kind"] == "photo" and not shot.get("file"):
        photo = load(src)
        if photo.mode == "RGBA":
            page = Image.new("RGB", (W, H), (240, 242, 241))
        else:
            page = ImageOps.fit(photo, (W // 4, H // 4)).filter(ImageFilter.GaussianBlur(18)).resize((W, H))
            page = Image.blend(page, Image.new("RGB", (W, H), INK), 0.35)
        photo = ImageOps.contain(photo, (860, 660))       # between the big text and the captions, so nothing covers it
        img, mask = rounded(photo, 28)
        page.paste(img, ((W - img.width) // 2, 750 - img.height // 2), mask)
    else:
        page = ImageOps.fit(load(src).convert("RGB"), (W, H))
    page.save(out)


def load(path):
    img = ImageOps.exif_transpose(Image.open(path))
    alpha = img.mode in ("RGBA", "LA") or "transparency" in img.info
    if alpha:
        img = img.convert("RGBA")
        if img.getchannel("A").getextrema()[0] == 255:      # no transparent part
            img = img.convert("RGB")
        return img
    return img.convert("RGB")


LOOK = "eq=saturation=0.92:contrast=0.98,vignette=angle=PI/8,noise=c0s=6:c0f=t+u"


def segment(ad, shot, seconds, ff):
    """One shot as a finished clip. Saved by fingerprint, so changing a text does not make it again."""
    n = round(seconds * FPS)
    clip = ad.clip(shot, clip_seconds(ad, shot))[1] if ad.wants_clip(shot) else None
    src = clip if clip and clip.exists() else ad.still(shot)
    is_video = bool(src and src.suffix.lower() in VIDEOS) and shot["kind"] != "end"
    out = ad.asset({"src": src.name if src else None, "kind": shot["kind"], "motion": shot["motion"], "frames": n, "look": LOOK, "v": 2}, "mp4", "work")
    if out.exists():
        return out
    temp = out.with_name("_" + out.name)
    still = out.with_suffix(".png")
    if is_video:
        have = video_seconds(src)
        slow = min(1.25, max(1.0, seconds / have)) if have else 1.0
        graph = (f"setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
                 f"tpad=stop_mode=clone:stop_duration={seconds:.3f},{LOOK},setsar=1,format=yuv420p")
        source = ["-i", src]
    else:
        compose(ad, shot, still)
        z = {"push_in": f"1+0.10*on/{n}", "pull_out": f"1.10-0.10*on/{n}", "hold": f"1+0.03*on/{n}"}.get(shot["motion"], "1.10")
        x = {"pan_right": f"(iw-iw/zoom)*on/{n}", "pan_left": f"(iw-iw/zoom)*(1-on/{n})"}.get(shot["motion"], "(iw-iw/zoom)/2")
        look = LOOK if shot["kind"] == "scene" or shot.get("file") else "noise=c0s=3:c0f=t+u"     # keep the product's real colors
        z = "1" if shot["kind"] == "end" else z
        graph = (f"scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='{z}':x='{x}':y='(ih-ih/zoom)/2':d={n}:s={W}x{H}:fps={FPS},"
                 f"{look},setsar=1,format=yuv420p")
        source = ["-i", still]
    try:
        ff([*source, "-an", "-vf", graph, "-frames:v", n, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-video_track_timescale", "15360", temp], ad.dir)
        os.replace(temp, out)
    finally:
        still.unlink(missing_ok=True)
        temp.unlink(missing_ok=True)
    return out


def video_seconds(path):
    import av
    with av.open(str(path)) as f:
        s = f.streams.video[0]
        return float(s.duration * s.time_base) if s.duration else (f.duration or 0) / 1e6


# ---------------------------------------------------------------- text
def stamp(t):
    c = max(0, round(t * 100))
    return f"{c // 360000}:{c // 6000 % 60:02}:{c // 100 % 60:02}.{c % 100:02}"


def safe(text):
    return re.sub(r"\s+", " ", text.replace("\\", "/").replace("{", "(").replace("}", ")")).strip()


def subtitles(ad, durations):
    """All words on the screen, as one ASS file. Everything stays inside the TikTok and Reels safe area."""
    p, font = ad.project, FONTS.get(ad.project["language"], "Segoe UI Semibold")
    style = lambda name, size, outline, align, margin, color="&H00FFFFFF", border=1, back="&H60141510": (
        f"Style: {name},{font},{size},{color},{color},{back},{back},-1,0,0,0,100,100,0,0,{border},{outline},0,{align},150,192,{margin},1")
    lines, add = [], lambda a, b, name, text: lines.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},{name},,0,0,0,,{text}")
    t = 0.0
    for s, d in zip(p["shots"], durations):
        if s["text"] and s["kind"] != "end":
            add(t + 0.1, t + d, "Big", r"{\fad(150,0)\blur3}" + safe(s["text"]))
        if s["people"] and p.get("label"):
            add(t, t + d, "Label", "AI-generated person")
        if s["kind"] == "end":
            y = 960 if ad.still(s) else 620
            for key, name, size, per_line in (("name", "End", 76, 20), ("line", "EndSmall", 48, 32), ("price", "End", 76, 20), ("button", "Button", 48, 30)):
                if text := safe(p["end"][key]):
                    gap = 36 if key == "button" else 0
                    add(t, t + d, name, rf"{{\an8\pos(540,{y + gap})\fad(200,0)}}" + text)
                    y += round(size * 1.35) * (1 + (len(text) - 1) // per_line) + 14 + gap
        t += d
    if p["captions"]:
        for a, b, words in captions(ad, durations):
            if a < t - durations[-1] or p["shots"][-1]["kind"] != "end":          # the end card has its own text
                add(a, min(b, t - durations[-1]) if p["shots"][-1]["kind"] == "end" else b, "Caption", r"{\blur2}" + safe(words))
    return "\n".join([
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, "
        "ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        style("Big", 92, 4, 8, 320), style("Caption", 58, 4, 2, 690), style("Label", 26, 2, 7, 292),
        style("End", 76, 0, 8, 0), style("EndSmall", 48, 0, 8, 0),
        style("Button", 48, 22, 8, 0, "&H0014150D", 3, "&H00FFFFFF"), "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text", *lines, ""])


# ---------------------------------------------------------------- sound
def sound_graph(ad, durations, first_input):
    """Voice in a small room, music that goes down when the voice speaks, and one final loudness."""
    p, total = ad.project, sum(durations)
    inputs, graph, voices, extras, i, t = [], [], [], [], first_input, 0.0
    for s, d in zip(p["shots"], durations):
        if ad.speaks() and s["voice"] and (wav := ad.voice(s)[1]).exists():
            inputs += ["-i", wav]
            graph.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,acompressor=threshold=0.1:ratio=2:attack=15:release=150,"
                         f"aecho=1:1:11|23:0.08|0.05,adelay={round((t + LEAD) * 1000)}:all=1[v{i}]")
            voices.append(f"[v{i}]")
            i += 1
        if s.get("sound") and (wav := ad.sound(s)[1]).exists():
            inputs += ["-i", wav]
            graph.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{d:.3f},afade=in:d=0.1,afade=out:st={max(0, d - 0.3):.3f}:d=0.3,"
                         f"volume=-16dB,adelay={round(t * 1000)}:all=1[x{i}]")
            extras.append(f"[x{i}]")
            i += 1
        t += d
    parts = list(extras)
    if voices:
        graph.append(f"{''.join(voices)}amix=inputs={len(voices)}:normalize=0,apad,atrim=0:{total:.3f}[voice]")
    music = ad.music()[1]
    if p["music"]["on"] and music.exists():
        inputs += ["-stream_loop", "-1", "-i", music]
        graph.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume={p['music']['volume']}dB,"
                     f"afade=in:d=0.2,afade=out:st={max(0, total - 1.2):.3f}:d=1.2[m]")
        if voices:
            graph += ["[voice]asplit[voice2][key]", "[m][key]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[low]"]
            parts += ["[voice2]", "[low]"]
        else:
            parts.append("[m]")
    elif voices:
        parts.append("[voice]")
    if not parts:
        return ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"], [f"[{first_input}:a]atrim=0:{total:.3f}[a]"]
    graph.append(f"{''.join(parts)}amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    return inputs, graph


# ---------------------------------------------------------------- all together
def render(ctx):
    ad, ff = ctx.ad, Ffmpeg(ctx.cancelled)
    shots, durations = ad.project["shots"], lengths(ad)
    total = sum(durations)
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(segment, ad, s, d, ff) for s, d in zip(shots, durations)]
        for n, _ in enumerate(as_completed(jobs), 1):
            ctx.say(f"{n} of {len(shots)}")
        parts = [j.result() for j in jobs]
    work = ad.dir / "work"
    (work / "parts.txt").write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    (work / "text.ass").write_text(subtitles(ad, durations), encoding="utf-8-sig")
    inputs, graph = sound_graph(ad, durations, 1)
    ctx.say("final video")
    temp, video, cover = work / "_final.mp4", f"video_r{ctx.job['run']}.mp4", f"cover_r{ctx.job['run']}.jpg"
    log = ff(["-f", "concat", "-safe", "0", "-i", "parts.txt", *inputs, "-filter_complex", ";".join(["[0:v]ass=text.ass,blackdetect=d=0.5:pix_th=0.05[v]", *graph]),
              "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-r", FPS, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
              "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", temp.name], work)
    ff(["-ss", f"{min(total / 2, durations[0] * 0.7):.2f}", "-i", temp.name, "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3", "_cover.jpg"], work)
    check(temp, total, log, durations)
    os.replace(temp, ad.dir / video)
    os.replace(work / "_cover.jpg", ad.dir / cover)
    keep = {p.name for p in parts}
    for old in work.glob("*.mp4"):
        if old.name not in keep:
            old.unlink(missing_ok=True)
    ad.data.update(video=video, cover=cover, seconds_made=round(total, 1), sample=False)
    ad.commit()


def check(path, total, log, durations):
    """Free checks by code before the user sees the ad."""
    import av
    with av.open(str(path)) as f:
        if not f.streams.video or not f.streams.audio:
            raise RuntimeError("The video has no picture or no sound.")
        v = f.streams.video[0]
        if (v.width, v.height) != (W, H) or abs(f.duration / 1e6 - total) > 0.3:
            raise RuntimeError("The video has the wrong size or length.")
    end = total - durations[-1]                              # the end card is dark on purpose
    for m in re.finditer(r"black_start:([\d.]+)", log):
        if float(m.group(1)) < end - 0.5:
            raise RuntimeError(f"The picture is black at {m.group(1)} seconds.")


