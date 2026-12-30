"""Voice on/off: creates or removes `.claude/voice-on` (spoken replies, auto-start at session start).
The voice name on line 1 is kept in `.claude/voice-off` while off. Beeps high for on, low for off."""
import os, winsound

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".claude")
ON, OFF = os.path.join(D, "voice-on"), os.path.join(D, "voice-off")
if os.path.exists(ON):
    os.replace(ON, OFF)
    winsound.Beep(500, 150)
else:
    if os.path.exists(OFF):
        os.replace(OFF, ON)
    else:
        open(ON, "w").write("bf_emma\n")
    winsound.Beep(1000, 150)
