"""All models in one place: how to start each one, and how much GPU memory it needs.

kind "code"    : no AI model
kind "server"  : stays loaded while more jobs for it wait (Qwen in llama.cpp)
kind "command" : one process per job. When it ends, Windows gives back all its memory
"""
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = Path(os.environ.get("AI_MODELS") or ROOT / "models")
RUNNERS = Path(__file__).resolve().parent / "runners"
QWEN_PORT = 8090        # not 8080, so a server you started by hand is never touched
QWEN9_PORT = 8091       # its own port, so changing from one Qwen to the other works
QWEN_CONTEXT = 12288    # room for long picture descriptions and for thinking


@dataclass(frozen=True)
class Model:
    name: str
    kind: str
    needs_mb: int       # free GPU memory needed before it may start
    timeout_s: int      # one job may not take longer than this
    command: list = field(default_factory=list)
    port: int = 0
    start_timeout_s: int = 120


def real_models():
    def runner(name, needs_mb, timeout_s):
        return Model(name, "command", needs_mb, timeout_s, [sys.executable, str(RUNNERS / f"{name}_run.py")])

    def qwen(name, needs_mb, port, folder, file):
        return Model(name, "server", needs_mb, 900, port=port, command=[
            str(ROOT / "llama" / "llama-server.exe"), "-m", str(MODELS / folder / file),
            "-ngl", "99", "-c", str(QWEN_CONTEXT), "-np", "1", "--host", "127.0.0.1", "--port", str(port), "--jinja"])

    return {m.name: m for m in [
        Model("code", "code", 0, 1800),
        qwen("qwen", 4000, QWEN_PORT, "Qwen3.5-4B-GGUF", "Qwen3.5-4B-Q4_K_M.gguf"),
        qwen("qwen9", 5500, QWEN9_PORT, "Qwen3.5-9B-GGUF", "Qwen3.5-9B-IQ4_XS.gguf"),
        runner("zimage", 5500, 3600),
        runner("voice", 3500, 1200),
        runner("music", 4500, 1800),
        runner("whisper", 2500, 1200),
        # Wan is slow. Its jobs exist only if the owner turns on "AI video" for a shot.
        runner("wan", 6000, 6 * 3600),
    ]}
