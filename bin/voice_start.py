"""Start voice at session start (SessionStart hook, async). Only while `.claude/voice-on` exists.

1. Starts Docker Desktop if its engine is not running, and waits for it (up to 3 min).
2. `docker compose up -d` for the air-gapped containers `tts` (Kokoro) and `stt` (Whisper).
3. Opens push-to-talk (`bin/ptt.cmd`) in its own minimised window, unless it is already running.
Log: %TEMP%/vault-voice-start.log
"""
import os, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAG = os.path.join(ROOT, ".claude", "voice-on")
DOCKER_DESKTOP = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "DockerDesktop", "Docker Desktop.exe")
COMPOSE = [r"C:\src\local-llm\tts\compose.yaml", r"C:\src\local-llm\stt\compose.yaml"]
LOG = os.path.join(tempfile.gettempdir(), "vault-voice-start.log")
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def log(msg):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def run(cmd, timeout=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=NOWIN)
    except Exception as e:
        log(f"{cmd[0]}: {e}")
        return None


def docker_up():
    r = run(["docker", "info", "--format", "{{.ServerVersion}}"], 20)
    return r is not None and r.returncode == 0


def ptt_running():
    ps = "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -like '*ptt.py*' } | Measure-Object | % Count"
    r = run(["powershell", "-NoProfile", "-Command", ps], 30)
    return r is not None and r.stdout.strip() not in ("", "0")


def main():
    if not os.path.exists(FLAG):
        return
    if not docker_up():
        if not os.path.exists(DOCKER_DESKTOP):
            log(f"Docker Desktop not found at {DOCKER_DESKTOP}")
            return
        log("starting Docker Desktop")
        subprocess.Popen([DOCKER_DESKTOP], creationflags=NOWIN)
        for _ in range(36):
            time.sleep(5)
            if docker_up():
                break
        else:
            log("Docker engine not up after 3 min")
            return
    for f in COMPOSE:
        r = run(["docker", "compose", "-f", f, "up", "-d"], 120)
        log(f"compose {f}: " + ("ok" if r and r.returncode == 0 else (r.stderr.strip() if r else "failed")))
    if ptt_running():
        log("push-to-talk already running")
    else:
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 7  # SW_SHOWMINNOACTIVE: minimised, keeps focus in the chat
        subprocess.Popen(["cmd", "/c", "title Push-to-talk && " + os.path.join(ROOT, "bin", "ptt.cmd")],
                         creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=si)
        log("push-to-talk started")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        log(f"error: {e}")
    sys.exit(0)
