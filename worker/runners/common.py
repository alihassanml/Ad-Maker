"""Shared by all runners. A runner loads one model, makes every item in the job, and closes."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
MODELS = Path(os.environ.get("AI_MODELS") or ROOT / "models")
os.environ.setdefault("HF_HOME", str(ROOT / "hf"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("NEUTTS_TELEMETRY", "0")
sys.path.insert(0, str(ROOT))          # so we can use run_zimage.py and run_wan.py


def items():
    """The items that are not finished yet. After a restart, finished files are not made again."""
    todo = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["items"]
    return [i for i in todo if not Path(i["out"]).exists()]


def progress(n, total):
    print(f"\nPROGRESS {n} of {total}", flush=True)


def finish(item, write):
    """write(temp_path) makes the file. Only a complete file gets its real name."""
    out = Path(item["out"])
    temp = out.with_name(f"_{out.stem}{out.suffix}")
    write(temp)
    os.replace(temp, out)
