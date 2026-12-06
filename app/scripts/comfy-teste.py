import json, sys, time, urllib.request, urllib.parse

BASE = 'http://127.0.0.1:8000'
prompt_txt = sys.argv[1]
out_dir = sys.argv[2]
seed = 42

wf = {
  "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "v1-5-pruned-emaonly.safetensors"}},
  "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt_txt, "clip": ["1", 1]}},
  "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "text, letters, numbers, watermark, extra arms, extra limbs, blurry, deformed", "clip": ["1", 1]}},
  "4": {"class_type": "EmptyLatentImage", "inputs": {"width": 512, "height": 768, "batch_size": 1}},
  "5": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": 25, "cfg": 7.0, "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0, "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
  "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
  "7": {"class_type": "SaveImage", "inputs": {"filename_prefix": "nex_teste", "images": ["6", 0]}},
}

req = urllib.request.Request(BASE + '/prompt', data=json.dumps({"prompt": wf}).encode(), headers={'content-type': 'application/json'})
pid = json.loads(urllib.request.urlopen(req, timeout=60).read())['prompt_id']
print('prompt_id', pid, flush=True)

for _ in range(600):
    hist = json.loads(urllib.request.urlopen(BASE + f'/history/{pid}', timeout=30).read())
    if pid in hist and hist[pid].get('outputs'):
        outs = hist[pid]['outputs']
        for node in outs.values():
            for img in node.get('images', []):
                q = urllib.parse.urlencode({'filename': img['filename'], 'subfolder': img.get('subfolder', ''), 'type': img.get('type', 'output')})
                data = urllib.request.urlopen(BASE + '/view?' + q, timeout=60).read()
                dest = out_dir + '/' + img['filename']
                open(dest, 'wb').write(data)
                print('salvo', dest, flush=True)
        break
    time.sleep(3)
