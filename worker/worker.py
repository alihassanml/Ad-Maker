"""The GPU worker: takes one job, runs one model, stops it, then takes the next job.

  .venv\\Scripts\\python.exe worker\\worker.py            keep running
  .venv\\Scripts\\python.exe worker\\worker.py --once     finish the waiting jobs, then close
"""
import argparse
import json
import os
import re
import threading
import time
from pathlib import Path

from gpu import Gpu, die_together
from jobs import Jobs
from models import ROOT, real_models
from steps import STEPS, BadInput, Ctx
from store import Ad

PROGRESS = re.compile(rb"^PROGRESS (\d+ of \d+)", re.M)
IDLE_UNLOAD_S = 60      # nothing to do: give the GPU memory back


def only_one_worker(data_dir):
    """A second worker would start a second model, so it is refused."""
    data_dir.mkdir(parents=True, exist_ok=True)
    f = open(data_dir / "worker.lock", "a+")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise SystemExit("The worker is already running.")
    return f


def tail(path):
    try:
        with open(path, "rb") as f:
            f.seek(max(0, os.path.getsize(path) - 20_000))
            return f.read()
    except OSError:
        return b""


class Worker:
    def __init__(self, data_dir, ads_dir, models=None, gpu=None, steps=None, check_s=1.0):
        self.data, self.ads = Path(data_dir), Path(ads_dir)
        self.jobs = Jobs(self.data / "queue.db")
        self.models = models or real_models()
        self.gpu = gpu or Gpu()
        self.steps = steps or STEPS
        self.check_s = check_s
        self.logs = self.data / "logs"
        self.logs.mkdir(parents=True, exist_ok=True)

    def _watch(self, job_id, limit_s, log_file, finished, stop, why):
        """Runs beside the job. Shows progress, and ends the model if the user cancels or the job takes too long."""
        jobs, end = Jobs(self.data / "queue.db"), time.monotonic() + limit_s
        try:
            while not finished.wait(self.check_s):
                jobs.alive()
                if found := PROGRESS.findall(tail(log_file)):
                    jobs.progress(job_id, found[-1].decode())
                if jobs.get(job_id)["status"] == "cancelled":
                    why.append("Cancelled")
                elif time.monotonic() > end:
                    why.append(f"Took longer than {limit_s} seconds")
                if why:
                    stop.set()
                    while True:                  # a model may only be starting now, so stop until the step has ended
                        self.gpu.stop()
                        if finished.wait(self.check_s):
                            return
        finally:
            jobs.close()

    def run_one(self):
        """Runs the next job. Returns False if nothing can run now."""
        job = self.jobs.take(list(self.models), self.gpu.loaded)
        if not job:
            return False
        model = self.models[job["model"]]
        print(f"[job {job['id']}] {job['step']} with {model.name}, try {job['tries']}")
        finished, stop, why = threading.Event(), threading.Event(), []
        log_file = self.logs / f"job_{job['id']}_try{job['tries']}.log"
        watcher = threading.Thread(target=self._watch, args=(job["id"], model.timeout_s, log_file, finished, stop, why))
        watcher.start()
        result = error = None
        retry = True
        try:
            with open(log_file, "wb") as log:
                ad = Ad(self.ads, job["ad_id"])
                result = self.steps[job["step"]](Ctx(self.gpu, model, self.jobs, job, json.loads(job["input"]), ad, log, stop, self.logs))
        except BadInput as e:
            error, retry = str(e), False
        except Exception as e:
            error = f"{e}" or type(e).__name__
        finally:
            finished.set()
            watcher.join()
        if error is None and not stop.is_set():
            self.jobs.done(job["id"], result)
            print(f"[job {job['id']}] done in {time.time() - job['started_at']:.0f}s")
        else:
            self.gpu.stop()                 # after any problem, start clean
            error = why[0] if why else error
            with open(log_file, "ab") as log:
                log.write(f"\nERROR: {error}\n".encode())
            self.jobs.fail(job["id"], error, retry)
            print(f"[job {job['id']}] problem: {error}")
        return True

    def loop(self, once=False):
        if n := self.jobs.rescue():
            print(f"{n} unfinished job found from last time")
        idle = time.monotonic()
        try:
            while True:
                if self.run_one():
                    idle = time.monotonic()
                    continue
                if once:
                    return
                self.jobs.alive()
                if self.gpu.loaded and time.monotonic() - idle > IDLE_UNLOAD_S:
                    self.gpu.stop()
                time.sleep(1)
        finally:
            self.gpu.stop()
            self.jobs.alive(0)              # tells the website that the worker is closed
            self.jobs.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    data = Path(os.environ.get("DATA_DIR") or ROOT / "data")
    lock, together = only_one_worker(data), die_together()
    print("Worker is ready. Press Ctrl+C to stop.")
    try:
        Worker(data, os.environ.get("ADS_DIR") or ROOT / "ads").loop(a.once)
    except KeyboardInterrupt:
        print("Worker stopped.")
