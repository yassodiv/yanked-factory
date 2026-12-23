"""One acted line from Gemini text to speech (needs GEMINI_API_KEY in the user's environment variables).

Usage: python gemini_voice.py check                              is the key there and accepted? lists the voices (no speech made)
       python gemini_voice.py <voice> <out.wav> <style> <text>   one line
Text may hold tags: <shout> <whispers> <laugh> <sigh> <gasp> <sob> <short pause>. Every line is kept in jobs\\_voices, so the
same line is never asked for twice. The text goes to Google; on the free tier Google may use and read it.
"""
import base64
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("GEMINI_BASE", "https://generativelanguage.googleapis.com/v1beta")
MODEL = "gemini-3.8-flash-tts"
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "jobs", "_voices")


def api_key():
    k = os.environ.get("GEMINI_API_KEY")
    if not k and os.name == "nt":  # set after this program was started
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k = winreg.QueryValueEx(h, "GEMINI_API_KEY")[0]
        except OSError:
            k = None
    if not k or not k.strip():
        raise SystemExit("No GEMINI_API_KEY in the environment variables")
    return k.strip()


def call(path, body=None, tries=4):
    data = json.dumps(body).encode() if body is not None else None
    for n in range(tries):
        req = urllib.request.Request(f"{BASE}/{path}", data, {"x-goog-api-key": api_key(), "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            text = e.read().decode("utf-8", "replace")[:600]
            if e.code not in (429, 500, 503) or n == tries - 1:
                raise RuntimeError(f"Gemini answered {e.code}: {text}") from None
            time.sleep(min(65, float(e.headers.get("Retry-After") or 0) or 15 * (n + 1)))


def kept(*key):
    return os.path.join(CACHE, hashlib.sha256(json.dumps([MODEL, *key]).encode()).hexdigest()[:16] + ".wav")


def ask(parts, speech_config, path):
    r = call("interactions", {"model": MODEL, "input": [{"type": "user_input", "content": parts}], "response_format": {"type": "audio"},
                              "generation_config": {"speech_config": speech_config}})
    found = [c["data"] for s in r.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "audio"]
    wav = base64.b64decode(found[-1]) if found else b""
    if wav[:4] != b"RIFF":
        raise RuntimeError(f"No sound came back for: {parts[0]['text'][:60]}")
    os.makedirs(CACHE, exist_ok=True)
    with open(path + ".part", "wb") as fh:
        fh.write(wav)
    os.replace(path + ".part", path)
    return path


def speak(text, voice, style="", take=1):
    """-> path of a wav file (24 kHz mono)"""
    path = kept(voice, style, text, take)
    if os.path.exists(path):
        return path
    part = {"type": "text", "text": text}
    if style:
        part["annotations"] = [{"type": "speech_metadata", "style": style}]
    return ask([part], [{"voice": voice}], path)


def speak_many(turns, take=1):
    """[(speaker, voice, style, text)] of one or two speakers in ONE request (the free tier allows 10 requests a day, new ones
    from midnight Pacific). The take is cut into its lines, each kept where speak() looks for it. -> [paths]"""
    paths = [kept(v, st, t, take) for _, v, st, t in turns]
    if all(os.path.exists(p) for p in paths):
        return paths
    from render import SR, write_wav
    from split_take import load_audio, split
    from words import word_times
    voices = {who: v for who, v, _, _ in turns}
    if len(voices) > 2:
        raise ValueError("Gemini takes two speakers at most in one request")
    whole = kept("many", [list(t) for t in turns], take)
    if not os.path.exists(whole):
        two = len(voices) == 2
        parts = [{"type": "text", "text": t, "annotations": [{"type": "speech_metadata", **({"speaker": who} if two else {}), "style": st}]} for who, _, st, t in turns]
        ask(parts, {"speakers": [{"speaker": w, "voice": v} for w, v in voices.items()]} if two else [{"voice": turns[0][1]}], whole)
    said = [re.sub(r"<[^>]*>", " ", t).split() for *_, t in turns]
    sound = load_audio(whole)
    words = word_times(sound, SR, " ".join(w for line in said for w in line))
    for path, clip in zip(paths, split(sound, SR, words, [len(x) for x in said])):
        write_wav(path, clip)
    return paths


def main():
    if sys.argv[1:] == ["check"]:
        sys.stdout.reconfigure(encoding="utf-8")
        token, voices = "", []
        while True:  # the list comes in pages
            r = call("voices?type=prebuilt&page_size=100" + (f"&page_token={token}" if token else ""))
            voices += r.get("voices", [])
            token = urllib.parse.quote(r.get("next_page_token") or r.get("nextPageToken") or "")
            if not token:
                break
        for v in voices:
            print(v.get("id"), "|", v.get("display_name"), "|", v.get("gender"), "|", v.get("pitch"), "|", (v.get("description") or "")[:90])
        return
    voice, out, style, text = sys.argv[1:5]
    import shutil
    shutil.copy(speak(text, voice, style), out)
    print(out)


if __name__ == "__main__":
    main()
