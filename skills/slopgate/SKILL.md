---
name: slopgate
description: Pre-publish quality gate for AI-made YouTube Shorts, Instagram Reels and TikToks. Use before exporting, uploading or posting any faceless or AI-generated vertical video, and whenever a script, SRT captions or rendered MP4 needs a pass/fail check for hook, caption speed, speech pace, aspect ratio and dead air. Blocks slop instead of applauding it.
---

# SlopGate

Your job is not to praise the video. Your job is to stop a weak one from posting.

## Run the gate

```bash
python3 scripts/slopgate.py --video final.mp4 --srt captions.srt --script script.txt --title "the title"
```

Any subset of `--video`, `--srt`, `--script` works. Add `--json` for machine-readable output.
Exit code `1` means **BLOCKED**. Do not upload, schedule or call it final while blocked.

## Fix loop

1. Run the gate on the actual final files, never on an earlier draft.
2. Fix every `block` issue first, then `warn` issues. Change the smallest thing that fixes the cause: rewrite the hook line, re-split the caption cue, re-cut to the voice. Never invent a fact to make a hook punchier.
3. Re-run the gate after each fix round. Report the score before and after.
4. Look at a contact sheet of the final MP4 yourself: the checker measures timing and format, it cannot see a frozen frame, a melted hand, or text sitting under the platform UI. Keep captions and faces out of the bottom 320px and right 120px of a 1080x1920 frame.
5. Only when the gate passes and the contact sheet is clean, hand over the MP4, SRT, title and description together.

## Rules the gate enforces

- Hook: first line <= 12 words, with tension (number, contradiction, or direct address).
- Voice and captions start on frame 1 (first cue <= 0.4s); no caption gap over 1.2s.
- Captions: <= 7 words per cue, <= 22 chars/sec, held at least 0.6s.
- Speech pace 130-165 words per minute.
- 9:16, at least 720px wide, real audio stream, 12-75s unless justified.
- Title promise inside 60 characters.

## Honesty

A passing score means the video is *postable*, not that it will go viral. Say so.
If a check cannot run (for example ffprobe is missing), say which checks were skipped.
