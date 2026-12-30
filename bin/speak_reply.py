"""Stop hook: read the assistant's last reply aloud with a local voice (no API, no internet).

Engine: Kokoro (neural) in the air-gapped Docker container `tts` (C:/src/local-llm/tts, no network),
else the Windows voice (System.Speech). Never a native, networked install.

Talk -> talk back, write -> write back: only replies to spoken messages are read aloud.
A spoken message starts with VOICE_MARK, added by the push-to-talk tool. On only while `.claude/voice-on` exists.
Speaks the reply's first ~600 characters with markdown, links and code stripped.
Optional: put a voice name on the first line of `.claude/voice-on`: a Kokoro voice (e.g. "bf_emma", "af_heart",
"bm_george") or a Windows voice (e.g. "Microsoft Hazel Desktop", forces System.Speech).
Stop at once: playback ends as soon as STOP_FLAG appears. `bin/speak_stop.py` sets it on every
new message (UserPromptSubmit hook) and `bin/ptt.py` sets it when F9 is pressed. A message that is only "stop" gets no speech.
"""
import json, os, re, subprocess, sys, tempfile, time

TTS_IO = r"C:\src\local-llm\tts\io"   # exchange folder of the `tts` container
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAG = os.path.join(ROOT, ".claude", "voice-on")
MAX = 600
VOICE_MARK = "🎙"   # microphone emoji at the start of a message = it was spoken
STOP_FLAG = os.path.join(tempfile.gettempdir(), "vault-voice-stop")


def stopped():
    return os.path.exists(STOP_FLAG)


def play(wav):
    """Play a WAV, but end at once when STOP_FLAG appears."""
    import wave, winsound
    with wave.open(wav) as w:
        secs = w.getnframes() / w.getframerate()
    if stopped():
        return
    winsound.PlaySound(wav, winsound.SND_FILENAME | winsound.SND_ASYNC)
    end = time.time() + secs + 0.2
    while time.time() < end:
        if stopped():
            winsound.PlaySound(None, 0)
            return
        time.sleep(0.05)


def last_reply(path):
    """Return (reply text, text of the user message it answers)."""
    texts, asked = [], ""
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                e = json.loads(line)
            except ValueError:
                continue
            msg = e.get("message") or {}
            content = msg.get("content")
            if e.get("type") == "user":
                # a real user turn (not a tool result) starts a new reply
                if isinstance(content, str) or (isinstance(content, list) and any(
                        isinstance(c, dict) and c.get("type") == "text" for c in content)):
                    texts = []
                    asked = content if isinstance(content, str) else " ".join(
                        c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")
            elif e.get("type") == "assistant" and isinstance(content, list):
                texts += [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
    return "\n".join(t for t in texts if t.strip()), asked


def clean(t):
    t = re.sub(r"```.*?```", " ", t, flags=re.S)           # code blocks
    t = re.sub(r"`([^`]*)`", r"\1", t)                      # inline code
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)          # markdown links -> text
    t = re.sub(r"\[\[([^\]|]+\|)?([^\]]+)\]\]", r"\2", t)   # wikilinks -> text
    t = re.sub(r"^\s*\|.*\|\s*$", " ", t, flags=re.M)       # tables
    t = re.sub(r"[*_#>]+", "", t)
    t = re.sub(r"^\s*[-•]\s+", "", t, flags=re.M)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > MAX:
        cut = t.rfind(". ", 0, MAX)
        t = t[: cut + 1 if cut > 200 else MAX]
    return t


def kokoro(text, voice):
    """Speak with Kokoro in the air-gapped `tts` container ([[Local LLM]] rules); False if it is not running."""
    import uuid
    if not os.path.isdir(TTS_IO):
        return False
    base = os.path.join(TTS_IO, uuid.uuid4().hex)
    with open(base + ".tmp", "w", encoding="utf-8") as f:
        f.write(voice + "\n" + text)
    os.replace(base + ".tmp", base + ".txt")
    for _ in range(300):                      # up to 60 s
        if os.path.exists(base + ".wav"):
            time.sleep(0.1)
            play(base + ".wav")
            os.remove(base + ".wav")
            return True
        if os.path.exists(base + ".err"):
            os.remove(base + ".err")
            return False
        time.sleep(0.2)
    if os.path.exists(base + ".txt"):         # container not running
        os.remove(base + ".txt")
    return False


def windows_voice(text, voice):
    fd, tmp = tempfile.mkstemp(suffix=".txt")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    sel = f"$s.SelectVoice('{voice}');" if voice else ""
    ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
          f"{sel} $s.Speak([IO.File]::ReadAllText('{tmp}')); Remove-Item '{tmp}'")
    p = subprocess.Popen(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps])
    while p.poll() is None:
        if stopped():
            p.kill()
            return
        time.sleep(0.05)


def main():
    if not os.path.exists(FLAG):
        return 0
    data = json.load(sys.stdin)
    path = data.get("transcript_path")
    if not path or not os.path.exists(path):
        return 0
    reply, asked = last_reply(path)
    if not asked.lstrip().startswith(VOICE_MARK):
        return 0
    if re.sub(r"[^a-z]", "", asked.lower()) == "stop":
        return 0
    try:
        os.remove(STOP_FLAG)                   # set by the message this reply answers, not a new stop
    except OSError:
        pass
    opts = [l.strip() for l in open(FLAG, encoding="utf-8")]
    text = clean(reply)
    if not text:
        return 0
    voice = opts[0] if opts else ""
    if not voice.startswith("Microsoft") and kokoro(text, voice or "bf_emma"):
        return 0
    windows_voice(text, voice if voice.startswith("Microsoft") else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
