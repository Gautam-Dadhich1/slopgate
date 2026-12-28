import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "skills/slopgate/scripts"))
from slopgate import check, parse_srt

ROOT = Path(__file__).parents[1]

def load(name):
    d = ROOT / "examples" / name
    return (d / "script.txt").read_text(), parse_srt((d / "captions.srt").read_text())

def test_bad_example_is_blocked():
    script, cues = load("bad")
    r = check(script, cues)
    assert r["verdict"] == "BLOCKED" and r["score"] < 80
    codes = {i["code"] for i in r["issues"]}
    assert {"HOOK_TOO_LONG", "CAPTION_LATE", "CAPTION_TOO_LONG"} <= codes

def test_good_example_passes():
    script, cues = load("good")
    r = check(script, cues)
    assert r["verdict"] == "PASS" and r["issues"] == []

def test_landscape_silent_video_is_blocked():
    r = check(video={"width": 1920, "height": 1080, "duration": 30, "has_audio": False})
    assert r["verdict"] == "BLOCKED"
