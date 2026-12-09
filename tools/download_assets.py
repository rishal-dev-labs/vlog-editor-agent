"""Download the free fonts (SIL Open Font Licence) and the YuNet face-detection model used by the tools.
Usage: <tools venv python> download_assets.py"""
import os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
GF = "https://github.com/google/fonts/raw/main/ofl/"
FILES = {
    "fonts/Montserrat.ttf": GF + "montserrat/Montserrat%5Bwght%5D.ttf",
    "fonts/ArchivoBlack.ttf": GF + "archivoblack/ArchivoBlack-Regular.ttf",
    "fonts/SpaceMono-Bold.ttf": GF + "spacemono/SpaceMono-Bold.ttf",
    "fonts/SpaceMono.ttf": GF + "spacemono/SpaceMono-Regular.ttf",
    "fonts/Inter.ttf": GF + "inter/Inter%5Bopsz,wght%5D.ttf",
    "thumbnails/yunet.onnx": "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
}
ok = True
for rel, url in FILES.items():
    out = os.path.join(HERE, rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        print("have", rel); continue
    try:
        urllib.request.urlretrieve(url, out + ".part"); os.replace(out + ".part", out); print("OK  ", rel)
    except Exception as e:
        ok = False; print("FAIL", rel, e, "- download it by hand from", url)
sys.exit(0 if ok else 1)
