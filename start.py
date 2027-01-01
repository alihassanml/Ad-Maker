"""Starts the whole app: the website and the AI worker. Closing this window stops both, and every AI model.

When the code changes while the app is open, it updates itself: no need to close this window. It waits until nothing
is being made. A change in this file itself still needs a restart.

  double-click start.bat        or        .venv\\Scripts\\python.exe start.py
"""
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
PORT = int(os.environ.get("AD_PORT") or 3000)
URL = f"http://127.0.0.1:{PORT}"
BUILDS = (".next", ".next-b")                   # two folders: one serves while the other is built
WEB_CODE = (WEB / "app", WEB / "lib", WEB / "package.json", WEB / "next.config.mjs", WEB / "postcss.config.mjs")
SETTLE_S = 3                                    # wait until the files are quiet, an editor may save many in a row
sys.path.insert(0, str(ROOT / "worker"))
from gpu import die_together  # noqa: E402


def worker_code():
    """The files the worker reads once, when it starts. The runners are read again for every job."""
    return (*(ROOT / "worker").glob("*.py"), ROOT / "worker" / "schema.sql")


def stamp(places):
    """When each file last changed. Two equal stamps = nothing was changed, added or removed."""
    found = {}
    for place in places:
        for f in [place] if place.is_file() else place.rglob("*"):
            try:
                if f.is_file():
                    found[str(f)] = f.stat().st_mtime
            except OSError:
                pass                            # removed just now: the next look sees it
    return found


def built(folder):
    file = WEB / folder / "BUILD_ID"
    return file.stat().st_mtime if file.exists() else 0


def build(npm, folder):
    print("Building the website")
    for other in (*BUILDS, ".next/dev"):        # old type files of another folder would stop this build
        if other != folder:
            shutil.rmtree(WEB / other / "types", ignore_errors=True)
    return subprocess.run([npm, "run", "build"], cwd=WEB, env={**os.environ, "AD_DIST": folder}).returncode == 0


def site(node, folder):
    return subprocess.Popen([node, str(WEB / "node_modules" / "next" / "dist" / "bin" / "next"), "start", "-H", "127.0.0.1", "-p", str(PORT)],
                            cwd=WEB, env={**os.environ, "AD_DIST": folder})


def worker():
    return subprocess.Popen([sys.executable, str(ROOT / "worker" / "worker.py")], cwd=ROOT)


def stop(process):
    process.terminate()
    try:
        process.wait(15)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
    time.sleep(2)                               # Windows needs a moment to free the port and the worker's lock


def busy():
    """Is something being made or waiting? Then an update waits."""
    file = Path(os.environ.get("DATA_DIR") or ROOT / "data") / "queue.db"
    if not file.exists():
        return False
    try:
        db = sqlite3.connect(file, timeout=5)
        try:
            return bool(db.execute("select 1 from job where status in ('waiting','running') limit 1").fetchone())
        finally:
            db.close()
    except sqlite3.Error:
        return True


def broken(files):
    """A file saved half-way must not take the place of a working worker."""
    for f in files:
        if f.suffix == ".py":
            try:
                compile(f.read_bytes(), str(f), "exec")
            except (SyntaxError, OSError) as e:
                return f"{f.name}: {e}"
    return None


def answers(seconds=30):
    for _ in range(seconds * 2):
        try:
            urllib.request.urlopen(URL, timeout=2).close()
            return True
        except OSError:
            time.sleep(0.5)
    return False


def main():
    node, npm = shutil.which("node"), shutil.which("npm")
    if not node or not npm:
        raise SystemExit("Node.js is missing. Install it from https://nodejs.org and start again.")
    with socket.socket() as s:
        if s.connect_ex(("127.0.0.1", PORT)) == 0:
            webbrowser.open(URL)
            raise SystemExit(f"The app is already open, or another program uses port {PORT}.")
    together = die_together()                    # Windows closes everything together, also after a crash
    os.environ.setdefault("AI_MODELS", str(ROOT / "models"))
    os.environ.setdefault("HF_HOME", str(ROOT / "hf"))
    if not (WEB / "node_modules").exists():
        print("Installing the website, only the first time")
        if subprocess.run([npm, "install"], cwd=WEB).returncode:
            raise SystemExit("Installing the website did not work.")

    web_seen, worker_seen = stamp(WEB_CODE), stamp(worker_code())
    current = max(BUILDS, key=built)
    if built(current) < max(web_seen.values()):
        target = BUILDS[1 - BUILDS.index(current)] if built(current) else current
        if build(npm, target):
            current = target
        elif built(current):
            print("\nThe new code has an error (above). Using the last good version.\n")
        else:
            raise SystemExit("Building the website did not work.")
    parts = {"website": site(node, current), "AI worker": worker()}
    web_changed = worker_changed = 0.0           # when the last change was seen, 0 = nothing to do
    try:
        answers()
        print(f"\nThe app is open at {URL}\nKeep this window open. It updates itself when the code changes. "
              "Press Ctrl+C or close it to stop everything.\n")
        if "--no-browser" not in sys.argv:
            webbrowser.open(URL)
        while True:
            for name, p in parts.items():
                if p.poll() is not None:
                    raise SystemExit(f"The {name} stopped (code {p.returncode}). Start the app again.")
            time.sleep(1)
            if (now := stamp(WEB_CODE)) != web_seen:
                web_seen, web_changed = now, time.monotonic()
            if (now := stamp(worker_code())) != worker_seen:
                worker_seen, worker_changed = now, time.monotonic()
            if worker_changed and time.monotonic() - worker_changed > SETTLE_S and not busy():
                worker_changed = 0.0
                if error := broken(worker_code()):
                    print(f"\nThe worker was not updated. {error}\n")
                else:
                    print("\nThe worker code changed: starting it again")
                    stop(parts["AI worker"])
                    parts["AI worker"] = worker()
            if web_changed and time.monotonic() - web_changed > SETTLE_S and not busy():
                web_changed = 0.0
                target = BUILDS[1 - BUILDS.index(current)]
                print("\nThe website code changed: updating it")
                if build(npm, target):           # the old version serves while this runs
                    stop(parts["website"])
                    current, parts["website"] = target, site(node, target)
                    answers()
                    print("\nThe website is updated.\n")
                else:
                    print("\nThe new code has an error (above). The app keeps the last good version.\n")
    except KeyboardInterrupt:
        print("Closing")
    finally:
        for p in parts.values():
            p.terminate()
    return together


if __name__ == "__main__":
    main()
