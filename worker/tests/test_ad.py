"""Makes complete ads with stand-in models and checks the result: files, timing, changes, undo."""
import http.server
import json
import socket
import sys
import tempfile
import threading
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import brain  # noqa: E402
import timeline  # noqa: E402
import website  # noqa: E402
from edit import video_seconds  # noqa: E402
from fake_ai import fake_models  # noqa: E402
from gpu import Gpu  # noqa: E402
from PIL import Image  # noqa: E402
from store import Ad  # noqa: E402
from worker import Worker  # noqa: E402


def port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.dir = Path(self.tmp.name)
        self.w = Worker(self.dir / "data", self.dir / "ads", fake_models(port()), Gpu(free=lambda: 8000, say=lambda *_: None), check_s=0.3)
        self.n = 0

    def tearDown(self):
        self.w.gpu.stop()
        self.w.jobs.close()
        self.tmp.cleanup()

    def new(self, photo=False, **more):
        d = self.dir / "ads" / "ad1"
        d.mkdir(parents=True)
        if photo:
            Image.new("RGB", (900, 1200), (200, 60, 40)).save(d / "photo.jpg")
        (d / "ad.json").write_text(json.dumps({"id": "ad1", "title": "Slow Drop", "input": "Slow Drop", "details": "Made for 18 hours. $4.50",
                                               "language": "en", "seconds": 15, "photo": "photo.jpg" if photo else None, **more}), encoding="utf-8")
        return self.go("start", "code")

    def go(self, step, model, data=None):
        self.n += 1
        self.w.jobs.add("ad1", self.n, step, model, 0, data)
        while self.w.run_one():
            pass
        rows = self.w.jobs.db.execute("select * from job where run = ?", (self.n,)).fetchall()
        self.assertEqual([(r["step"], r["error"]) for r in rows if r["status"] != "done"], [])
        self.assertEqual([(r["step"], r["error"]) for r in rows if r["error"]], [])
        return [r["step"] for r in sorted(rows, key=lambda r: (r["sort"], r["id"]))]

    def change(self, *changes):
        return self.go("change", "code", {"changes": [dict(zip(("op", "shot", "value"), c)) for c in changes]})

    @property
    def ad(self):
        return Ad(self.dir / "ads", "ad1")


class FullAd(Base):
    def test_photo_ad_then_changes_and_undo(self):
        steps = self.new(photo=True)
        self.assertEqual(steps, ["start", "brand", "ideas", "script", "pictures", "voice", "music", "captions", "edit"])
        ad = self.ad
        p = ad.project
        self.assertEqual([s["kind"] for s in p["shots"]], ["scene", "scene", "scene", "photo", "end"])
        self.assertEqual(p["shots"][1]["text"], "")                         # "50% off" was invented, so it is gone
        self.assertEqual(p["shots"][3]["text"], "18 hours")                 # this number is in the facts
        self.assertEqual(p["end"]["price"], "$4.50")
        self.assertEqual(p["shots"][1]["scene"], "Close-up. drop number 1 held by a woman. The person: A woman in her thirties, green coat. dark wood bar. soft from the left.")
        self.assertNotIn("The person", p["shots"][0]["scene"])               # only shots with a person get the description
        self.assertEqual(len({i["lane"] for i in ad["ideas"]}), 3)
        self.assertAlmostEqual(video_seconds(ad.dir / ad["video"]), sum(timeline.lengths(ad)), delta=0.1)
        self.assertTrue((ad.dir / ad["cover"]).exists())
        first = ad["video"]

        self.assertEqual(self.change(("price", 0, "$3.90"), ("text", 1, "Slow {down}")), ["change", "edit"])      # no AI model runs
        self.assertNotEqual(self.ad["video"], first)
        self.assertEqual(self.change(("voice", 1, "The city runs.")), ["change", "voice", "captions", "edit"])
        self.assertEqual(self.change(("new_picture", 2, "")), ["change", "pictures", "edit"])
        self.assertEqual(self.change(("undo", 0, "")), ["change"])
        self.assertEqual(self.ad["version"], 3)
        self.change(("undo", 0, "")); self.change(("undo", 0, ""))
        self.assertEqual((self.ad["video"], self.ad.project["end"]["price"]), (first, "$4.50"))
        # move, remove and chat
        ids = [s["id"] for s in self.ad.project["shots"]]
        self.change(("move", 1, "3"), ("remove", 1, ""))
        self.assertEqual([s["id"] for s in self.ad.project["shots"]], [ids[2], ids[0], ids[3], "end"])
        self.assertEqual(self.go("chat", "qwen", {"say": "change the button"}), ["chat", "change", "edit"])
        self.assertEqual(self.ad.project["end"]["button"], "Try it")
        self.assertEqual(self.ad.project["end"]["price"], "$4.50")           # the AI's invented $99 was refused


class MusicOnly(Base):
    def test_no_voice_then_voice_again(self):
        steps = self.new(voiceOn=False)
        self.assertEqual(steps, ["start", "brand", "ideas", "script", "pictures", "music", "edit"])
        ad = self.ad
        self.assertAlmostEqual(video_seconds(ad.dir / ad["video"]), 15, delta=1.5)          # still about the chosen length
        self.assertNotIn(",Caption,,", (ad.dir / "work" / "text.ass").read_text(encoding="utf-8-sig"))
        self.assertEqual(self.change(("voice_on", 0, "yes")), ["change", "voice", "captions", "edit"])
        self.assertIn(",Caption,,", (ad.dir / "work" / "text.ass").read_text(encoding="utf-8-sig"))
        self.assertEqual(self.change(("voice_on", 0, "no")), ["change", "edit"])


class Talking(Base):
    def test_hi_does_not_make_an_ad(self):
        d = self.dir / "ads" / "ad1"
        d.mkdir(parents=True)
        (d / "ad.json").write_text(json.dumps({"id": "ad1", "title": "New ad", "input": "New ad", "details": "", "chat": True,
                                               "started": False, "language": "en", "seconds": 15}), encoding="utf-8")
        for said in ("hi", "what can you do?"):
            self.assertEqual(self.go("chat", "qwen", {"say": said}), ["chat"])
            self.assertFalse(self.ad["started"])
        self.assertIsNone(self.w.gpu.loaded and self.ad.get("project"))
        steps = self.go("chat", "qwen", {"say": "Slow Drop coffee, $4.50"})
        self.assertEqual(steps, ["chat", "brand", "ideas", "script", "pictures", "voice", "music", "captions", "edit"])
        self.assertEqual(self.ad["input"], "Slow Drop coffee, $4.50")
        self.assertNotIn("hi\n", self.ad["details"])
        video = self.ad["video"]
        self.assertEqual(self.go("chat", "qwen", {"say": "Hello!"}), ["chat"])       # saying hi never changes the ad
        self.assertEqual(self.ad["video"], video)
        # music and voice can each be switched off
        self.assertEqual(self.change(("music_on", 0, "no")), ["change", "edit"])
        self.assertEqual(self.change(("voice_on", 0, "no")), ["change", "edit"])
        self.assertFalse(self.ad.project["music"]["on"] or self.ad.speaks())


class Choices(Base):
    def test_label_captions_and_mood(self):
        self.new(captionsOn=False, mood="excited")
        ad = self.ad
        text = lambda: (self.ad.dir / "work" / "text.ass").read_text(encoding="utf-8-sig")
        self.assertEqual(ad.project["voice"]["style"], "excited")
        self.assertNotIn(",Caption,,", text())
        self.assertNotIn("AI-generated person", text())                  # off unless the user turns it on
        self.change(("ai_label", 0, "yes"), ("captions", 0, "yes"))
        self.assertIn("AI-generated person", text())
        self.assertIn(",Caption,,", text())
        self.assertEqual(self.change(("voice_style", 0, "calm")), ["change", "voice", "captions", "edit"])
        self.assertEqual((self.ad["mood"], self.ad.project["voice"]["style"]), ("calm", "calm"))
        self.assertEqual(brain.choose_voice("ur", "", "excited", "tinyvoca")["style"], "happy")
        self.assertEqual(brain.choose_voice("en", "", "excited", "audio8")["style"], "")


class Pictures(Base):
    def start_chat(self):
        d = self.dir / "ads" / "ad1"
        d.mkdir(parents=True)
        (d / "ad.json").write_text(json.dumps({"id": "ad1", "title": "New ad", "input": "New ad", "details": "", "chat": True,
                                               "started": False, "language": "en", "seconds": 15}), encoding="utf-8")

    def size(self, name):
        with Image.open(self.ad.dir / "assets" / name) as i:
            return i.size

    def test_picture_only_then_changed_then_a_video(self):
        self.start_chat()
        self.assertEqual(self.go("chat", "qwen", {"say": "a picture of a red cup", "make": "auto"}), ["chat", "prompt", "image"])
        ad = self.ad
        self.assertEqual((ad["kind"], ad["cover"], ad.get("video"), ad.get("project")), ("image", ad["images"][0], None, None))
        self.assertEqual(self.size(ad["images"][0]), (704, 1280))
        seed = ad["art"]["seed"]
        self.assertEqual(self.go("chat", "qwen", {"say": "make it square"}), ["chat", "prompt", "image"])
        ad = self.ad
        self.assertEqual((len(ad["images"]), ad["art"]["seed"], self.size(ad["cover"])), (2, seed, (1024, 1024)))
        self.assertEqual(self.go("chat", "qwen", {"say": "hi"}), ["chat"])
        steps = self.go("chat", "qwen", {"say": "Slow Drop coffee, $4.50", "make": "video"})
        self.assertEqual(steps[-1], "edit")
        self.assertIsNone(self.ad.get("kind"))
        self.assertTrue(self.ad["cover"].startswith("cover_r"))

    def test_size_and_quality(self):
        self.start_chat()
        self.go("chat", "qwen", {"say": "a cup", "make": "image", "imageSize": "wide", "imageQuality": "high"})
        self.assertEqual(self.size(self.ad["cover"]), (1920, 1088))
        self.go("chat", "qwen", {"say": "a cup", "make": "image", "imageSize": "portrait", "imageQuality": "fast"})
        self.assertEqual(self.size(self.ad["cover"]), (640, 800))
        self.go("chat", "qwen", {"say": "a square cup", "make": "image", "imageSize": "auto", "imageQuality": "standard"})
        self.assertEqual(self.size(self.ad["cover"]), (1024, 1024))

    def test_chosen_image_and_pictures_beside_a_video(self):
        self.start_chat()
        # "Image" chosen: words that would otherwise make an ad give a picture
        self.assertEqual(self.go("chat", "qwen", {"say": "Slow Drop coffee", "make": "image"}), ["chat", "prompt", "image"])
        self.go("chat", "qwen", {"say": "Slow Drop coffee, $4.50", "make": "video"})
        video, cover = self.ad["video"], self.ad["cover"]
        self.assertEqual(self.go("chat", "qwen", {"say": "our cup on a table", "make": "image"}), ["chat", "prompt", "image"])
        self.assertEqual(self.go("chat", "qwen", {"say": "send a picture of the cup", "make": "auto"}), ["chat", "prompt", "image"])
        self.assertEqual((self.ad["video"], self.ad["cover"], len(self.ad["images"])), (video, cover, 3))


class Urdu(Base):
    def test_urdu_ad_without_photo_with_ai_video(self):
        self.new(language="ur", aiLabel=True)
        steps = self.change(("ai_video", 1, "fast"))
        self.assertEqual(steps, ["change", "clips_plan", "clips", "edit"])
        text = (self.ad.dir / "work" / "text.ass").read_text(encoding="utf-8-sig")
        self.assertIn("سب کچھ تیز ہے", text)
        self.assertIn("AI-generated person", text)
        self.assertEqual(self.change(("captions", 0, "no"), ("music_on", 0, "no")), ["change", "clips_plan", "edit"])


class Small(unittest.TestCase):
    def test_beats_and_word_times(self):
        import numpy as np
        import soundfile as sf
        with tempfile.TemporaryDirectory() as d:
            t = np.arange(44100 * 20) / 44100
            b = (t - 0.2) % 0.6
            sf.write(f"{d}/m.wav", (0.6 * np.sin(2 * np.pi * 60 * b) * np.exp(-b * 18) * (t > 0.2)).astype("float32"), 44100)
            found = timeline.beats(f"{d}/m.wav")
            off = [min(abs(x - 0.2 - k * 0.6) for k in range(40)) for x in found]
            self.assertGreater(len(found), 25)
            self.assertLess(max(off), 0.06)
            sf.write(f"{d}/n.wav", np.zeros(44100 * 5, "float32"), 44100)
            self.assertEqual(timeline.beats(f"{d}/n.wav"), [])
        w = timeline.word_times("One two three four", [["one", 0.0, 0.3], ["tree", 0.8, 1], ["four", 1.5, 1.8]], 2.0)
        self.assertEqual((w[0][1], w[3][1]), (0.0, 1.5))
        self.assertTrue(0 < w[1][1] < w[2][1] < 1.5)

    def test_numbers(self):
        self.assertEqual(brain.numbers("۱۸ hours, $1,200.50."), {"18", "1200.50"})

    def test_website(self):
        page = b"""<html><head><title>Shop</title><meta name="description" content="Slow coffee"><script type="application/ld+json">
        {"@graph":[{"@type":"Product","name":"Cold Brew","image":["/b.png"],"offers":{"price":4.5,"priceCurrency":"USD"}}]}</script></head>
        <body><nav>Menu</nav><p>Made for 18 hours</p><script>var x=1</script></body></html>"""

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(302 if self.path == "/" else 200)
                self.send_header("Location", "/shop")
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(page)

            def log_message(self, *a):
                pass
        s = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{s.server_port}/"
        b = website.read_brand(url, check=lambda *_: "127.0.0.1")
        self.assertEqual((b["product"], b["price"], b["text"], b["about"]), ("Cold Brew", "USD 4.5", "Made for 18 hours", "Slow coffee"))
        self.assertTrue(b["image"].endswith("/b.png"))
        for private in (url, "http://localhost/", "http://192.168.1.1/", "file:///c:/x"):
            with self.assertRaises((ValueError, OSError)):
                website.read_brand(private) if private.startswith("http") else website.fetch(private, 10, "*")
        s.shutdown()
        s.server_close()


if __name__ == "__main__":
    unittest.main()
