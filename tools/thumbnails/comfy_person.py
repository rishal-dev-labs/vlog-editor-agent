"""Pro person prep via local ComfyUI: BiRefNet cut-out -> IC-Light relight -> DetailTransfer (keeps identity) -> CodeFormer.
Usage: <tools venv python> thumbnails/comfy_person.py persons.json   (ComfyUI must be running on 127.0.0.1:8188)
persons.json: [{"mode":"iclight","src":"<frame.jpg>","out":"<person_A.png>","light":"Top Left Light",
                "prompt":"person, warm golden sunlight on face","fidelity":0.9,"denoise":0.9},
               {"src":"<frame.jpg>","out":"<cut.png>"}]          # no mode = BiRefNet cut-out only
The output PNG goes into a thumbmaker job as {"cutout": "<person_A.png>"}.
ComfyUI folder: env VLOG_COMFYUI_DIR, default tools/comfyui/ComfyUI."""
import json, sys, os, shutil, time, urllib.request, uuid
API = os.environ.get("VLOG_COMFYUI_URL", "http://127.0.0.1:8188")
COMFY = os.environ.get("VLOG_COMFYUI_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comfyui", "ComfyUI"))
def post(p): return json.load(urllib.request.urlopen(urllib.request.Request(API + "/prompt", json.dumps({"prompt": p, "client_id": "tm"}).encode(), {"Content-Type": "application/json"})))
def get(u): return json.load(urllib.request.urlopen(API + u))
def wf(img, light, prompt, fid, prefix, denoise=0.9):
    neg = "lowres, worst quality, bad anatomy, blurry, dark face, harsh shadow on face, deformed, cartoon"
    return {
     "1": {"class_type": "LoadImage", "inputs": {"image": img}},
     "2": {"class_type": "AILab_ImageResize", "inputs": {"image": ["1", 0], "custom_width": 0, "custom_height": 0, "megapixels": 0, "scale_by": 1.0,
           "resize_mode": "longest_side", "resize_value": 1152, "upscale_method": "lanczos", "device": "cpu", "divisible_by": 64, "output_mode": "stretch",
           "crop_position": "center", "pad_color": "#000000"}},
     "3": {"class_type": "BiRefNetRMBG", "inputs": {"image": ["2", 0], "model": "BiRefNet-portrait", "sensitivity": 1.0, "mask_blur": 0, "mask_offset": 0, "invert_output": False, "unload_model": False, "refine_foreground": True, "background": "Color", "background_color": "#7F7F7F"}},
     "4": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "RealisticVision6_fp16.safetensors"}},
     "5": {"class_type": "VAELoader", "inputs": {"vae_name": "vae-ft-mse-840000-ema-pruned.safetensors"}},
     "6": {"class_type": "LoadAndApplyICLightUnet", "inputs": {"model": ["4", 0], "model_path": "iclight_sd15_fc.safetensors"}},
     "7": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["4", 1], "text": prompt + ", detailed face, natural skin, bright even light, high quality photo"}},
     "8": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["4", 1], "text": neg}},
     "9": {"class_type": "VAEEncode", "inputs": {"pixels": ["3", 0], "vae": ["5", 0]}},
     "10": {"class_type": "ICLightConditioning", "inputs": {"positive": ["7", 0], "negative": ["8", 0], "vae": ["5", 0], "foreground": ["9", 0], "multiplier": 0.18215}},
     "11": {"class_type": "GetImageSize", "inputs": {"image": ["2", 0]}},
     "12": {"class_type": "LightSource", "inputs": {"light_position": light, "multiplier": 1.0, "start_color": "#FFF2E0", "end_color": "#303030", "width": ["11", 0], "height": ["11", 1]}},
     "13": {"class_type": "VAEEncode", "inputs": {"pixels": ["12", 0], "vae": ["5", 0]}},
     "14": {"class_type": "KSampler", "inputs": {"model": ["6", 0], "positive": ["10", 0], "negative": ["10", 1], "latent_image": ["13", 0], "seed": 12345, "steps": 25,
            "cfg": 2.0, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": denoise}},
     "15": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["5", 0]}},
     "16": {"class_type": "DetailTransfer", "inputs": {"target": ["15", 0], "source": ["3", 0], "mode": "add", "blur_sigma": 1.0, "blend_factor": 1.0, "mask": ["3", 1]}},
     "17": {"class_type": "FaceRestoreModelLoader", "inputs": {"model_name": "codeformer.pth"}},
     "18": {"class_type": "FaceRestoreCFWithModel", "inputs": {"facerestore_model": ["17", 0], "image": ["16", 0], "facedetection": "retinaface_resnet50", "codeformer_fidelity": fid}},
     "21": {"class_type": "InvertMask", "inputs": {"mask": ["3", 1]}},
     "19": {"class_type": "JoinImageWithAlpha", "inputs": {"image": ["18", 0], "alpha": ["21", 0]}},  # JoinImageWithAlpha inverts, so pass inverted mask
     "20": {"class_type": "SaveImage", "inputs": {"images": ["19", 0], "filename_prefix": prefix}}}
def wf_cut(img, prefix):
    return {
     "1": {"class_type": "LoadImage", "inputs": {"image": img}},
     "2": {"class_type": "AILab_ImageResize", "inputs": {"image": ["1", 0], "custom_width": 0, "custom_height": 0, "megapixels": 0, "scale_by": 1.0,
           "resize_mode": "longest_side", "resize_value": 1600, "upscale_method": "lanczos", "device": "cpu", "divisible_by": 8, "output_mode": "stretch",
           "crop_position": "center", "pad_color": "#000000"}},
     "3": {"class_type": "BiRefNetRMBG", "inputs": {"image": ["2", 0], "model": "BiRefNet-portrait", "sensitivity": 1.0, "mask_blur": 0, "mask_offset": 0,
           "invert_output": False, "unload_model": False, "refine_foreground": True, "background": "Alpha", "background_color": "#7F7F7F"}},
     "4": {"class_type": "MaskToImage", "inputs": {"mask": ["3", 1]}},
     "5": {"class_type": "SaveImage", "inputs": {"images": ["4", 0], "filename_prefix": prefix + "_mask"}},
     "7": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": prefix + "_rgb"}}}
def run(job):
    name = "tm_" + uuid.uuid4().hex[:8] + os.path.splitext(job["src"])[1]
    shutil.copy(job["src"], os.path.join(COMFY, "input", name))
    w = wf(name, job.get("light", "Top Left Light"), job.get("prompt", "person"), job.get("fidelity", 0.9), "tm_person", job.get("denoise", 0.9)) if job.get("mode") == "iclight" else wf_cut(name, "tm_cut")
    pid = post(w)["prompt_id"]
    for _ in range(600):
        time.sleep(2); h = get("/history/" + pid)
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error": raise SystemExit("ComfyUI error: " + json.dumps(st)[:800])
            outs = h[pid]["outputs"]
            if job.get("mode") != "iclight" and "5" in outs and "7" in outs:
                from PIL import Image
                f = lambda n: os.path.join(COMFY, "output", outs[n]["images"][0].get("subfolder", ""), outs[n]["images"][0]["filename"])
                rgb = Image.open(f("7")).convert("RGB"); m = Image.open(f("5")).convert("L")
                import numpy as np
                a = np.array(m); print("mask cover", round(float((a > 128).mean()), 3), flush=True)
                if (a > 128).mean() > 0.6: m = Image.fromarray(255 - a)   # inverted mask safeguard
                rgb.putalpha(m); rgb.save(job["out"]); print("saved", job["out"], flush=True); return
            imgs = [i for o in outs.values() for i in o.get("images", [])]
            if imgs:
                i = imgs[0]; shutil.copy(os.path.join(COMFY, "output", i.get("subfolder", ""), i["filename"]), job["out"]); print("saved", job["out"], flush=True); return
    raise SystemExit("timeout")
if __name__ == "__main__":
    for j in json.load(open(sys.argv[1], encoding="utf-8")): run(j)
