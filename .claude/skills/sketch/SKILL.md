---
name: sketch
description: File a photo of a hand drawing from {NAME}'s paper notebook. Saves it to attachments, transcribes dimensions and labels into searchable text, and links it to the relevant project, system or entry.
argument-hint: "[image path] [what it is]"
---

# Notebook sketch

Input: $ARGUMENTS (image path or attached image, plus optional context)

1. **Save** the image to `99-Attachments/sketches/YYYY-MM-DD <slug>.<ext>`. Never overwrite an existing file.
2. **Look at it carefully** and transcribe:
   - what it depicts (part, assembly, layout, schematic, plot, calculation)
   - every legible dimension, tolerance, label and annotation, with units
   - any calculation, written out step by step
   - anything illegible, marked `[illegible]`; never guess numbers
3. **Place it.** Embed `![[...]]` together with the transcription:
   - in the entry, project or system page it belongs to, under a *Sketches* heading, or
   - as a new `NOTE` when it stands alone (a concept or idea).
4. **Ask** at most one line, about what matters most: an unreadable key dimension, or which project it belongs to if that can't be inferred.
5. Log it as `- HH:MM [sketch] <context> → [[...]]`, then commit: `sketch: <slug>`.
