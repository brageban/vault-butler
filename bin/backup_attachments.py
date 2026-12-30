"""Back up 99-Attachments/ to {NAME}'s OneDrive backup folder.

    python bin/backup_attachments.py

Attachments are not in Git, so this copy is their only backup. Copies new and changed files;
never deletes anything at the destination (a file deleted in the vault stays in the backup).
"""
import os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "99-Attachments")
DST = os.path.join(os.path.expanduser("~"), "OneDrive - {COMPANY} GmbH",
                   "{COMPANY} GmbH - dV_workspace", "98_Temporary_Data", "{NAME}_Bang", "vault-attachments")

copied = skipped = 0
for dirpath, _, files in os.walk(SRC):
    out = os.path.join(DST, os.path.relpath(dirpath, SRC))
    os.makedirs(out, exist_ok=True)
    for f in files:
        s, d = os.path.join(dirpath, f), os.path.join(out, f)
        if os.path.exists(d) and os.path.getsize(d) == os.path.getsize(s) and os.path.getmtime(d) >= os.path.getmtime(s):
            skipped += 1
            continue
        shutil.copy2(s, d)
        copied += 1
print(f"backup: {copied} copied, {skipped} unchanged -> {DST}")
