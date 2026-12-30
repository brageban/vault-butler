"""Push-to-talk for the vault agent (local, no API).

Hold F9 (or --key), speak, release: the audio goes to the air-gapped Whisper container `stt`
(C:/src/local-llm/stt), and the text is pasted into the focused window (the Claude chat box) with a
leading 🎙 and sent with Enter. `bin/speak_reply.py` then reads the reply aloud, because the message
was spoken (talk -> talk back, write -> write back).

Run: bin/ptt.cmd   (venv: %LOCALAPPDATA%/vault-voice/ptt-venv; packages pinned in bin/ptt-requirements.txt)
Options: --key F9  --no-enter (paste only, review before sending)  --record-key F10 (meeting recorder, bin/record.py)
"""
import argparse, os, sys, threading, time, uuid, wave, winsound

import keyboard, numpy as np, pyperclip, sounddevice as sd

STT_IO = r"C:\src\local-llm\stt\io"
MARK = "\U0001F399"
RATE = 16000
STOP_FLAG = os.path.join(__import__("tempfile").gettempdir(), "vault-voice-stop")  # read by bin/speak_reply.py


def transcribe(audio):
    base = os.path.join(STT_IO, uuid.uuid4().hex)
    with wave.open(base + ".tmp", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(audio.tobytes())
    os.replace(base + ".tmp", base + ".wav")
    for _ in range(600):                      # up to 60 s
        for ext in (".txt", ".err"):
            if os.path.exists(base + ext):
                text = open(base + ext, encoding="utf-8").read().strip()
                os.remove(base + ext)
                return text if ext == ".txt" else None
        time.sleep(0.1)
    return None                                # container not running


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", default="F9")
    ap.add_argument("--no-enter", action="store_true")
    ap.add_argument("--record-key", default="F10")
    a = ap.parse_args()
    if not os.path.isdir(STT_IO):
        sys.exit(f"{STT_IO} missing: start the stt container (docker compose up -d in C:/src/local-llm/stt)")

    chunks, rec = [], {"on": False}
    lock = threading.Lock()

    def cb(data, frames, t, status):
        if rec["on"]:
            chunks.append(data.copy())

    stream = sd.InputStream(samplerate=RATE, channels=1, dtype="int16", callback=cb)
    stream.start()

    def press(_):
        if not rec["on"]:
            open(STOP_FLAG, "w").close()       # talking over the agent stops its speech at once
            chunks.clear(); rec["on"] = True
            winsound.Beep(880, 60)

    def release(_):
        if not rec["on"]:
            return
        rec["on"] = False
        winsound.Beep(660, 60)
        audio = np.concatenate(chunks) if chunks else np.zeros(0, np.int16)
        if len(audio) < RATE * 0.4:            # shorter than 0.4 s: ignore
            return
        threading.Thread(target=send, args=(audio,), daemon=True).start()

    def send(audio):
        with lock:
            text = transcribe(audio)
            if not text:
                print("  (nothing recognised or stt not running)"); winsound.Beep(300, 200); return
            print(f"  {MARK} {text}")
            old = pyperclip.paste()
            pyperclip.copy(f"{MARK} {text}")
            keyboard.send("ctrl+v")
            time.sleep(0.15)
            if not a.no_enter:
                keyboard.send("enter")
            time.sleep(0.3)
            pyperclip.copy(old)

    keyboard.on_press_key(a.key, press, suppress=True)
    keyboard.on_release_key(a.key, release, suppress=True)
    record = os.path.join(os.path.dirname(os.path.abspath(__file__)), "record.py")
    keyboard.add_hotkey(a.record_key, lambda: __import__("subprocess").Popen([sys.executable, "-I", record, "toggle"]),
                        suppress=True)
    print(f"Push-to-talk ready: click into the Claude chat box, hold {a.key} and speak. "
          f"{a.record_key} starts/stops a meeting recording. Ctrl+C to quit.")
    keyboard.wait()


if __name__ == "__main__":
    main()
