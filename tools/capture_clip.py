"""Record reference clips and option screenshots of a game window (MODLOG "Reference capture list").

Uses universal-modder's `um.win` (gfxcapture video + game-only audio). Same tool and settings for the
reference game and for every later FNV recording: 60 fps, fixed window size.

Usage (PYTHONPATH must contain D:\\Projects\\universal-modder):
    python capture_clip.py rec   <out_base> <seconds> [--exe X.exe] [--wait 300]
        waits until the game window is in front, beeps, records <seconds>, beeps twice.
        Video by desktop duplication of the client area (see DdaRecorder), audio from the game only.
        Writes <out_base>.mkv, .audio.raw, .json, .gpu.csv; `um video mux` turns them into an mp4.
    python capture_clip.py shots <out_dir> <minutes> [--exe X.exe] [--every 2]
        while the game window is in front, saves a PNG every <every> s, skipping frames that look
        like the previous one.
    python capture_clip.py check <video>
        size, fps, frame count, and how many frames exactly repeat the one before (a repeat means
        the capture got no new frame in that 1/60 s).

Cap the game at 60 fps for takes (display at 60 Hz plus the game's VSync): uncapped at 100% GPU,
desktop duplication still missed about 5% of frames (runs of 1-2) in a 12 s test.
"""
import argparse
import ctypes
import json
import subprocess
import sys
import threading
import time
import winsound
from pathlib import Path

import numpy as np
from PIL import Image

from um.win import Drive, Recorder, ffmpeg_win, pid_of, ps_exe, shot, text_utf8, tool_path

DEFAULT_EXE = "mafiadefinitiveedition.exe"


def unix_ms() -> float:
    """The PC's clock as unix milliseconds, read as NVCombat 25 reads it for its clock lines
    (GetSystemTimePreciseAsFileTime; time.time() is coarser on older Pythons)."""
    ft = ctypes.c_ulonglong()
    ctypes.windll.kernel32.GetSystemTimePreciseAsFileTime(ctypes.byref(ft))
    return (ft.value - 116444736000000000) / 10000.0


def watch_first_bytes(mkv: Path, out: Path, t_start: float, limit: float = 10.0):
    """F3, version 25 (docs/feature-plan.md, F3, "Version 25, the design", item 6): writes <base>.clock.json
    with the PC time when ffmpeg was started and when the first bytes reached the file. ffmpeg writes the
    file once its encoder has the first frame, so the second time is that frame's capture plus the encoder's
    delay: the first frame was taken at or before it."""
    first = None
    end = time.perf_counter() + limit
    while time.perf_counter() < end:
        try:
            if mkv.stat().st_size > 0:
                first = unix_ms()
                break
        except OSError:
            pass
        time.sleep(0.002)
    out.write_text(json.dumps({"ffmpeg_start_unix_ms": round(t_start, 1),
                               "first_bytes_unix_ms": round(first, 1) if first else None,
                               "poll_ms": 2}) + "\n", encoding="utf-8")


WANT_SIZE = (1600, 900)


class DdaRecorder(Recorder):
    """um's Recorder with the video taken by desktop duplication (ffmpeg ddagrab) of the window's client
    area instead of window capture (gfxcapture).

    Why (measured 2026-11-22, Mafia: DE uncapped at 100% GPU, in front): gfxcapture -> hwdownload -> CPU
    colour conversion kept only 347 frames of a 12 s take (5.8 s of video) and froze up to 4 s in M01;
    ddagrab -> NVENC (frames stay on the GPU) kept all 720 frames. The window must be in front and
    nothing may cover it (the cursor is not drawn). Audio is um's game-only loopback, unchanged.
    Colour: NVENC converts BGRA to YUV itself; the file is not tagged BT.709 like um's recordings.
    """

    def __init__(self, rect, **kw):
        super().__init__(**kw)
        self.rect = rect

    def start(self):
        ff = ffmpeg_win()
        x, y, w, h = self.rect
        t_audio = time.time()
        if self.audio_on:
            pid = self.pid or pid_of(self.exe)
            self.audio = subprocess.Popen([ps_exe(), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                                           tool_path("ProcLoopback.ps1"), "-TargetPid", str(pid),
                                           "-Out", self.base + ".audio.raw"],
                                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                          **text_utf8())
            self.header = json.loads(self.audio.stdout.readline() or "{}")
            t_audio = time.time()
        self.t_video = time.time()
        self.log = Path(self.base + ".ffmpeg.log")
        mkv, clock = Path(self.base + ".mkv"), Path(self.base + ".clock.json")
        for stale in (mkv, clock):
            stale.unlink(missing_ok=True)
        t_start = unix_ms()
        src = (f"ddagrab=output_idx=0:framerate={self.fps}:offset_x={x}:offset_y={y}"
               f":video_size={w}x{h}:draw_mouse=0")
        self.video = subprocess.Popen([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src,
                                       "-c:v", "h264_nvenc", "-preset", "p4", "-cq", str(self.cq),
                                       "-flush_packets", "1", self.base + ".mkv"],
                                      stdin=subprocess.PIPE, stderr=open(self.log, "w"))
        threading.Thread(target=watch_first_bytes, args=(mkv, clock, t_start), daemon=True).start()
        self.t_audio = t_audio
        return self


def proc_name(exe: str) -> str:
    return exe[:-4] if exe.lower().endswith(".exe") else exe


def in_front(d: Drive, proc: str) -> bool:
    return d.cmd("fg").lower() == proc.lower()


def cmd_rec(a):
    proc = proc_name(a.exe)
    d = Drive(proc)
    r = d.rect()
    if r is None:
        sys.exit(f"no window for {proc}")
    print("client rect", r, flush=True)
    if (r[2], r[3]) != WANT_SIZE:
        print(f"WARNING: client size {r[2]}x{r[3]}, wanted {WANT_SIZE[0]}x{WANT_SIZE[1]}", flush=True)
    print(f"waiting up to {a.wait} s for {proc} to be in front", flush=True)
    end = time.time() + a.wait
    while not in_front(d, proc):
        if time.time() > end:
            sys.exit("game window never came to the front; nothing recorded")
        time.sleep(0.25)
    d.close()
    # GPU load during the take, to tell a starved capture from a slow game (2026-11-22: an uncapped
    # game at 100% GPU in front left gfxcapture frames frozen for up to 4 s)
    gpu_log = open(a.out_base + ".gpu.csv", "w")
    gpu = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,utilization.gpu,utilization.encoder",
                            "--format=csv", "-lms", "500"], stdout=gpu_log)
    r = Drive(proc).rect()  # read again: the window may have moved while waiting
    rec = DdaRecorder(r, exe=a.exe, out=a.out_base, fps=60).start()
    set_priority(rec.video.pid, ABOVE_NORMAL)
    winsound.Beep(880, 250)
    print("recording started", time.strftime("%H:%M:%S"), flush=True)
    stop_at = time.time() + a.seconds
    while time.time() < stop_at and not (a.stop_file and Path(a.stop_file).exists()):
        time.sleep(0.2)
    meta = rec.stop()
    gpu.terminate()
    gpu_log.close()
    winsound.Beep(660, 200)
    winsound.Beep(660, 200)
    print("recording stopped", time.strftime("%H:%M:%S"), json.dumps(meta), flush=True)


ABOVE_NORMAL = 0x8000


def set_priority(pid: int, cls: int):
    import ctypes
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x0200, False, pid)  # PROCESS_SET_INFORMATION
    ok = h and k.SetPriorityClass(h, cls)
    if h:
        k.CloseHandle(h)
    print("ffmpeg priority", "raised" if ok else "unchanged", flush=True)


def small_gray(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L").resize((160, 90)), dtype=np.int16)


def cmd_shots(a):
    proc = proc_name(a.exe)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    d = Drive(proc)
    end = time.time() + a.minutes * 60
    prev, n, kept = None, 0, 0
    while time.time() < end:
        if not in_front(d, proc):
            time.sleep(0.5)
            continue
        p = out / f"shot_{n:03d}.png"
        try:
            shot(str(p), exe=a.exe, timeout=10)
        except SystemExit:
            time.sleep(1)
            continue
        cur = small_gray(p)
        if prev is not None and np.abs(cur - prev).mean() < 1.5:
            p.unlink()
        else:
            kept += 1
            n += 1
            prev = cur
            print("kept", p.name, time.strftime("%H:%M:%S"), flush=True)
        time.sleep(a.every)
    d.close()
    print(f"done, {kept} screenshots in {out}")


def probe(video: str) -> dict:
    ff = ffmpeg_win()
    ffprobe = str(Path(ff).with_name("ffprobe.exe"))
    r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                        "stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames:format=duration",
                        "-of", "json", video], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    s["duration"] = float(j["format"]["duration"])
    return s


def cmd_check(a):
    s = probe(a.video)
    print("probe", json.dumps(s))
    ff = ffmpeg_win()
    w, h = 160, 90
    # Read in blocks of frames: a whole 15-minute take at once took several GB and was killed for low memory
    # (sitting 1, 2026-12-17).
    proc = subprocess.Popen([ff, "-v", "error", "-i", a.video, "-vf", f"scale={w}:{h},format=gray",
                             "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    fsize, block = w * h, 600
    parts, prev, n = [], None, 0
    while True:
        raw = proc.stdout.read(fsize * block)
        if not raw:
            break
        frames = np.frombuffer(raw[:len(raw) // fsize * fsize], dtype=np.uint8).reshape(-1, h, w).astype(np.int16)
        n += len(frames)
        if prev is not None:
            frames = np.concatenate([prev, frames])
        # A frame the capture did not get is filled in by the fps filter as an exact copy, which decodes
        # identical. A still scene still differs a little from frame to frame, so only diff == 0 counts.
        if len(frames) > 1:
            parts.append(np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2)) == 0)
        prev = frames[-1:]
    if proc.wait() != 0:
        raise subprocess.CalledProcessError(proc.returncode, ff)
    repeat = np.concatenate(parts) if parts else np.zeros(0, dtype=bool)
    frames = range(n)
    run = longest = 0
    for r in repeat:
        run = run + 1 if r else 0
        longest = max(longest, run)
    print(f"frames {len(frames)}, exact repeats of the previous frame {int(repeat.sum())} "
          f"({100 * repeat.mean():.1f}%), longest run {longest}")
    # per second: how many of the 60 frames are new
    per_s = [int((~repeat[i:i + 60]).sum()) for i in range(0, len(repeat), 60)]
    print("new frames per second:", per_s)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("rec")
    r.add_argument("out_base")
    r.add_argument("seconds", type=float)
    r.add_argument("--exe", default=DEFAULT_EXE)
    r.add_argument("--wait", type=float, default=300)
    r.add_argument("--stop-file", default=None, help="stop before <seconds> when this file exists (F3 step 8 watcher)")
    s = sub.add_parser("shots")
    s.add_argument("out_dir")
    s.add_argument("minutes", type=float)
    s.add_argument("--exe", default=DEFAULT_EXE)
    s.add_argument("--every", type=float, default=2)
    c = sub.add_parser("check")
    c.add_argument("video")
    a = p.parse_args()
    {"rec": cmd_rec, "shots": cmd_shots, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
