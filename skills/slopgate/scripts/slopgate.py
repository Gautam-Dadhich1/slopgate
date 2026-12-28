#!/usr/bin/env python3
"""SlopGate: a pre-publish quality gate for AI-made vertical shorts.

Stdlib only. ffprobe/ffmpeg are used when present, never required for
script/caption checks. Exit 0 = pass, 1 = blocked, 2 = bad input.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

def parse_ts(s):
    h,m,rest=s.strip().split(":"); sec,ms=rest.split(",")
    return int(h)*3600+int(m)*60+int(sec)+int(ms)/1000

def parse_srt(text):
    cues=[]
    for block in re.split(r"\n\s*\n", text.strip()):
        lines=[l.strip() for l in block.splitlines() if l.strip()]
        t=[l for l in lines if "-->" in l]
        if not t: continue
        a,b=t[0].split("-->")
        body=" ".join(l for l in lines if "-->" not in l and not l.isdigit())
        body=re.sub(r"<[^>]+>","",body)
        cues.append({"start":parse_ts(a),"end":parse_ts(b),"text":body})
    return cues

def probe(path):
    if not shutil.which("ffprobe"): return None
    r=subprocess.run(["ffprobe","-v","quiet","-print_format","json",
        "-show_format","-show_streams",str(path)],capture_output=True,text=True)
    if r.returncode: return None
    d=json.loads(r.stdout); v=next((s for s in d["streams"] if s["codec_type"]=="video"),{})
    a=next((s for s in d["streams"] if s["codec_type"]=="audio"),{})
    return {"width":v.get("width"),"height":v.get("height"),
            "duration":float(d["format"].get("duration",0)),
            "has_audio":bool(a),"fps":eval(v.get("avg_frame_rate","0/1")) if "/" in str(v.get("avg_frame_rate")) else 0}

def check(script="", cues=None, video=None, title=""):
    cues=cues or []; issues=[]; score=100
    def fail(code,msg,penalty,fix):
        nonlocal score; score-=penalty
        issues.append({"code":code,"severity":"block" if penalty>=15 else "warn","message":msg,"fix":fix})
    words=script.split()
    if script:
        first=re.split(r"[.!?]",script.strip())[0]
        if len(first.split())>12:
            fail("HOOK_TOO_LONG",f"Hook is {len(first.split())} words; viewers decide before it lands.",15,
                 "Rewrite line 1 to <=12 words naming the subject and the stakes.")
        if not re.search(r"\b(you|why|how|never|secret|wrong|stop|nobody|first|last|\d+)\b",first,re.I):
            fail("HOOK_NO_TENSION","Hook has no tension word, number, or direct address.",10,
                 "Add a number, a contradiction, or a direct 'you' — without inventing a fact.")
        wpm=None
        if video and video.get("duration"):
            wpm=len(words)/(video["duration"]/60)
            if wpm>175: fail("SPEECH_TOO_FAST",f"Script runs ~{wpm:.0f} wpm.",15,"Cut words or slow the voice; target 130-165 wpm.")
            if wpm<105: fail("SPEECH_TOO_SLOW",f"Script runs ~{wpm:.0f} wpm; dead air kills retention.",10,"Tighten pauses; target 130-165 wpm.")
    if cues:
        if cues[0]["start"]>0.4:
            fail("CAPTION_LATE",f"First caption starts at {cues[0]['start']:.2f}s.",15,"Voice and caption must start on frame 1 (<=0.4s).")
        for i,c in enumerate(cues,1):
            dur=max(c["end"]-c["start"],0.01); cps=len(c["text"])/dur; n=len(c["text"].split())
            if cps>22: fail("CAPTION_TOO_FAST",f"Cue {i} is {cps:.0f} chars/sec: '{c['text'][:48]}'",10,"Split it; keep <=22 chars/sec.")
            if n>7: fail("CAPTION_TOO_LONG",f"Cue {i} has {n} words on screen at once.",10,"Max 7 words per cue, one idea per line.")
            if dur<0.6: fail("CAPTION_FLASH",f"Cue {i} flashes for {dur:.2f}s.",10,"Hold every cue at least 0.6s.")
        gaps=[cues[i+1]["start"]-cues[i]["end"] for i in range(len(cues)-1)]
        if gaps and max(gaps)>1.2:
            fail("CAPTION_GAP",f"Longest caption gap is {max(gaps):.1f}s.",10,"No silent, caption-less stretch over 1.2s.")
    if video:
        w,h,d=video.get("width"),video.get("height"),video.get("duration",0)
        if w and h and abs(w/h-9/16)>0.02:
            fail("NOT_VERTICAL",f"Video is {w}x{h}, not 9:16.",20,"Export 1080x1920.")
        if w and w<720: fail("LOW_RES",f"Width is {w}px.",10,"Export at least 720px wide; 1080 preferred.")
        if d and not (12<=d<=75): fail("DURATION",f"Duration is {d:.1f}s.",10,"Most faceless shorts land at 25-60s; justify anything outside 12-75s.")
        if not video.get("has_audio"): fail("NO_AUDIO","No audio stream found.",20,"A silent short is a slideshow. Add voice first, then cut picture to it.")
    if title and len(title)>60:
        fail("TITLE_TOO_LONG",f"Title is {len(title)} characters.",5,"Keep the searchable promise inside 60 characters.")
    score=max(score,0)
    return {"score":score,"verdict":"PASS" if score>=80 and not any(i["severity"]=="block" for i in issues) else "BLOCKED",
            "issues":issues}

def main():
    p=argparse.ArgumentParser(description="Block AI slop before it posts.")
    p.add_argument("--video"); p.add_argument("--srt"); p.add_argument("--script"); p.add_argument("--title",default="")
    p.add_argument("--json",action="store_true"); a=p.parse_args()
    if not any([a.video,a.srt,a.script]): p.error("give at least one of --video, --srt, --script")
    script=Path(a.script).read_text(encoding="utf-8") if a.script else ""
    cues=parse_srt(Path(a.srt).read_text(encoding="utf-8")) if a.srt else []
    video=probe(a.video) if a.video else None
    if a.video and video is None: print("warning: ffprobe unavailable or unreadable video; skipping video checks",file=sys.stderr)
    r=check(script,cues,video,a.title)
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"\nSlopGate: {r['score']}/100 — {r['verdict']}\n")
        for i in r["issues"]: print(f"[{i['severity'].upper()}] {i['code']}: {i['message']}\n       Fix: {i['fix']}")
        if not r["issues"]: print("No issues found. Ship it.")
    return 0 if r["verdict"]=="PASS" else 1

if __name__=="__main__": sys.exit(main())
