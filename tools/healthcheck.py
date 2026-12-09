"""Health check for the local vlog tools. Run with any Python 3.9+ (no extra packages needed).

  python healthcheck.py [--tools-dir DIR] [--json] [whisper thumbnails graphics comfyui ffmpeg gpu]

Exit code 0 = everything checked is OK, 1 = something is broken (the report says which install script fixes it).
"""
import argparse, json, os, shutil, subprocess, sys, urllib.request

NO_WINDOW = 0x08000000 if os.name == "nt" else 0
BIN = "Scripts" if os.name == "nt" else "bin"
EXE = ".exe" if os.name == "nt" else ""


def run(cmd, timeout=180):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)
        return p.returncode, (p.stdout + p.stderr).strip()
    except Exception as e:  # missing binary, timeout
        return 1, str(e)


def venv_py(d):
    return os.path.join(d, BIN, "python" + EXE)


def check_whisper(t):
    py = venv_py(os.path.join(t, "whisper", "env"))
    if not os.path.exists(py):
        return False, "whisper/env missing", "whisper/install" + (".bat" if os.name == "nt" else ".sh")
    code, out = run([py, "-c", "import faster_whisper,ctranslate2;print(faster_whisper.__version__,'cuda',ctranslate2.get_cuda_device_count())"])
    return code == 0, out.splitlines()[-1] if out else "", "whisper/install" + (".bat" if os.name == "nt" else ".sh")


def check_thumbnails(t):
    py = venv_py(os.path.join(t, "venv"))
    fix = "install" + (".bat" if os.name == "nt" else ".sh")
    if not os.path.exists(py):
        return False, "shared venv missing", fix
    missing = [f for f in ("thumbnails/yunet.onnx", "fonts/Montserrat.ttf") if not os.path.exists(os.path.join(t, f))]
    code, out = run([py, "-c", "import rembg,cv2,PIL,numpy;print('rembg',rembg.__version__ if hasattr(rembg,'__version__') else 'ok','opencv',cv2.__version__)"])
    ok = code == 0 and not missing
    return ok, (out.splitlines()[-1] if out else "") + (f"; missing {missing}" if missing else ""), fix if code else "download_assets.py"


def check_graphics(t):
    py = venv_py(os.path.join(t, "venv"))
    missing = [f for f in ("fonts/SpaceMono-Bold.ttf", "fonts/Inter.ttf") if not os.path.exists(os.path.join(t, f))]
    if not os.path.exists(py):
        return False, "shared venv missing", "install" + (".bat" if os.name == "nt" else ".sh")
    return not missing, "fonts ok" if not missing else f"missing {missing}", "download_assets.py"


def check_comfyui(t):
    root = os.path.join(t, "comfyui", "ComfyUI")
    fix = "comfyui/install" + (".bat" if os.name == "nt" else ".sh")
    py = venv_py(os.path.join(root, "venv"))
    if not os.path.exists(py):
        return False, "ComfyUI not installed (optional)", fix
    need = ["models/checkpoints/RealisticVision6_fp16.safetensors", "models/unet/iclight_sd15_fc.safetensors",
            "models/facerestore_models/codeformer.pth", "models/upscale_models/RealESRGAN_x4plus.pth"]
    missing = [n for n in need if not os.path.exists(os.path.join(root, n))]
    code, out = run([py, "-c", "import torch;print('torch',torch.__version__,'cuda',torch.cuda.is_available())"])
    try:
        stats = json.load(urllib.request.urlopen(os.environ.get("VLOG_COMFYUI_URL", "http://127.0.0.1:8188") + "/system_stats", timeout=3))
        server = "server running, " + stats.get("devices", [{}])[0].get("name", "")
    except Exception:
        server = "server not running (start it only when needed)"
    ok = code == 0 and not missing
    return ok, f"{out.splitlines()[-1] if out else ''}; {server}" + (f"; missing {missing}" if missing else ""), fix


def check_ffmpeg(t):
    ff = shutil.which("ffmpeg")
    if not ff or not shutil.which("ffprobe"):
        return False, "ffmpeg/ffprobe not on PATH", "install ffmpeg (winget install Gyan.FFmpeg / brew install ffmpeg)"
    code, out = run([ff, "-hide_banner", "-encoders"])
    enc = [e for e in ("h264_nvenc", "hevc_nvenc", "h264_videotoolbox", "prores_ks") if e in out]
    return code == 0, "encoders: " + ", ".join(enc), "reinstall a full ffmpeg build"


def check_gpu(t):
    if shutil.which("nvidia-smi"):
        code, out = run(["nvidia-smi", "--query-gpu=name,memory.total,memory.used,driver_version", "--format=csv,noheader"])
        return code == 0, out, "update the NVIDIA driver"
    return True, "no NVIDIA GPU found (tools will run on CPU/Apple, slower)", ""


CHECKS = {"whisper": check_whisper, "thumbnails": check_thumbnails, "graphics": check_graphics,
          "comfyui": check_comfyui, "ffmpeg": check_ffmpeg, "gpu": check_gpu}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tools", nargs="*")
    ap.add_argument("--tools-dir", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    names = a.tools or list(CHECKS)
    bad = [n for n in names if n not in CHECKS]
    if bad:
        ap.error(f"unknown tool(s) {bad}; choose from {list(CHECKS)}")
    res = {}
    for n in names:
        ok, detail, fix = CHECKS[n](a.tools_dir)
        res[n] = {"ok": ok, "detail": detail, "fix": "" if ok else fix}
    if a.json:
        print(json.dumps(res, indent=1))
    else:
        for n, r in res.items():
            print(f"{'OK  ' if r['ok'] else 'FAIL'} {n:<11} {r['detail']}" + (f"\n     fix: {r['fix']}" if r["fix"] else ""))
    return 0 if all(r["ok"] for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
