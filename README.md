# SlopGate

**Your AI agent will happily post slop. SlopGate stops it.**

A pre-publish quality gate for AI-made YouTube Shorts, Instagram Reels and TikToks — one installable agent skill plus a zero-dependency checker. It measures the finished video, captions and script, scores them out of 100, and **blocks** anything below the bar with a specific fix for every failure.

```text
$ python3 skills/slopgate/scripts/slopgate.py --script examples/bad/script.txt --srt examples/bad/captions.srt

SlopGate: 20/100 — BLOCKED

[BLOCK] HOOK_TOO_LONG: Hook is 40 words; viewers decide before it lands.
       Fix: Rewrite line 1 to <=12 words naming the subject and the stakes.
[BLOCK] CAPTION_LATE: First caption starts at 2.00s.
       Fix: Voice and caption must start on frame 1 (<=0.4s).
...
```

The same gate on `examples/good/` scores **100/100 — PASS**.

## Why

Every faceless-channel tool promises "topic in, viral video out." Almost none of them check the result. The failures are always the same: a 40-word hook, captions that start two seconds late, text flashing faster than anyone can read, a slideshow with no voice, a landscape export. SlopGate is the checker that argues back before you spend a post on it.

## Install as an agent skill

Works with Claude Code, Codex, Cursor, Gemini CLI and any agent that reads the open Agent Skills format (`SKILL.md`).

```bash
git clone https://github.com/Gautam-Dadhich1/slopgate.git
cp -r slopgate/skills/slopgate ~/.claude/skills/
```

Then ask your agent: *"Run SlopGate on final.mp4 before posting."* The skill forces a fix loop — run, fix blocks, re-run, check a contact sheet — and forbids calling a blocked video final.

## Use the checker directly

No dependencies. Python 3.9+. `ffprobe` is used for video checks when present and skipped cleanly when not.

```bash
python3 skills/slopgate/scripts/slopgate.py \
  --video final.mp4 --srt captions.srt --script script.txt \
  --title "Karna knew the curse. He fought anyway."
```

Add `--json` for CI. Exit code `1` when blocked, so it drops straight into a render pipeline or GitHub Action.

## What it checks

| Check | Bar |
|---|---|
| Hook length | First line <= 12 words |
| Hook tension | Number, contradiction, or direct address |
| Caption start | First cue <= 0.4s (frame 1) |
| Caption speed | <= 22 chars/sec, <= 7 words/cue, held >= 0.6s |
| Caption gaps | No gap over 1.2s |
| Speech pace | 130-165 words per minute |
| Format | 9:16, >= 720px wide, real audio, 12-75s |
| Title | Promise inside 60 characters |

Every failure comes with the fix, not just a score.

## Honest limits

SlopGate measures timing, text and format. It cannot see a melted hand, a frozen frame or a boring story — the skill makes your agent inspect a contact sheet for that. A pass means *postable*, not *viral*. Anyone who promises you viral is selling something.

## Roadmap

- Loudness check (-14 LUFS) and silence detection via ffmpeg
- Safe-zone overlay generator for Shorts / Reels / TikTok
- Reference comparison: score your cut against a reference video's pacing
- Hindi / Hinglish caption rules (Devanagari reading speed differs — help wanted)

## License

MIT. Use it, fork it, ship better videos.
