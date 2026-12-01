"""Sinh ảnh dashcam cho 5 nhóm G1–G5 qua AI Horde (aihorde.net, GPU cộng đồng, khóa ẩn danh).

Model: ICBINP ("I Can't Believe It's Not Photography"), bản tinh chỉnh ảnh chụp của Stable
Diffusion 1.5, giấy phép CreativeML OpenRAIL-M. Ảnh thô ghi vào out/gen/ kèm
out/gen/provenance.json. Sau khi loại ảnh hỏng, ảnh giữ lại được chép sang ai_images/.

    python scripts/gen_ai_images.py            # gửi job, chờ, tải ảnh
"""
import io
import json
import time
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out/gen"
API = "https://aihorde.net/api/v2"
HEADERS = {"apikey": "0000000000", "Content-Type": "application/json", "Client-Agent": "day17-lab:1.0:anon",
           "User-Agent": "day17-lab/1.0"}
MODEL = "ICBINP - I Can't Believe It's Not Photography"
PARAMS = {"width": 768, "height": 448, "steps": 30, "cfg_scale": 7, "sampler_name": "k_dpmpp_2m", "karras": True}
BASE_SEED = 20261201
PER_VARIANT = (3, 2, 2)  # 7 ảnh mỗi nhóm

STYLE = "dashcam photo from car windshield, eye level, street view, photorealistic, natural light, sharp"
NEGATIVE = ("cartoon, illustration, painting, anime, 3d render, deformed, distorted body, extra limbs, "
            "melted car, warped wheels, duplicate, blurry, lowres, watermark, text, logo, aerial view")

PROMPTS = {
    "g1": [
        "(a small child stepping out from behind a parked bus:1.3), Vietnamese residential street, daytime, motorbikes parked on sidewalk",
        "(schoolchild running into the road in front of a stopped city bus:1.3), bus stop in Ho Chi Minh City, cars, afternoon",
        "(little girl with backpack walking out from behind a green bus parked on the right:1.3), Hanoi neighborhood road, shops, overcast",
    ],
    "g2": [
        "(pedestrian with umbrella crossing the road in front of the car:1.3), Hanoi street at night, heavy rain, wet road reflections, street lights, cars ahead",
        "(person in raincoat walking on zebra crossing:1.3), Vietnamese city street at night, heavy rain, headlights reflecting on wet asphalt, bus in background",
        "(two pedestrians crossing the street:1.3), rainy night in Saigon, shop lights reflecting on wet road, cars parked",
    ],
    "g3": [
        "(narrow Vietnamese alley with parked cars and people walking:1.2), daytime, tube houses, electric wires overhead",
        "(narrow residential lane, small car parked on the side, people walking:1.2), Hanoi, motorbikes, sunny day",
        "(narrow old quarter street with several pedestrians and a white van parked:1.2), Vietnam, daytime",
    ],
    "g4": [
        "(bus and cars ahead in dense fog:1.3), Vietnamese road, person walking on roadside, low visibility, morning",
        "(large bus ahead with tail lights in thick morning fog:1.3), rural Vietnamese highway, pedestrian on road shoulder",
        "(pedestrians crossing the road against the sunset, strong backlight, sun glare:1.3), Vietnamese city road, cars and a bus ahead",
    ],
    "g5": [
        "(crowded city street at rush hour with buses, cars and pedestrians:1.3), Vietnam, evening traffic",
        "(rush hour traffic jam, city bus in the next lane, many cars:1.3), Ho Chi Minh City downtown, pedestrians on sidewalk, motorbikes",
        "(busy intersection at rush hour, people crossing the street, public bus, taxis:1.3), Hanoi, late afternoon",
    ],
}


def call(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(API + path, data=data, headers=HEADERS, method="POST" if data else "GET")
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = []
    for gi, (group, variants) in enumerate(PROMPTS.items()):
        index = 0
        for vi, prompt in enumerate(variants):
            full = f"{prompt}, {STYLE}"
            for k in range(PER_VARIANT[vi]):
                seed = BASE_SEED + gi * 100 + index
                body = {"prompt": f"{full} ### {NEGATIVE}", "params": {**PARAMS, "n": 1, "seed": str(seed)},
                        "models": [MODEL], "nsfw": False, "censor_nsfw": True, "r2": True}
                for attempt in range(10):
                    try:
                        job = call("/generate/async", body)
                        break
                    except Exception as error:  # noqa: BLE001 - giới hạn số job ẩn danh, chờ rồi gửi lại
                        print(f"gửi {group} {index}: {error}", flush=True)
                        time.sleep(20)
                jobs.append({"id": job["id"], "file": f"{group}_raw{index:02d}.png", "group": group.upper(),
                             "prompt": full, "negative": NEGATIVE, "seed": seed})
                index += 1
    print(f"đã gửi {len(jobs)} job", flush=True)
    records, pending = [], list(jobs)
    while pending:
        time.sleep(15)
        for job in list(pending):
            try:
                if not call(f"/generate/check/{job['id']}")["done"]:
                    continue
                generation = call(f"/generate/status/{job['id']}")["generations"][0]
                download = urllib.request.Request(generation["img"], headers={"User-Agent": "day17-lab/1.0"})
                with urllib.request.urlopen(download, timeout=120) as response:
                    image = Image.open(io.BytesIO(response.read())).convert("RGB")
            except Exception as error:  # noqa: BLE001 - lỗi mạng tạm thời, thử lại vòng sau
                print(f"{job['file']}: {error}", flush=True)
                continue
            image.save(OUT / job["file"])
            records.append({**job, "model": generation["model"], "worker": generation["worker_name"],
                            "size": list(image.size), "steps": PARAMS["steps"], "cfg_scale": PARAMS["cfg_scale"],
                            "sampler": PARAMS["sampler_name"], "service": "aihorde.net",
                            "censored": generation.get("censored", False)})
            pending.remove(job)
            print(f"{job['file']} xong, còn {len(pending)}", flush=True)
        (OUT / "provenance.json").write_text(json.dumps(sorted(records, key=lambda r: r["file"]), indent=2,
                                                       ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
