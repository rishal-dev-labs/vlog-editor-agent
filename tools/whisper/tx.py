r"""Local speech-to-text with faster-whisper (large-v3 by default), word timestamps and a VAD speech map.

Usage (run hidden from an agent on Windows: CREATE_NO_WINDOW, stdin DEVNULL):
  <whisper env python> tx.py OUT.json [--lang hi] [--prompt "names, places"] [--prompt-file F]
                               [--en] [--model large-v3] [--cpu] FILE[@start-end] [FILE ...]

  FILE may be any video or audio. @start-end (seconds) transcribes only that part; output times stay in
  the file's own time. Existing keys in OUT.json are skipped, so re-runs only add new clips.
  --en adds an English translation pass (can loop on near-silent clips; leave it off unless needed).

Output, one key per file (+@range):
  {"dur": s, "lang": "hi", "vad": [[s, e], ...],
   "segments": [[s, e, text, [[ws, we, word], ...]], ...],
   "en": [[s, e, text], ...]}            # only with --en
Writes OUT.json.done when finished; progress in OUT.json.log.
"""
import argparse, glob, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# Make the pip-installed NVIDIA CUDA libraries (cublas, cudnn) visible on Windows and Linux.
for d in glob.glob(os.path.join(HERE, "env", "**", "site-packages", "nvidia", "*", "bin"), recursive=True) + \
         glob.glob(os.path.join(HERE, "env", "**", "site-packages", "nvidia", "*", "lib"), recursive=True):
    os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
    if hasattr(os, "add_dll_directory"):
        try: os.add_dll_directory(d)
        except OSError: pass

import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.vad import VadOptions, get_speech_timestamps

NO_WINDOW = 0x08000000 if os.name == "nt" else 0
SR = 16000


def load_audio(path, a=None, b=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if a is not None:
        cmd += ["-ss", str(a), "-t", str(b - a)]
    cmd += ["-i", path, "-vn", "-af", "highpass=f=100,lowpass=f=7000", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    out = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.decode(errors="replace")[:500])
    return np.frombuffer(out.stdout, np.float32)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--lang", default=None, help="spoken language code, e.g. hi, en (default: auto-detect)")
    ap.add_argument("--prompt", default="", help="names, places and topic words to spell right")
    ap.add_argument("--prompt-file", default=None)
    ap.add_argument("--en", action="store_true", help="add an English translation")
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--cpu", action="store_true", help="run on the CPU (slow)")
    a = ap.parse_args()
    prompt = open(a.prompt_file, encoding="utf-8").read().strip() if a.prompt_file else a.prompt

    log = open(a.out + ".log", "a", encoding="utf-8")
    out = json.load(open(a.out, encoding="utf-8")) if os.path.exists(a.out) else {}
    if a.cpu:
        model = WhisperModel(a.model, device="cpu", compute_type="int8")
    else:
        model = WhisperModel(a.model, device="cuda", compute_type="int8_float16")

    for spec in a.files:
        path, s0, s1 = spec, None, None
        if "@" in spec:
            path, r = spec.rsplit("@", 1)
            s0, s1 = (float(x) for x in r.split("-"))
        key = os.path.basename(path) + (f"@{s0}-{s1}" if s0 is not None else "")
        if key in out:
            continue
        x = load_audio(path, s0, s1)
        off = s0 or 0.0
        vad = [[round(v["start"] / SR + off, 2), round(v["end"] / SR + off, 2)]
               for v in get_speech_timestamps(x, VadOptions(min_silence_duration_ms=300, speech_pad_ms=100))]
        segs, info = model.transcribe(x, language=a.lang, beam_size=5, word_timestamps=True,
                                      condition_on_previous_text=False, initial_prompt=prompt or None, vad_filter=True)
        rec = {"dur": round(len(x) / SR, 2), "lang": info.language, "vad": vad,
               "segments": [[round(s.start + off, 2), round(s.end + off, 2), s.text.strip(),
                             [[round(w.start + off, 2), round(w.end + off, 2), w.word] for w in (s.words or [])]]
                            for s in segs]}
        if a.en:
            tr, _ = model.transcribe(x, language=a.lang, task="translate", beam_size=5, vad_filter=True)
            rec["en"] = [[round(s.start + off, 2), round(s.end + off, 2), s.text.strip()] for s in tr]
        out[key] = rec
        json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)
        log.write(key + "\n"); log.flush()
    open(a.out + ".done", "w").write("ok")


if __name__ == "__main__":
    sys.exit(main())
