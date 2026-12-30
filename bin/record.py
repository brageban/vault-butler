"""Meeting recorder: toggle on, toggle off, get a transcript (local, no API).

Records the default microphone AND what the laptop plays (WASAPI loopback of the default speaker, i.e.
the other people in a Teams/Zoom call), mixed to 16 kHz mono. On stop, the air-gapped Whisper container
`stt` transcribes it, the audio and transcript are saved in %LOCALAPPDATA%/vault-voice/recordings
(outside the vault and git), and an unprocessed line is added to today's vault log, so the next agent
session turns it into a meeting note (`meeting` skill).

Run:   bin/record.cmd            toggle (start if idle, stop if recording)
       F10 in bin/ptt.py, or the Record button in "00 Voice" (Shell commands plugin)
Chunks are written to disk as they arrive, so a crash loses nothing recorded before it.
"""
import datetime, os, subprocess, sys, tempfile, threading, time, uuid, wave, winsound

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC_DIR = os.path.join(os.environ["LOCALAPPDATA"], "vault-voice", "recordings")
STT_IO = r"C:\src\local-llm\stt\io"
PID = os.path.join(tempfile.gettempdir(), "vault-record.pid")
STOP = os.path.join(tempfile.gettempdir(), "vault-record.stop")
RATE, BLOCK = 16000, 1600            # 0.1 s blocks


def alive(pid):
    r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return str(pid) in r.stdout


def toggle():
    if os.path.exists(PID):
        try:
            pid = int(open(PID).read())
        except ValueError:
            pid = 0
        if pid and alive(pid):
            open(STOP, "w").close()
            return
        os.remove(PID)
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    subprocess.Popen([pyw if os.path.exists(pyw) else sys.executable, "-I", os.path.abspath(__file__), "run"],
                     creationflags=getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0))


def capture(device, raw_path, t0, stop, loopback):
    import numpy as np, soundcard as sc
    with open(raw_path, "wb") as f, device.recorder(samplerate=RATE, channels=1, blocksize=BLOCK) as r:
        while not stop.is_set():
            data = r.record(numframes=BLOCK)
            end = time.monotonic()
            pcm = (np.clip(data[:, 0] if data.ndim > 1 else data, -1, 1) * 32767).astype("<i2")
            offset = max(0, round((end - t0) * RATE) - len(pcm))   # place by wall clock: loopback is silent-gapped
            f.seek(offset * 2); f.write(pcm.tobytes())


def log_line(text):
    now = datetime.datetime.now()
    if os.environ.get("VAULT_RECORD_NOLOG"):                # tests: report beside the audio, not in the vault
        open(os.path.join(REC_DIR, "test-log.txt"), "a", encoding="utf-8").write(f"- {now:%H:%M} {text}\n")
        return
    path = os.path.join(ROOT, "00-Log", now.strftime("%Y-%m"), now.strftime("%Y-%m-%d") + "-log.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = open(path, encoding="utf-8").read().splitlines() if os.path.exists(path) else [f"# {now:%Y-%m-%d}", ""]
    i = next((k for k, l in enumerate(lines) if l.startswith("- ")), len(lines))
    lines.insert(i, f"- {now:%H:%M} {text}")
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def run():
    import numpy as np, soundcard as sc
    open(PID, "w").write(str(os.getpid()))
    if os.path.exists(STOP):
        os.remove(STOP)
    os.makedirs(REC_DIR, exist_ok=True)
    start = datetime.datetime.now()
    stem = os.path.join(REC_DIR, start.strftime("%Y-%m-%d %H%M"))
    spk = sc.get_microphone(sc.default_speaker().name, include_loopback=True)
    mic = sc.default_microphone()
    stop, t0 = threading.Event(), time.monotonic()
    threads = [threading.Thread(target=capture, args=(spk, stem + ".loop.raw", t0, stop, True), daemon=True),
               threading.Thread(target=capture, args=(mic, stem + ".mic.raw", t0, stop, False), daemon=True)]
    for t in threads:
        t.start()
    winsound.Beep(880, 80); winsound.Beep(1100, 80)
    while not os.path.exists(STOP):
        time.sleep(0.2)
    stop.set()
    for t in threads:
        t.join(timeout=3)
    os.remove(STOP); os.remove(PID)
    winsound.Beep(1100, 80); winsound.Beep(880, 80)
    end = datetime.datetime.now()

    parts = [np.fromfile(stem + s, dtype="<i2").astype(np.int32) for s in (".mic.raw", ".loop.raw")
             if os.path.exists(stem + s)]
    n = max(len(p) for p in parts)
    mix = np.zeros(n, np.int32)
    for p in parts:
        mix[:len(p)] += p
    mix = np.clip(mix, -32768, 32767).astype("<i2")
    with wave.open(stem + ".wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(mix.tobytes())
    for s in (".mic.raw", ".loop.raw"):
        if os.path.exists(stem + s):
            os.remove(stem + s)

    minutes = max(1, round(n / RATE / 60))
    span = f"{start:%H:%M}–{end:%H:%M} ({minutes} min)"
    base = os.path.join(STT_IO, uuid.uuid4().hex)
    with open(stem + ".wav", "rb") as a, open(base + ".tmp", "wb") as b:
        b.write(a.read())
    os.replace(base + ".tmp", base + ".wav")
    deadline = time.time() + max(3600, n / RATE * 2)       # CPU transcribes about 4x real time
    while time.time() < deadline:
        for ext in (".txt", ".err"):
            if os.path.exists(base + ext):
                text = open(base + ext, encoding="utf-8").read().strip()
                os.remove(base + ext)
                if ext == ".err":
                    log_line(f"Meeting recording {span}: transcription failed ({text}); audio {stem}.wav")
                    return
                open(stem + ".txt", "w", encoding="utf-8").write(text + "\n")
                log_line(f"Meeting recording {span}, transcript {stem}.txt (audio {stem}.wav)")
                winsound.Beep(990, 150)
                return
        time.sleep(1)
    log_line(f"Meeting recording {span}: no transcript (stt container not running?); audio {stem}.wav")


if __name__ == "__main__":
    run() if sys.argv[1:] == ["run"] else toggle()
