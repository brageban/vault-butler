"""UserPromptSubmit hook: any new message (typed or spoken, "stop" included) ends speech at once.
Sets the stop flag that `bin/speak_reply.py` polls while playing."""
import os, tempfile

open(os.path.join(tempfile.gettempdir(), "vault-voice-stop"), "w").close()
