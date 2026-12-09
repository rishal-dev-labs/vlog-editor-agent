
"""Resumable download of the ComfyUI models used by the thumbnail tools.
Usage: python dl_models.py [COMFYUI_DIR]   (default: tools/comfyui/ComfyUI)"""
import requests,os,time,sys
H="https://huggingface.co"
M=os.path.join(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),"ComfyUI"),"models")
J=[(H+"/SG161222/Realistic_Vision_V6.0_B1_noVAE/resolve/main/Realistic_Vision_V6.0_NV_B1_fp16.safetensors",os.path.join(M,"checkpoints","RealisticVision6_fp16.safetensors")),
(H+"/SG161222/Realistic_Vision_V6.0_B1_noVAE/resolve/main/Realistic_Vision_V6.0_NV_B1_inpainting_fp16.safetensors",os.path.join(M,"checkpoints","RealisticVision6_inpainting_fp16.safetensors")),
(H+"/stabilityai/sd-vae-ft-mse-original/resolve/main/vae-ft-mse-840000-ema-pruned.safetensors",os.path.join(M,"vae","vae-ft-mse-840000-ema-pruned.safetensors")),
(H+"/lllyasviel/ic-light/resolve/main/iclight_sd15_fc.safetensors",os.path.join(M,"unet","iclight_sd15_fc.safetensors")),
("https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth",os.path.join(M,"upscale_models","RealESRGAN_x4plus.pth")),
("https://github.com/sczhou/CodeFormer/releases/download/v0.1.0/codeformer.pth",os.path.join(M,"facerestore_models","codeformer.pth"))]
for url,out in J:
  os.makedirs(os.path.dirname(out),exist_ok=True)
  if os.path.exists(out): print('have',os.path.basename(out),flush=True); continue
  for a in range(6):
    try:
      have=os.path.getsize(out+".part") if os.path.exists(out+".part") else 0
      r=requests.get(url,headers={"Range":f"bytes={have}-"} if have else {},stream=True,timeout=60)
      if r.status_code not in (200,206): print("HTTP",r.status_code,url,flush=True); break
      with open(out+".part","ab" if r.status_code==206 else "wb") as f:
        for ch in r.iter_content(1<<20): f.write(ch)
      os.replace(out+".part",out); print("OK",os.path.basename(out),os.path.getsize(out),flush=True); break
    except Exception as e:
      print("retry",a,os.path.basename(out),e,flush=True); time.sleep(10)
  else: print("FAIL",out,flush=True)
