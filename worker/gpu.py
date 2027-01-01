"""Only one model may use the GPU. This file starts a model, stops it, and waits until its memory is free."""
import ctypes
import os
import socket
import subprocess
import threading
import time
import urllib.error
import urllib.request

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class GpuBusy(Exception):
    """Not enough free GPU memory, or the port is in use."""


def free_mb():
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True, timeout=20, check=True, creationflags=NO_WINDOW).stdout
    return int(out.splitlines()[0])


def _windows():
    from ctypes import wintypes as w
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = w.HANDLE
    k.CreateJobObjectW.argtypes = [w.LPVOID, w.LPCWSTR]
    k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD]
    k.QueryInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD, w.LPVOID]
    k.GetCurrentProcess.restype = w.HANDLE
    k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    k.TerminateJobObject.argtypes = [w.HANDLE, w.UINT]
    k.CloseHandle.argtypes = [w.HANDLE]
    return k


def _new_job(k):
    """A Windows job: every process in it, and everything those start, ends when its last handle is closed."""
    from ctypes import wintypes as w

    class Basic(ctypes.Structure):
        _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("LimitFlags", w.DWORD), ("c", ctypes.c_size_t),
                    ("d", ctypes.c_size_t), ("e", w.DWORD), ("f", ctypes.c_size_t), ("g", w.DWORD), ("h", w.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]

    job = k.CreateJobObjectW(None, None)
    info = Extended()
    info.basic.LimitFlags = 0x2000                      # KILL_ON_JOB_CLOSE
    if not (job and k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))):
        raise ctypes.WinError(ctypes.get_last_error())
    return job


def start_contained(command, creationflags=0, **more):
    """Popen in a job of its own. It is held still until it is in the job, so no child of it can ever slip out."""
    if os.name != "nt":
        return subprocess.Popen(command, **more)
    process = subprocess.Popen(command, creationflags=creationflags | 0x4, **more)       # CREATE_SUSPENDED
    try:
        k = _windows()
        job = _new_job(k)
        if not k.AssignProcessToJobObject(job, int(process._handle)):
            raise ctypes.WinError(ctypes.get_last_error())
        resume = ctypes.WinDLL("ntdll").NtResumeProcess
        resume.argtypes = [ctypes.c_void_p]
        resume(int(process._handle))
    except BaseException:
        process.kill()
        raise
    process.job = job
    return process


def kill_tree(process):
    """Ends a process and everything it started, then waits until all of it is really gone."""
    job = getattr(process, "job", None)
    if not job:
        if process.poll() is None:
            process.kill()
        process.wait(timeout=30)
        return

    class Accounting(ctypes.Structure):
        _fields_ = [("times", ctypes.c_int64 * 4), ("faults", ctypes.c_uint32), ("total", ctypes.c_uint32),
                    ("active", ctypes.c_uint32), ("ended", ctypes.c_uint32)]

    k, process.job = _windows(), None
    k.TerminateJobObject(job, 1)                        # also when the first process ended and left children behind
    process.wait(timeout=30)
    left, end = Accounting(), time.monotonic() + 30
    while k.QueryInformationJobObject(job, 1, ctypes.byref(left), ctypes.sizeof(left), None) and left.active and time.monotonic() < end:
        time.sleep(0.05)
    k.CloseHandle(job)


def die_together():
    """Windows: if this program closes or crashes, Windows also ends everything it started."""
    if os.name != "nt":
        return None
    k = _windows()
    job = _new_job(k)
    if not k.AssignProcessToJobObject(job, k.GetCurrentProcess()):
        raise ctypes.WinError(ctypes.get_last_error())
    return job                                          # keep it open as long as the program lives


class Gpu:
    def __init__(self, free=free_mb, wait_s=30, say=print):
        self.free, self.wait_s, self.say = free, wait_s, say
        self.model = None
        self.process = None
        self.lock = threading.RLock()

    @property
    def loaded(self):
        """Name of the server model that is ready now, or None."""
        ok = self.model and self.model.kind == "server" and self.process and self.process.poll() is None
        return self.model.name if ok else None

    def _launch(self, model, command, log):
        """Stop the old model, wait for free memory, start the new process."""
        self.stop()
        end = time.monotonic() + self.wait_s
        while (have := self.free()) < model.needs_mb:
            if time.monotonic() > end:
                raise GpuBusy(f"{model.name} needs {model.needs_mb} MB of free GPU memory, but only {have} MB is free. "
                              "Close other programs that use the GPU.")
            time.sleep(0.5)
        self.say(f"[gpu] start {model.name} ({have} MB free)")
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
        with self.lock:
            self.process = start_contained(command, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                           env=env, creationflags=NO_WINDOW)
            self.model = model
        return self.process

    def serve(self, model, log, cancelled):
        """Make sure a server model is running. Does nothing if it is already loaded."""
        if cancelled.is_set():
            raise RuntimeError("Cancelled")
        if self.loaded == model.name:
            return
        with socket.socket() as s:
            s.settimeout(1)
            if self.model is not model and s.connect_ex(("127.0.0.1", model.port)) == 0:
                raise GpuBusy(f"Port {model.port} is used by another program. Close it and try again.")
        process = self._launch(model, model.command, log)
        end = time.monotonic() + model.start_timeout_s
        while True:
            if cancelled.is_set():
                raise RuntimeError("Stopped while the model was starting.")
            if process.poll() is not None:
                raise RuntimeError(f"{model.name} closed while starting (code {process.returncode}). See the log.")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{model.port}/health", timeout=2) as r:
                    if r.status == 200:
                        return
            except (urllib.error.URLError, OSError):
                pass
            if time.monotonic() > end:
                self.stop()
                raise RuntimeError(f"{model.name} did not start in {model.start_timeout_s} seconds.")
            time.sleep(0.3)

    def run(self, model, extra, log):
        """Run a command model until it ends. All its memory is free after this."""
        process = self._launch(model, [*model.command, *extra], log)
        code = process.wait()
        self.stop()
        if code != 0:
            raise RuntimeError(f"{model.name} stopped with code {code}. See the log.")

    def stop(self):
        with self.lock:
            process, model, self.process, self.model = self.process, self.model, None, None
        if process:
            kill_tree(process)
            self.say(f"[gpu] stopped {model.name}")
