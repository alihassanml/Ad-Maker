import json
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from gpu import Gpu, GpuBusy  # noqa: E402
from models import Model  # noqa: E402
from steps import BadInput, make  # noqa: E402
from worker import Worker, only_one_worker  # noqa: E402

FAKE = str(HERE / "fake_model.py")
SORT = {"qwen": 10, "zimage": 20, "wan": 50}


def ask(ctx):
    ctx.gpu.serve(ctx.model, ctx.log, ctx.cancelled)


def draw(ctx):
    if not ctx.data.get("names"):
        raise BadInput("Nothing to draw.")
    make(ctx, [{"out": str(ctx.ad.dir / "assets" / n)} for n in ctx.data["names"]])


def port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def alive(trace):
    ps = subprocess.run(["powershell", "-NoProfile", "-Command",
                         "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | % CommandLine"],
                        capture_output=True, text=True).stdout
    return sum("fake_model.py" in l and trace.name in l for l in ps.splitlines())


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.dir = Path(self.tmp.name)
        self.trace = self.dir / f"trace{port()}.txt"
        self.trace.touch()
        self.free = 8000
        p = port()
        cmd = lambda mode, name, *a: [sys.executable, FAKE, mode, name, str(self.trace), *a]
        self.models = {
            "qwen": Model("qwen", "server", 4000, 30, port=p, command=cmd("server", "qwen", str(p))),
            "zimage": Model("zimage", "command", 5500, 30, command=cmd("ok", "zimage")),
            "wan": Model("wan", "command", 6000, 30, command=cmd("ok", "wan")),
        }
        self.w = self.make()

    def make(self):
        return Worker(self.dir / "data", self.dir / "ads", self.models,
                      Gpu(free=lambda: self.free, wait_s=0.5, say=lambda *_: None), {"qwen": ask, "zimage": draw, "wan": draw}, check_s=0.2)

    def swap(self, mode, **kw):
        m = self.models["zimage"]
        self.models["zimage"] = Model("zimage", "command", 5500, kw.get("timeout", 30),
                                      command=[sys.executable, FAKE, mode, "zimage", str(self.trace)])

    def tearDown(self):
        self.w.gpu.stop()
        self.w.jobs.close()
        self.tmp.cleanup()

    def add(self, ad, model, data=None):
        folder = self.dir / "ads" / ad
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "ad.json").write_text("{}")
        return self.w.jobs.add(ad, 1, model, model, SORT[model], {"names": ["a.png", "b.png"]} if data is None else data)

    def status(self, i):
        return self.w.jobs.get(i)["status"]

    def starts(self):
        return [n for n, e, _ in map(json.loads, self.trace.read_text().splitlines()) if e == "start"]


class Tests(Base):
    def test_order_grouping_and_no_overlap(self):
        a, b = self.add("ad1", "zimage"), self.add("ad1", "qwen")
        c, d = self.add("ad2", "zimage"), self.add("ad2", "qwen")
        self.w.loop(once=True)
        self.w = self.make()                    # the loop closes its queue at the end
        self.assertEqual([self.status(i) for i in (a, b, c, d)], ["done"] * 4)
        self.assertEqual(self.starts(), ["qwen", "zimage", "zimage"])      # Qwen loaded once for both ads
        self.assertEqual(alive(self.trace), 0)
        self.assertTrue((self.dir / "ads/ad1/assets/b.png").exists())

    def test_old_model_is_gone_before_next_starts(self):
        seen = []
        self.w.gpu.free = lambda: (seen.append(alive(self.trace)), 8000)[1]
        self.add("ad1", "qwen"); self.add("ad1", "zimage")
        while self.w.run_one():
            pass
        self.assertEqual(seen, [0, 0])

    def test_fails_after_two_tries_and_cancels_later_steps(self):
        self.swap("fail")
        i, later = self.add("ad1", "zimage"), self.add("ad1", "wan")
        self.w.run_one(); self.assertEqual(self.status(i), "waiting")
        self.w.run_one(); self.assertEqual(self.status(i), "failed")
        self.assertEqual(self.status(later), "cancelled")

    def test_low_memory_gives_clear_error(self):
        self.free = 1000
        i = self.add("ad1", "zimage"); self.w.run_one()
        self.assertIn("only 1000 MB is free", self.w.jobs.get(i)["error"])
        self.assertEqual(self.starts(), [])

    def test_cancel_stops_model_and_its_children(self):
        self.swap("slow"); i = self.add("ad1", "zimage")
        t = threading.Timer(2, lambda: self._cancel()); t.start()
        self.w.run_one(); t.join()
        self.assertEqual(self.status(i), "cancelled")
        self.assertEqual(alive(self.trace), 0)

    def _cancel(self):
        from jobs import Jobs
        j = Jobs(self.dir / "data/queue.db"); j.cancel_ad("ad1"); j.close()

    def test_cancel_while_a_model_is_starting(self):
        self.swap("slow"); i = self.add("ad1", "zimage")
        self.w.gpu.free = lambda: (time.sleep(1), 8000)[1]      # the cancel arrives before the process exists
        t = threading.Timer(0.3, self._cancel); t.start()
        began = time.monotonic(); self.w.run_one(); t.join()
        self.assertEqual(self.status(i), "cancelled")
        self.assertLess(time.monotonic() - began, 15)
        self.assertEqual(alive(self.trace), 0)

    def test_nothing_is_queued_after_stop(self):
        self.add("ad1", "qwen"); self._cancel()
        self.assertIsNone(self.add("ad1", "zimage"))

    def test_timeout(self):
        self.swap("slow", timeout=1); i = self.add("ad1", "zimage"); self.w.run_one()
        self.assertIn("longer than 1 seconds", self.w.jobs.get(i)["error"])
        self.assertEqual(alive(self.trace), 0)

    def test_bad_input_is_not_tried_again(self):
        i = self.add("ad1", "zimage", {}); self.w.run_one()
        self.assertEqual(self.status(i), "failed")

    def test_double_click_makes_one_job(self):
        self.assertEqual(self.add("ad1", "qwen"), self.add("ad1", "qwen"))

    def test_restart_continues_the_job(self):
        i = self.add("ad1", "qwen"); self.w.jobs.take(["qwen"])
        self.w.jobs.close(); self.w = self.make()
        self.w.loop(once=True); self.w = self.make()
        self.assertEqual(self.status(i), "done")

    def test_foreign_program_on_port_is_left_alone(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", self.models["qwen"].port)); s.listen()
            i = self.add("ad1", "qwen"); self.w.run_one()
        self.assertIn("used by another program", self.w.jobs.get(i)["error"])

    def test_second_worker_is_refused(self):
        lock = only_one_worker(self.dir / "data")
        r = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, r'{HERE.parent}')\nfrom pathlib import Path\n"
                            f"from worker import only_one_worker\nonly_one_worker(Path(r'{self.dir / 'data'}'))"],
                           capture_output=True, text=True)
        lock.close()
        self.assertIn("already running", r.stderr)

    def test_models_die_if_worker_crashes(self):
        code = (f"import sys, os, time; sys.path.insert(0, r'{HERE.parent}')\nfrom gpu import die_together\nimport subprocess\n"
                f"j = die_together(); subprocess.Popen([sys.executable, r'{FAKE}', 'slow', 'x', r'{self.trace}'])\n"
                "time.sleep(2); os._exit(9)")
        subprocess.run([sys.executable, "-c", code], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.5)
        self.assertEqual(alive(self.trace), 0)


if __name__ == "__main__":
    unittest.main()
