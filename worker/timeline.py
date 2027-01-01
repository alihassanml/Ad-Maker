"""Timing. Code does this, never the LLM: shot lengths, cuts on the music, and when each caption shows."""
import difflib
import json
import re

import numpy as np
import soundfile as sf

FPS = 30
LEAD, TAIL = 0.15, 0.35                 # silence before and after each voice line
SHORTEST = {"scene": 2.2, "photo": 2.4, "end": 3.2}


def beats(path):
    """Finds the music beats from the drums and bass. An empty list means there is no clear beat."""
    from scipy.signal import butter, sosfilt
    y, sr = sf.read(str(path), dtype="float32", always_2d=True)
    y, hop = y.mean(axis=1), 512
    low = sosfilt(butter(4, 150, "low", fs=sr, output="sos"), y)
    n = len(low) // hop
    env = np.maximum(0, np.diff((low[:n * hop].reshape(n, hop) ** 2).sum(axis=1), prepend=0))
    if n < 50 or env.max() <= 0:
        return []
    best = (0.0, 0.0, 0.0)
    for bpm in np.arange(70, 141, 0.5):
        step = 60 / bpm * sr / hop
        for start in np.arange(0, step, 2):
            score = env[np.arange(start, n - 1, step).round().astype(int)].mean()
            if score > best[0]:
                best = (score, step, start)
    if best[0] < 3 * env.mean():
        return []
    return (np.arange(best[2], n, best[1]) * hop / sr).tolist()


def shortest(ad, shot):
    """The least a shot needs, without looking at the music."""
    voice, usual = 0.0, SHORTEST[shot["kind"]]
    if not ad.speaks():                  # no voice sets the pace, so the shots share the chosen length
        usual = max(usual, ad.get("seconds", 20) / len(ad.project["shots"]))
    elif shot["voice"] and (wav := ad.voice(shot)[1]).exists():
        voice = LEAD + sf.info(str(wav)).duration + TAIL
    first = 0.6 if shot is ad.project["shots"][0] else 0
    return max(voice, shot["seconds"] or usual - first, 0.8)


def clip_seconds(ad, shot):
    """Length for Wan: whole seconds with some room, so small timing changes never film the clip again."""
    return int(min(5, max(2, np.ceil(shortest(ad, shot) + 0.35))))


def lengths(ad):
    """Seconds of every shot: long enough for its voice line, then moved to the next beat if one is close."""
    out, t = [], 0.0
    m = ad.project["music"]
    grid = beats(ad.music()[1]) if m["on"] and ad.music()[1].exists() else []
    shots = ad.project["shots"]
    for i, s in enumerate(shots):
        d = shortest(ad, s)
        if i < len(shots) - 1:
            close = [b for b in grid if 0 <= b - (t + d) <= 0.35]
            d = close[0] - t if close else d
        d = max(1, round(d * FPS)) / FPS
        out.append(d)
        t += d
    return out


def word_times(text, heard, length):
    """Our script gives the words, Whisper gives the times. Without Whisper, time is shared by word length."""
    words = text.split()
    if not words:
        return []
    plain = lambda w: re.sub(r"[^\w]", "", w.lower())
    times = [None] * len(words)
    if heard:
        for a, b, n in difflib.SequenceMatcher(None, [plain(w) for w in words], [plain(h[0]) for h in heard], False).get_matching_blocks():
            for k in range(n):
                times[a + k] = float(heard[b + k][1])
    size = [len(w) + 2 for w in words]
    known = [(-1, 0.0)] + [(i, t) for i, t in enumerate(times) if t is not None] + [(len(words), length)]
    for (i, ti), (j, tj) in zip(known, known[1:]):
        first = max(i, 0)
        total = sum(size[first:j]) or 1
        run = 0
        for k in range(first, j):
            if times[k] is None:
                times[k] = ti + max(0.0, tj - ti) * run / total
            run += size[k]
    for k in range(1, len(times)):
        times[k] = max(times[k], times[k - 1])
    return list(zip(words, times))


def captions(ad, durations):
    """(start, end, words) for the whole ad. Short groups, so they are easy to read."""
    out, t = [], 0.0
    for s, d in zip(ad.project["shots"], durations):
        if ad.speaks() and s["voice"] and (wav := ad.voice(s)[1]).exists():
            file = ad.words(s)[1]
            heard = json.loads(file.read_text(encoding="utf-8")) if file.exists() else []
            times = word_times(s["voice"], heard, sf.info(str(wav)).duration)
            groups, now = [], []
            for w, at in times:
                if now and (len(now) == 4 or sum(len(x) + 1 for x, _ in now) + len(w) > 24 or now[-1][0][-1] in ".!?۔।؟,"):
                    groups.append(now)
                    now = []
                now.append((w, at))
            groups.append(now)
            for g, nxt in zip(groups, groups[1:] + [None]):
                end = t + LEAD + nxt[0][1] if nxt else t + d
                out.append((t + LEAD + g[0][1], min(end, t + d), " ".join(w for w, _ in g)))
        t += d
    return [c for c in out if c[1] - c[0] > 0.05]
